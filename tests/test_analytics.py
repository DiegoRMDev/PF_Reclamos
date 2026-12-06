"""Cálculos, capturas, XLSX y recurrencias con datos temporales y API controlada."""
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from reclamos.ai_client import AIError, DEFAULT_MODEL, GroqClient, Settings, validate_output
from reclamos.ai_repository import confirm_categories, get_bundle
from reclamos.ai_service import analyze_claim
from reclamos.automation import generate_daily_report, list_reports
from reclamos.exports import MAIN, PACKAGE_REL, REL, _sheet, report_payload, report_to_excel
from reclamos.metrics import fingerprint, indicators
from reclamos.prompts import RECURRENCE_VERSION
from reclamos.recurrences import (analyze_recurrences, build_recurrence_context,
    latest_recurrence, review_recurrence, source_changed)
from reclamos.store import connect, get_history, initialize, list_claims, register, update_status

AT = datetime(2026, 12, 5, 18, tzinfo=timezone.utc)
FINDING = {"hallazgos": [{"problema": "Dos audífonos presentan falta de sonido.",
    "codigos": ["REC-0001", "REC-0002"],
    "recomendacion": "Revisar las pruebas de funcionamiento registradas."}],
    "observacion": "Sugerencia limitada a los casos enviados; requiere revisión humana."}


