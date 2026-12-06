"""Recorridos de consulta y acciones manuales; abrir pantallas no ejecuta tareas."""
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from reclamos.automation import (get_config, list_alerts, list_executions, list_reports, worker_tick)
from reclamos.store import initialize, list_claims, register


class AutomationUITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.db"
        self.app_path = Path(__file__).resolve().parents[1] / "app.py"
        initialize(self.path)
        register(self.path, "CLI-001", "PED-001", "Mouse", "El mouse no funciona correctamente.",
                 now=datetime.now(timezone.utc) - timedelta(days=3))

    def test_scan_config_reports_and_toasts_preserve_navigation_and_existing_data(self):
        before = list_claims(self.path)[0]
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Alertas y automatización").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(list_executions(self.path), [])
            next(b for b in app.button if b.label == "Revisar vencimientos ahora").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(list_alerts(self.path)), 1)
            self.assertEqual(len(app.get("toast")), 1)
            summaries = [frame.value for frame in app.dataframe if "Resumen" in frame.value.columns]
            self.assertEqual(len(summaries), 1)
            self.assertIn("Alertas nuevas: 1", summaries[0].iloc[0]["Resumen"])
            self.assertNotIn("{", summaries[0].iloc[0]["Resumen"])
            next(b for b in app.button if b.label == "Revisar vencimientos ahora").click().run()
            self.assertEqual(len(list_alerts(self.path)), 1)
            app.session_state["automation_tabs"] = "Servicio y configuración"
            app.run()
            next(n for n in app.number_input if n.label.startswith("Plazo interno")).set_value(6)
            next(n for n in app.number_input if n.label.startswith("Frecuencia")).set_value(5)
            next(b for b in app.button if b.label == "Guardar configuración").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.session_state["automation_tabs"], "Servicio y configuración")
            self.assertEqual(get_config(self.path)["plazo_horas"], 6)
            self.assertEqual(list_claims(self.path)[0], before)
            app.sidebar.radio[0].set_value("Reportes").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(list_reports(self.path), [])
            next(b for b in app.button if b.label == "Generar reporte de ayer").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(list_reports(self.path)), 1)
            next(b for b in app.button if b.label == "Generar reporte de ayer").click().run()
            self.assertEqual(len(list_reports(self.path)), 1)
            self.assertIn("ya existe", app.get("toast")[0].proto.body)
            app.run()
            self.assertEqual(len(app.get("toast")), 0)
            self.assertEqual(len(app.metric), 2)
            self.assertEqual(list_claims(self.path)[0], before)

    def test_stale_service_and_viewing_all_tabs_never_runs_tasks(self):
        worker_tick(self.path, "test-worker", now=datetime.now(timezone.utc) - timedelta(seconds=40))
        executions = list_executions(self.path)
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Alertas y automatización").run()
            self.assertTrue(any("señal reciente" in w.value for w in app.warning))
            for label in ("Ejecuciones", "Servicio y configuración", "Alertas"):
                app.session_state["automation_tabs"] = label
                app.run()
                self.assertEqual(len(app.exception), 0)
            next(b for b in app.button if b.label == "Actualizar panel").click().run()
            app.sidebar.radio[0].set_value("Reportes").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(list_executions(self.path), executions)
