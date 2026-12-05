from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest

from reclamos.store import initialize, list_claims, register


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "data" / "test.db"
        initialize(self.path)

    def save(self, **changes):
        values = dict(referencia_cliente="CLI-001", pedido="PED-001", producto="Teclado",
                      descripcion="El teclado no funciona al conectarlo.")
        values.update(changes)
        return register(self.path, **values)

    def test_persists_after_reopening_and_initializing(self):
        code = self.save()
        initialize(self.path)
        row = list_claims(self.path)[0]
        self.assertEqual(row["codigo"], code)
        self.assertEqual(row["estado"], "Pendiente")
        self.assertEqual(row["pedido"], "PED-001")
        self.assertIsNone(row["resuelto_en"])

    def test_deadline_is_48_hours_from_utc_normalized_receipt(self):
        received = datetime(2026, 12, 5, 20, 0, tzinfo=timezone(timedelta(hours=-5)))
        self.save(now=received)
        row = list_claims(self.path)[0]
        self.assertEqual(datetime.fromisoformat(row["recibido_en"]), received)
        self.assertEqual(datetime.fromisoformat(row["limite_en"]), received + timedelta(hours=48))
        self.assertTrue(row["recibido_en"].endswith("+00:00"))

    def test_invalid_entries_are_not_saved(self):
        for invalid in ({"referencia_cliente": " "}, {"pedido": ""}, {"descripcion": "corto"},
                        {"descripcion": "x" * 5001}, {"producto": "Desconocido"},
                        {"now": datetime(2026, 12, 5)}):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.save(**invalid)
        self.assertEqual(list_claims(self.path), [])

    def test_ids_unique_even_when_same_order_has_two_claims(self):
        codes = [self.save() for _ in range(30)]
        self.assertEqual(len(set(codes)), 30)
        self.assertEqual(len(list_claims(self.path)), 30)

    def test_search_literal_case_insensitive_and_preserves_description(self):
        original = "No funciona; texto '<script>' y 100% de falla."
        code = self.save(descripcion=original)
        self.assertEqual(list_claims(self.path, "100%")[0]["descripcion"], original)
        self.assertEqual(list_claims(self.path, "cli-001")[0]["codigo"], code)
        self.assertEqual(list_claims(self.path, "' OR 1=1 --"), [])


if __name__ == "__main__":
    unittest.main()
