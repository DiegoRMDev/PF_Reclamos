"""Recorridos de indicadores, filtros y recurrencias sin API real ni base del usuario."""
from datetime import date
import os
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest
import test_analytics as fixtures
from reclamos.ai_client import AIError, GroqClient, Settings
from reclamos.recurrences import analyze_recurrences, latest_recurrence
from reclamos.store import list_claims


class AnalyticsUITests(unittest.TestCase):
    setUp = fixtures.AnalyticsTests.setUp
    add = fixtures.AnalyticsTests.add
    pair = fixtures.AnalyticsTests.pair

    def test_dashboard_empty_populated_and_invalid_period(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}):
            app = AppTest.from_file(str(app_path), default_timeout=20).run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual([m.value for m in app.metric], ["0", "0", "0", "Sin datos", "Sin datos"])
            self.pair()
            app.run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, "2")
            self.assertTrue(any("motivos confirmados" in i.value for i in app.info))
            app.date_input(key="indicators_from").set_value(date(2026,12,6)).run()
            self.assertEqual(app.metric[0].value, "0")
            app.date_input(key="indicators_to").set_value(date(2026,12,5)).run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("posterior" in e.value for e in app.error))
            self.assertEqual(len(list_claims(self.path)), 2)

    def test_recurrence_action_review_failure_and_tab_persistence(self):
        self.pair()
        before = list_claims(self.path)
        client = Mock(generate=Mock(return_value=fixtures.generation()))
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.analytics_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.recurrences.GroqClient", return_value=client):
            app = AppTest.from_file(str(app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Reportes").run()
            app.session_state["reports_tabs"] = "Recurrencias con IA"
            app.run()
            client.generate.assert_not_called()
            next(b for b in app.button if b.label == "Analizar recurrencias con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.session_state["reports_tabs"], "Recurrencias con IA")
            self.assertEqual(client.generate.call_count, 1)
            self.assertEqual(latest_recurrence(self.path)["revision"], "Pendiente")
            original = latest_recurrence(self.path)["resultado_json"]
            next(b for b in app.button if b.label == "Guardar revisión de recurrencias").click().run()
            self.assertTrue(any("Confirma" in e.value for e in app.error))
            next(c for c in app.checkbox if c.label == "He revisado el resultado y los reclamos utilizados").check()
            next(b for b in app.button if b.label == "Guardar revisión de recurrencias").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(latest_recurrence(self.path)["revision"], "Respaldado")
            self.assertEqual(latest_recurrence(self.path)["resultado_json"], original)
            app.run()
            self.assertEqual(client.generate.call_count, 1)
            client.generate.side_effect = AIError("Servicio no disponible para esta prueba")
            next(b for b in app.button if b.label == "Analizar recurrencias con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("Servicio no disponible" in e.value for e in app.error))
            self.assertEqual(latest_recurrence(self.path)["resultado_json"], original)
            self.assertEqual(list_claims(self.path), before)

    def test_old_recurrence_shows_update_notice_without_overwriting_or_calling_api(self):
        self.pair()
        old_generation = {**fixtures.generation(), "prompt_version": "recurrencias-v3"}
        analyze_recurrences(self.path, client=Mock(generate=Mock(return_value=old_generation)))
        before = latest_recurrence(self.path)
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.analytics_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.recurrences.GroqClient") as client:
            app = AppTest.from_file(str(app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Reportes").run()
            app.session_state["reports_tabs"] = "Recurrencias con IA"
            app.run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("mejora del asistente" in i.value for i in app.info))
            self.assertEqual(latest_recurrence(self.path), before)
            client.assert_not_called()

    def test_rate_limit_is_clear_keeps_previous_result_and_separates_support_details(self):
        self.pair()
        analyze_recurrences(self.path, client=Mock(generate=Mock(return_value=fixtures.generation())))
        previous = latest_recurrence(self.path)
        claims = list_claims(self.path)
        response = Mock(status_code=429, json=Mock(return_value={"error": {
            "code": "rate_limit_exceeded", "message": "NO MOSTRAR RESPUESTA DEL PROVEEDOR"}}))
        transport = Mock(return_value=response)
        client = GroqClient(Settings("clave-ficticia"), transport=transport)
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.analytics_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.recurrences.GroqClient", return_value=client):
            app = AppTest.from_file(str(app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Reportes").run()
            app.session_state["reports_tabs"] = "Recurrencias con IA"
            app.run()
            next(b for b in app.button if b.label == "Analizar recurrencias con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.error[0].value, "El asistente alcanzó su límite de uso. Inténtalo más tarde.")
            self.assertTrue(any("resultado anterior" in w.value for w in app.warning))
            self.assertTrue(any("HTTP 429" in t.value for t in app.text))
            self.assertFalse(any("NO MOSTRAR" in t.value or "clave-ficticia" in t.value for t in app.text))
            self.assertEqual(app.session_state["reports_tabs"], "Recurrencias con IA")
            self.assertEqual(latest_recurrence(self.path), previous)
            self.assertEqual(list_claims(self.path), claims)
            self.assertEqual(transport.call_count, 1)
            app.run()
            self.assertEqual(len(app.get("toast")), 0)
            self.assertEqual(transport.call_count, 1)
