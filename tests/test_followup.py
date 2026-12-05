"""Comprueba migración, transiciones y conservación del historial."""
from datetime import date, datetime, timedelta, timezone
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from reclamos.store import get_history, initialize, list_claims, register, update_status


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "claims.db"
        self.at = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
        initialize(self.path)
        register(self.path, "CLI-001", "PED-001", "Teclado", "El teclado dejó de funcionar.", now=self.at)

    def update(self, state, note="Acción documentada por el encargado.", **extra):
        claim = list_claims(self.path)[0]
        update_status(self.path, claim["id"], state, note, expected_version=claim["version"], **extra)

    def test_closure_reopening_preserves_previous_solution_and_renews_deadline(self):
        self.update("En atención", now=self.at + timedelta(hours=1))
        self.update("Resuelto", "Se entregó el reemplazo autorizado.", now=self.at + timedelta(hours=2))
        closed = list_claims(self.path)[0]
        self.assertIsNotNone(closed["resuelto_en"])
        reopened_at = self.at + timedelta(days=3)
        self.update("En atención", "La falla volvió a presentarse.", now=reopened_at)
        reopened = list_claims(self.path)[0]
        self.assertIsNone(reopened["resuelto_en"])
        self.assertEqual(datetime.fromisoformat(reopened["limite_en"]), reopened_at + timedelta(hours=48))
        history = get_history(self.path, reopened["id"])
        self.assertEqual([e["accion"] for e in history], ["Registro", "Inicio de atención", "Resolución", "Reapertura"])
        self.assertEqual(history[2]["observacion"], "Se entregó el reemplazo autorizado.")

    def test_invalid_transitions_empty_notes_and_old_dates_do_not_change_case(self):
        for state, note, at in (("Resuelto", "Solución documentada.", self.at),
                                ("En atención", " ", self.at),
                                ("En atención", "Acción documentada.", self.at - timedelta(seconds=1))):
            with self.subTest(state=state, note=note):
                with self.assertRaises(ValueError):
                    self.update(state, note, now=at)
        self.assertEqual(list_claims(self.path)[0]["version"], 0)
        self.assertEqual(len(get_history(self.path, 1)), 1)

    def test_notes_keep_deadline_and_concurrent_version_is_rejected(self):
        self.update("En atención", now=self.at)
        first = list_claims(self.path)[0]
        self.update("En atención", "Se solicitó revisar el comprobante.", now=self.at)
        second = list_claims(self.path)[0]
        self.assertEqual(second["limite_en"], first["limite_en"])
        with self.assertRaisesRegex(ValueError, "otra sesión"):
            update_status(self.path, 1, "Resuelto", "Solución desde sesión antigua.",
                          expected_version=first["version"], now=self.at)
        self.assertEqual(list_claims(self.path)[0]["estado"], "En atención")

    def test_database_failure_rolls_back_state_and_history_together(self):
        with patch("reclamos.store.append_event", side_effect=sqlite3.OperationalError("fallo")):
            with self.assertRaises(sqlite3.OperationalError):
                self.update("En atención", now=self.at)
        self.assertEqual(list_claims(self.path)[0]["estado"], "Pendiente")
        self.assertEqual(len(get_history(self.path, 1)), 1)

    def test_filters_use_lima_day_and_validate_range(self):
        register(self.path, "CLI-002", "PED-002", "Mouse", "El mouse llegó incompleto.",
                 now=datetime(2026, 12, 2, 2, tzinfo=timezone.utc))
        self.update("En atención", now=datetime(2026, 12, 2, 3, tzinfo=timezone.utc))
        self.assertEqual(len(list_claims(self.path, date_to=date(2026, 12, 1))), 2)
        self.assertEqual(len(list_claims(self.path, state="En atención")), 1)
        self.assertEqual(len(list_claims(self.path, date_from=date(2026, 12, 2))), 0)
        with self.assertRaises(ValueError):
            list_claims(self.path, date_from=date(2026, 12, 3), date_to=date(2026, 12, 1))

    def test_upgrade_from_exact_module_one_schema_keeps_data_and_ids(self):
        legacy = Path(self.temp.name) / "legacy.db"
        with closing(sqlite3.connect(legacy)) as db, db:
            db.execute("""CREATE TABLE reclamos (
                id INTEGER PRIMARY KEY AUTOINCREMENT, referencia_cliente TEXT NOT NULL,
                pedido TEXT NOT NULL, producto TEXT NOT NULL, descripcion TEXT NOT NULL,
                recibido_en TEXT NOT NULL, limite_en TEXT NOT NULL,
                estado TEXT NOT NULL DEFAULT 'Pendiente', resuelto_en TEXT)""")
            db.execute("INSERT INTO reclamos VALUES (7, ?, ?, ?, ?, ?, ?, 'Pendiente', NULL)",
                       ("CLI-ANT", "PED-ANT", "Teclado", "Texto original del módulo 1.",
                        self.at.isoformat(), (self.at + timedelta(hours=48)).isoformat()))
        initialize(legacy)
        initialize(legacy)
        claim = list_claims(legacy)[0]
        self.assertEqual(claim["codigo"], "REC-0007")
        self.assertEqual(claim["descripcion"], "Texto original del módulo 1.")
        self.assertEqual(claim["limite_en"], (self.at + timedelta(hours=48)).isoformat())
        self.assertEqual(len(get_history(legacy, 7)), 1)
        self.assertEqual(get_history(legacy, 7)[0]["accion"], "Migración")
        code = register(legacy, "CLI-NEW", "PED-NEW", "Mouse", "Descripción del siguiente caso.")
        self.assertEqual(code, "REC-0008")
