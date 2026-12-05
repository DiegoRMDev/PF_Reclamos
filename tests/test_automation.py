"""Pruebas de vencimientos, programación, concurrencia y conservación de datos."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from reclamos.automation import (generate_daily_report, get_config, list_alerts,
    list_executions, list_reports, save_config, scan_deadlines, service_status,
    stop_worker, worker_tick)
from reclamos.store import connect, get_history, initialize, list_claims, register, update_status


class AutomationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.db"
        self.at = datetime(2026, 12, 5, 14, tzinfo=timezone.utc)  # 09:00 en Lima.
        initialize(self.path)

    def register_at(self, at):
        return register(self.path, "CLI-001", "PED-001", "Mouse",
                        "El mouse dejó de responder al conectarlo.", now=at)

    def resolve(self, claim_id, at, version=0):
        update_status(self.path, claim_id, "En atención", "Se revisó el caso registrado.", expected_version=version, now=at)
        update_status(self.path, claim_id, "Resuelto", "Se documentó la solución autorizada.", expected_version=version + 1, now=at)

    def test_default_config_and_migration_are_repeatable_and_keep_claims(self):
        self.register_at(self.at)
        before, history = list_claims(self.path), get_history(self.path, 1)
        # Representa la actualización desde una base del módulo 3, sin las tablas nuevas.
        with connect(self.path) as db:
            for table in ("alertas", "ejecuciones", "reportes", "servicio_automatico", "configuracion"):
                db.execute(f"DROP TABLE {table}")
        initialize(self.path)
        save_config(self.path, 6, 15, "10:20", expected_version=0)
        initialize(self.path)
        self.assertEqual(list_claims(self.path), before)
        self.assertEqual(get_history(self.path, 1), history)
        self.assertEqual(get_config(self.path)["plazo_horas"], 6)
        with connect(self.path) as db:
            self.assertEqual(db.execute("PRAGMA journal_mode").fetchone()[0], "wal")

    def test_config_changes_only_new_and_reopened_deadlines(self):
        self.register_at(self.at - timedelta(days=2))
        original = list_claims(self.path)[0]["limite_en"]
        save_config(self.path, 6, 10, "09:30", expected_version=0)
        self.register_at(self.at)
        claims = list_claims(self.path)
        self.assertEqual(claims[1]["limite_en"], original)
        self.assertEqual(datetime.fromisoformat(claims[0]["limite_en"]), self.at + timedelta(hours=6))
        self.resolve(1, self.at)
        update_status(self.path, 1, "En atención", "El cliente informa que la falla continúa.",
                      expected_version=2, now=self.at + timedelta(hours=1))
        self.assertEqual(datetime.fromisoformat(list_claims(self.path)[1]["limite_en"]), self.at + timedelta(hours=7))

    def test_invalid_and_outdated_config_do_not_change_values(self):
        for hours, interval, hour in ((0, 60, "09:00"), (True, 60, "09:00"),
                                      (48, 4, "09:00"), (48, 60, "25:00"),
                                      (48, 60, "09:00:00"), (48, 60, "09:00+00:00")):
            with self.assertRaises(ValueError):
                save_config(self.path, hours, interval, hour, expected_version=0)
        self.assertEqual(get_config(self.path)["version"], 0)
        save_config(self.path, 12, 30, "10:00", expected_version=0)
        with self.assertRaisesRegex(ValueError, "otra sesión"):
            save_config(self.path, 6, 10, "09:00", expected_version=0)
        self.assertEqual(get_config(self.path)["plazo_horas"], 12)

    def test_scan_boundary_excludes_resolved_and_preserves_cases_and_history(self):
        self.register_at(self.at - timedelta(hours=48))
        self.register_at(self.at - timedelta(hours=47))
        self.register_at(self.at - timedelta(hours=72))
        self.resolve(3, self.at - timedelta(minutes=1))
        before = list_claims(self.path)
        histories = [get_history(self.path, i) for i in (1, 2, 3)]
        result = scan_deadlines(self.path, now=self.at)
        self.assertEqual(result, {"vencidos": 1, "nuevas": 1, "finalizadas": 0})
        self.assertEqual(list_alerts(self.path)[0]["reclamo_id"], 1)
        self.assertEqual(scan_deadlines(self.path, now=self.at)["nuevas"], 0)
        self.assertEqual(list_claims(self.path), before)
        self.assertEqual([get_history(self.path, i) for i in (1, 2, 3)], histories)
        self.assertTrue(all(e["origen"] == "Manual" for e in list_executions(self.path)))

    def test_resolution_closes_alert_and_reopening_creates_separate_alert(self):
        self.register_at(self.at - timedelta(hours=49))
        scan_deadlines(self.path, now=self.at)
        self.resolve(1, self.at)
        self.assertEqual(list_alerts(self.path), [])
        old = list_alerts(self.path, active_only=False)[0]
        self.assertEqual(old["motivo_fin"], "Reclamo resuelto")
        update_status(self.path, 1, "En atención", "Se reabre porque el problema continúa.", expected_version=2, now=self.at)
        self.assertEqual(scan_deadlines(self.path, now=self.at)["vencidos"], 0)
        scan_deadlines(self.path, now=self.at + timedelta(hours=48))
        self.assertEqual(len(list_alerts(self.path, active_only=False)), 2)
        self.assertNotEqual(list_alerts(self.path)[0]["limite_en"], old["limite_en"])

    def test_concurrent_scans_do_not_duplicate_alerts(self):
        self.register_at(self.at - timedelta(days=3))
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: scan_deadlines(self.path, now=self.at), range(2)))
        self.assertEqual(sum(r["nuevas"] for r in results), 1)
        self.assertEqual(len(list_alerts(self.path)), 1)

    def test_scan_error_rolls_back_partial_alerts_and_records_failure(self):
        self.register_at(self.at - timedelta(days=3))
        self.register_at(self.at - timedelta(days=3))
        with connect(self.path) as db:
            db.execute("UPDATE reclamos SET limite_en = 'valor-inválido-de-prueba' WHERE id = 2")
        with self.assertRaises(ValueError):
            scan_deadlines(self.path, now=self.at)
        self.assertEqual(list_alerts(self.path), [])
        execution = list_executions(self.path)[0]
        self.assertEqual(execution["resultado"], "Error")
        self.assertIsNotNone(execution["fin"])
        self.assertNotIn("valor-inválido", execution["detalle"])

    def test_report_uses_lima_boundaries_and_remains_immutable(self):
        save_config(self.path, 1, 60, "09:00", expected_version=0)
        start = datetime(2026, 12, 4, 5, tzinfo=timezone.utc)
        for received in (start, start + timedelta(days=1, seconds=-1),
                         start + timedelta(days=1), start - timedelta(seconds=1)):
            self.register_at(received)
        self.resolve(1, self.at)
        result = generate_daily_report(self.path, now=self.at)
        self.assertEqual(result["creados"], 1)
        report = list_reports(self.path)[0]
        data = json.loads(report["resultado_json"])
        self.assertEqual(report["dia"], "2026-12-04")
        self.assertEqual(data["codigos"], ["REC-0001", "REC-0002"])
        self.assertEqual(data["estados"], {"Pendiente": 1, "En atención": 0, "Resuelto": 1})
        self.assertEqual(data["codigos_vencidos"], ["REC-0002"])
        self.assertEqual(data["codigos_vencidos_globales"], ["REC-0002", "REC-0003", "REC-0004"])
        self.assertEqual(data["vencidos_globales"], 3)
        self.resolve(2, self.at)
        self.assertEqual(generate_daily_report(self.path, now=self.at)["creados"], 0)
        self.assertEqual(list_reports(self.path)[0], report)

    def test_empty_and_concurrent_reports_are_valid_and_unique(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: generate_daily_report(self.path, now=self.at), range(2)))
        self.assertEqual(sum(r["creados"] for r in results), 1)
        data = json.loads(list_reports(self.path)[0]["resultado_json"])
        self.assertEqual(data["total"], 0)
        self.assertEqual(data["codigos"], [])

    def test_worker_schedule_runs_without_ui_and_does_not_repeat_tasks(self):
        before = self.at - timedelta(seconds=1)
        self.assertTrue(worker_tick(self.path, "worker-a", now=before))
        self.assertEqual(len(list_reports(self.path)), 0)
        self.assertTrue(worker_tick(self.path, "worker-a", now=self.at))
        self.assertEqual(len(list_reports(self.path)), 1)
        count = len(list_executions(self.path))
        worker_tick(self.path, "worker-a", now=self.at + timedelta(seconds=1))
        self.assertEqual(len(list_executions(self.path)), count)
        self.assertEqual(list_reports(self.path)[0]["origen"], "Automático")
        next_report = datetime.fromisoformat(service_status(self.path, now=self.at)["proximo_reporte"])
        self.assertEqual(next_report, self.at + timedelta(days=1))

    def test_worker_leadership_staleness_restart_and_no_report_backfill(self):
        worker_tick(self.path, "worker-a", now=self.at)
        self.assertFalse(worker_tick(self.path, "worker-b", now=self.at + timedelta(seconds=1)))
        self.assertEqual(service_status(self.path, now=self.at + timedelta(seconds=31))["estado"], "Sin señal reciente")
        self.assertTrue(worker_tick(self.path, "worker-b", now=self.at + timedelta(days=2)))
        stop_worker(self.path, "worker-a")
        self.assertEqual(service_status(self.path, now=self.at + timedelta(days=2))["estado"], "En ejecución")
        self.assertEqual([r["dia"] for r in list_reports(self.path)], ["2026-12-06", "2026-12-04"])
        stop_worker(self.path, "worker-b")
        self.assertEqual(service_status(self.path)["estado"], "Detenido")

    def test_takeover_marks_interrupted_automatic_tasks_only(self):
        with connect(self.path) as db:
            for source in ("Automático", "Manual"):
                db.execute("INSERT INTO ejecuciones(tarea, origen, inicio, resultado) VALUES ('Prueba', ?, ?, 'En curso')",
                           (source, self.at.isoformat()))
        worker_tick(self.path, "worker-a", now=self.at)
        rows = [r for r in list_executions(self.path) if r["tarea"] == "Prueba"]
        self.assertEqual(next(r for r in rows if r["origen"] == "Automático")["resultado"], "Interrumpido")
        self.assertEqual(next(r for r in rows if r["origen"] == "Manual")["resultado"], "En curso")

    def test_worker_applies_shorter_interval_without_changing_existing_deadlines(self):
        worker_tick(self.path, "worker-a", now=self.at)
        save_config(self.path, 48, 5, "09:00", expected_version=0)
        worker_tick(self.path, "worker-a", now=self.at + timedelta(seconds=2))
        worker_tick(self.path, "worker-a", now=self.at + timedelta(seconds=7))
        scans = [r for r in list_executions(self.path) if r["tarea"] == "Revisión de vencimientos"]
        self.assertEqual(len(scans), 2)

    def test_report_generated_manually_before_schedule_is_not_generated_again(self):
        early = self.at - timedelta(hours=1)
        generate_daily_report(self.path, now=early)
        worker_tick(self.path, "worker-a", now=early)
        self.assertEqual(datetime.fromisoformat(service_status(self.path, now=early)["proximo_reporte"]),
                         self.at + timedelta(days=1))
        worker_tick(self.path, "worker-a", now=self.at)
        report_runs = [r for r in list_executions(self.path) if r["tarea"] == "Reporte diario"]
        self.assertEqual(len(report_runs), 1)
        self.assertEqual(report_runs[0]["origen"], "Manual")

    def test_two_services_can_initialize_a_new_database_concurrently(self):
        empty = self.path.parent / "concurrent.db"
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda _: initialize(empty), range(2)))
        self.assertEqual(get_config(empty)["plazo_horas"], 48)
        self.assertEqual(list_claims(empty), [])


if __name__ == "__main__":
    unittest.main()