def generation(value=FINDING):
    return {"original": json.dumps(value, ensure_ascii=False), "result": value,
        "model": DEFAULT_MODEL, "prompt_version": RECURRENCE_VERSION,
        "elapsed_ms": 123, "total_tokens": 321}


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.db"
        initialize(self.path)

    def add(self, at=AT - timedelta(days=3), product="Audífonos"):
        return register(self.path, "CLIENTE-NO-ENVIAR", "PEDIDO-NO-ENVIAR", product,
                        "Uno de los audífonos no emite sonido al conectarlo.", now=at)

    def pair(self):
        self.add()
        self.add()

    def test_empty_period_and_invalid_ranges(self):
        data = indicators(self.path, now=AT)
        self.assertEqual(data["total"], 0)
        self.assertIsNone(data["porcentaje_resueltos"])
        self.assertIsNone(data["promedio_resolucion_horas"])
        for start, end in ((date(2026, 12, 6), date(2026, 12, 5)), (AT, None), ("2026-12-05", None)):
            with self.assertRaises(ValueError):
                indicators(self.path, start, end, now=AT)

    def test_exact_counts_resolution_average_and_reopening(self):
        self.pair()
        self.add(AT - timedelta(hours=1), "Mouse")
        update_status(self.path, 1, "En atención", "Se revisará el producto", expected_version=0, now=AT-timedelta(hours=25))
        update_status(self.path, 1, "Resuelto", "Se confirmó la solución", expected_version=1, now=AT-timedelta(hours=24))
        data = indicators(self.path, now=AT)
        self.assertEqual(data["estados"], {"Pendiente": 2, "En atención": 0, "Resuelto": 1})
        self.assertEqual(data["abiertos_vencidos"], 1)
        self.assertAlmostEqual(data["porcentaje_resueltos"], 100/3)
        self.assertEqual(data["promedio_resolucion_horas"], 48)
        self.assertEqual(data["por_producto"]["Audífonos"], 2)
        update_status(self.path, 1, "En atención", "Reabierto para verificar", expected_version=2, now=AT)
        reopened = indicators(self.path, now=AT)
        self.assertIsNone(reopened["promedio_resolucion_horas"])
        self.assertEqual(reopened["resueltos"], 0)
        self.assertEqual(reopened["abiertos_vencidos"], 1)

    def test_lima_inclusive_boundaries_and_filtered_overdue(self):
        self.add(datetime(2026, 12, 4, 4, 59, 59, tzinfo=timezone.utc))
        self.add(datetime(2026, 12, 4, 5, tzinfo=timezone.utc))
        self.add(datetime(2026, 12, 5, 4, 59, 59, tzinfo=timezone.utc))
        self.add(datetime(2026, 12, 5, 5, tzinfo=timezone.utc))
        data = indicators(self.path, date(2026, 12, 4), date(2026, 12, 4), now=AT+timedelta(days=3))
        self.assertEqual([c["codigo"] for c in data["casos"]], ["REC-0003", "REC-0002"])
        self.assertEqual(data["por_dia"], {"2026-12-04": 2})
        self.assertEqual(data["abiertos_vencidos"], 2)

    def test_only_latest_human_reasons_count_once_and_allow_multilabel(self):
        from test_ai import generation as ai_generation
        self.add()
        client = Mock(generate=Mock(return_value=ai_generation("analysis")))
        analysis_id = analyze_claim(self.path, 1, client=client)
        self.assertEqual(indicators(self.path, now=AT)["motivos"], {})
        review = confirm_categories(self.path, 1, analysis_id, ["Funcionamiento del producto", "Atención y seguimiento"], expected_review_id=None)
        data = indicators(self.path, now=AT)
        self.assertEqual(sum(data["motivos"].values()), 2)
        self.assertEqual(data["con_motivos_confirmados"], 1)
        confirm_categories(self.path, 1, analysis_id, ["Atención y seguimiento"], expected_review_id=review)
        analyze_claim(self.path, 1, client=client)
        self.assertEqual(indicators(self.path, now=AT)["motivos"], {"Atención y seguimiento": 1})

    def test_recurrence_context_is_bounded_and_omits_structured_customer_order(self):
        for _ in range(26):
            self.add()
        with connect(self.path) as db:
            db.execute("UPDATE reclamos SET descripcion = ? WHERE id = 26", ("x"*1000,))
        context = build_recurrence_context(indicators(self.path, now=AT))
        self.assertEqual(context["conteos"]["total"], 26)
        self.assertEqual(len(context["muestra"]), 24)
        self.assertEqual(context["muestra"][0]["codigo"], "REC-0026")
        self.assertEqual(len(context["muestra"][0]["descripcion"]), 700)
        self.assertEqual(context["cobertura"]["textos_recortados"], 1)
        self.assertNotIn("CLIENTE-NO-ENVIAR", json.dumps(context))
        self.assertNotIn("PEDIDO-NO-ENVIAR", json.dumps(context))

    def test_recurrence_original_review_and_old_results_preserved(self):
        self.pair()
        before, history = list_claims(self.path), get_history(self.path, 1)
        client = Mock(generate=Mock(return_value=generation()))
        first_id = analyze_recurrences(self.path, client=client)
        first = latest_recurrence(self.path)
        self.assertEqual(first["prompt_version"], RECURRENCE_VERSION)
        self.assertFalse(source_changed(self.path, first))
        review_recurrence(self.path, first_id, "Requiere corrección", "Los textos requieren una revisión adicional.", expected_version=0)
        reviewed = latest_recurrence(self.path)
        self.assertEqual(reviewed["resultado_json"], first["resultado_json"])
        self.assertEqual(reviewed["revision"], "Requiere corrección")
        with self.assertRaises(ValueError):
            review_recurrence(self.path, first_id, "Respaldado", "", expected_version=0)
        with self.assertRaises(ValueError):
            review_recurrence(self.path, first_id, "Requiere corrección", "", expected_version=1)
        second_id = analyze_recurrences(self.path, client=client)
        self.assertGreater(second_id, first_id)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM recurrencias_ia").fetchone()[0], 2)
        self.assertEqual(list_claims(self.path), before)
        self.assertEqual(get_history(self.path, 1), history)
        self.assertEqual(list_reports(self.path), [])

    def test_recurrence_failure_and_unknown_codes_preserve_previous(self):
        self.pair()
        analyze_recurrences(self.path, client=Mock(generate=Mock(return_value=generation())))
        previous = latest_recurrence(self.path)
        invalid = deepcopy(FINDING)
        invalid["hallazgos"][0]["codigos"] = ["REC-0001", "REC-9999"]
        for client in (Mock(generate=Mock(side_effect=AIError("Servicio no disponible"))),
                       Mock(generate=Mock(return_value=generation(invalid)))):
            with self.assertRaises(AIError):
                analyze_recurrences(self.path, client=client)
            self.assertEqual(latest_recurrence(self.path), previous)

    def test_concurrent_change_rejects_stale_result_and_marks_previous(self):
        self.pair()
        analyze_recurrences(self.path, client=Mock(generate=Mock(return_value=generation())))
        previous = latest_recurrence(self.path)
        def change(*args):
            update_status(self.path, 1, "En atención", "Revisar el dispositivo", expected_version=0)
            return generation()
        with self.assertRaisesRegex(ValueError, "cambiaron"):
            analyze_recurrences(self.path, client=Mock(generate=Mock(side_effect=change)))
        self.assertEqual(latest_recurrence(self.path), previous)
        self.assertTrue(source_changed(self.path, previous))

    def test_insufficient_period_never_calls_api_and_empty_findings_valid(self):
        client = Mock()
        with self.assertRaises(ValueError):
            analyze_recurrences(self.path, client=client)
        self.add()
        with self.assertRaises(ValueError):
            analyze_recurrences(self.path, client=client)
        client.generate.assert_not_called()
        self.add()
        empty = {"hallazgos": [], "observacion": "No se detectaron patrones respaldados en la muestra."}
        analyze_recurrences(self.path, client=Mock(generate=Mock(return_value=generation(empty))))
        self.assertEqual(json.loads(latest_recurrence(self.path)["resultado_json"]), empty)
        self.assertIsNone(latest_recurrence(self.path, date(2026, 12, 4)))

    def test_recurrence_schema_rejects_duplicates_missing_evidence_and_extra_fields(self):
        for codes in (["REC-0001"], ["REC-0001", "REC-0001"], ["REC-0001", "inventado"], [1, 2]):
            bad = deepcopy(FINDING)
            bad["hallazgos"][0]["codigos"] = codes
            with self.assertRaises(AIError):
                validate_output("recurrences", json.dumps(bad))
        with self.assertRaises(AIError):
            validate_output("recurrences", json.dumps({**FINDING, "extra": 1}))

    def test_groq_recurrence_transport_uses_strict_schema_and_no_key_in_messages(self):
        self.pair()
        context = build_recurrence_context(indicators(self.path, now=AT))
        response = Mock(status_code=200, json=Mock(return_value={"choices": [{"finish_reason": "stop",
            "message": {"content": json.dumps(FINDING)}}], "usage": {"total_tokens": 100}}))
        transport = Mock(return_value=response)
        result = GroqClient(Settings("clave-ficticia"), transport=transport).generate("recurrences", context)
        payload = transport.call_args.kwargs["json"]
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])
        self.assertIn("hallazgos", payload["response_format"]["json_schema"]["schema"]["properties"])
        self.assertNotIn("clave-ficticia", json.dumps(payload["messages"]))
        self.assertEqual(result["prompt_version"], RECURRENCE_VERSION)
        self.assertEqual(transport.call_count, 1)

    def sheet_rows(self, content):
        root = ET.fromstring(content)
        ns = {"m": MAIN}
        return [[(cell.find("m:v", ns).text if cell.attrib.get("t") == "n" else
                 cell.find("m:is/m:t", ns).text or "") for cell in row.findall("m:c", ns)]
                for row in root.findall("m:sheetData/m:row", ns)]

    def test_excel_and_json_use_same_immutable_capture_and_lima_dates(self):
        self.add(datetime(2026, 12, 4, 12, tzinfo=timezone.utc))
        self.add(datetime(2026, 12, 1, 12, tzinfo=timezone.utc))
        generate_daily_report(self.path, now=AT)
        report = list_reports(self.path)[0]
        payload = report_payload(report)
        update_status(self.path, 2, "En atención", "Ahora se revisa el caso", expected_version=0, now=AT)
        with ZipFile(BytesIO(report_to_excel(list_reports(self.path)[0]))) as archive:
            self.assertIsNone(archive.testzip())
            workbook = ET.fromstring(archive.read("xl/workbook.xml"))
            self.assertEqual([s.attrib["name"] for s in workbook.find(f"{{{MAIN}}}sheets")],
                ["Resumen", "Estados", "Reclamos del periodo", "Vencidos globales"])
            relations = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
            for relation in relations:
                self.assertIn("xl/"+relation.attrib["Target"], archive.namelist())
            for name in archive.namelist():
                ET.fromstring(archive.read(name))
            summary = dict(self.sheet_rows(archive.read("xl/worksheets/sheet1.xml")))
            self.assertEqual(summary["Generado (Lima UTC-05:00)"], "05/12/2026 13:00:00")
            self.assertEqual(summary["Reclamos recibidos en el periodo"], str(payload["total"]))
            states = self.sheet_rows(archive.read("xl/worksheets/sheet2.xml"))[1:]
            self.assertEqual(dict(states), {k: str(v) for k,v in payload["estados"].items()})
            self.assertEqual(self.sheet_rows(archive.read("xl/worksheets/sheet3.xml"))[1:], [["REC-0001", "No"]])
            self.assertEqual(self.sheet_rows(archive.read("xl/worksheets/sheet4.xml"))[1:], [["REC-0002"]])
        self.assertEqual(report_payload(list_reports(self.path)[0]), payload)
        self.assertTrue(payload["generado_en"].endswith("+00:00"))

    def test_excel_empty_capture_and_literal_text_are_valid(self):
        generate_daily_report(self.path, now=AT)
        with ZipFile(BytesIO(report_to_excel(list_reports(self.path)[0]))) as archive:
            self.assertEqual(len(self.sheet_rows(archive.read("xl/worksheets/sheet3.xml"))), 1)
        text = '=HYPERLINK("https://example.test") & <prueba> á\x00'
        sheet = _sheet([("Texto",), (text,)])
        root = ET.fromstring(sheet)
        self.assertEqual(root.findall(f".//{{{MAIN}}}f"), [])
        self.assertEqual(self.sheet_rows(sheet)[1], [text.replace("\x00", "")])


if __name__ == "__main__":
    unittest.main()
