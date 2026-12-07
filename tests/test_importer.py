"""Comprueba validación completa, duplicados y atomicidad de la carga CSV."""
import csv
from datetime import datetime, timedelta, timezone
import io
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from reclamos.importer import COLUMNS, csv_template, import_csv, parse_csv
from reclamos.store import get_history, initialize, list_claims, update_status


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "claims.db"
        self.at = datetime(2026, 12, 5, 12, tzinfo=timezone.utc)
        initialize(self.path)
        sample = list(csv.DictReader(io.StringIO(csv_template().decode("utf-8-sig"))))
        self.template_at = max([self.at] + [datetime.fromisoformat(r["recibido_en"]).astimezone(timezone.utc) for r in sample if r["recibido_en"]]) + timedelta(days=1)

    def file(self, rows, delimiter=","):
        # Construye archivos reales con comillas y saltos de línea escapados por csv.
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter=delimiter)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
        return stream.getvalue().encode("utf-8-sig")

    def row(self, origin="EXT-001", description="El producto presenta una falla.", received=""):
        return (origin, "CLI-001", "PED-001", "Teclado", description, received)

    def test_template_import_and_reimport_keep_data_without_duplicates(self):
        initial = import_csv(self.path, csv_template(), now=self.template_at)
        self.assertEqual(len(initial["created"]), 4)
        claim = list_claims(self.path)[0]
        update_status(self.path, claim["id"], "En atención", "Se inició la revisión.",
                      expected_version=0, now=self.template_at)
        again = import_csv(self.path, csv_template(), now=self.template_at)
        self.assertEqual(again["created"], [])
        self.assertEqual(len(again["skipped"]), 4)
        self.assertEqual(len(list_claims(self.path)), 4)
        self.assertEqual(list_claims(self.path)[0]["estado"], "En atención")

    def test_repeated_id_in_same_file_is_skipped_but_same_order_is_allowed(self):
        result = import_csv(self.path, self.file([self.row(), self.row(), self.row("EXT-002")]), now=self.at)
        self.assertEqual(len(result["created"]), 2)
        self.assertEqual(result["skipped"], ["EXT-001"])

    def test_invalid_later_row_prevents_all_imports(self):
        payload = self.file([self.row(), self.row("EXT-002", description="corto")])
        with self.assertRaisesRegex(ValueError, "Fila 3"):
            import_csv(self.path, payload, now=self.at)
        self.assertEqual(list_claims(self.path), [])

    def test_bad_headers_encoding_malformed_rows_and_size_are_rejected(self):
        invalid_files = [b"", b"\xff", b"a,b\n1,2", b"x" * (1024 * 1024 + 1),
                         (",".join(COLUMNS) + ",origen_id\n").encode(),
                         (",".join(COLUMNS) + "\nEXT-001,CLI-1\n").encode(),
                         (",".join(COLUMNS) + '\n"sin cierre').encode(),
                         self.file([self.row()] * 501)]
        for payload in invalid_files:
            with self.subTest(size=len(payload)):
                with self.assertRaises(ValueError):
                    import_csv(self.path, payload, now=self.at)
        self.assertEqual(list_claims(self.path), [])

    def test_dates_and_delimiters_and_multiline_descriptions(self):
        description = 'El teclado falla; dice "error".\nTambién falta un accesorio.'
        payload = self.file([self.row(description=description, received="2026-12-01T10:00:00-05:00")], delimiter=";")
        preview = parse_csv(payload, now=self.at)
        self.assertEqual(preview[0]["fields"][3], description)
        import_csv(self.path, payload, now=self.at)
        claim = list_claims(self.path)[0]
        self.assertEqual(claim["recibido_en"], "2026-12-01T15:00:00+00:00")
        self.assertEqual(get_history(self.path, claim["id"])[0]["fecha"], self.at.isoformat())
        for received in ("2026-12-01T10:00:00", "2099-01-01T10:00:00Z", "texto"):
            with self.assertRaises(ValueError):
                parse_csv(self.file([self.row(received=received)]), now=self.at)

    def test_sql_failure_rolls_back_entire_import(self):
        from reclamos.store import insert_claim
        calls = 0

        def fail_second(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise sqlite3.OperationalError("fallo durante la segunda fila")
            return insert_claim(*args, **kwargs)

        with patch("reclamos.importer.insert_claim", side_effect=fail_second):
            with self.assertRaises(sqlite3.OperationalError):
                import_csv(self.path, csv_template(), now=self.template_at)
        self.assertEqual(list_claims(self.path), [])
        self.assertEqual(get_history(self.path, 1), [])
