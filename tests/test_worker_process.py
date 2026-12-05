"""Comprueba el proceso real en una base temporal, sin Streamlit ni API de IA."""
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from reclamos.automation import get_config, list_alerts, list_executions, save_config, service_status
from reclamos.store import initialize, register


class WorkerProcessTests(unittest.TestCase):
    def test_background_process_repeats_scans_without_any_page_open(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.db"
            initialize(path)
            save_config(path, 48, 5, "09:00", expected_version=get_config(path)["version"])
            register(path, "CLI-001", "PED-001", "Mouse", "El mouse no responde al conectarlo.",
                     now=datetime.now(timezone.utc) - timedelta(days=3))
            env = dict(os.environ, RECLAMOS_DB=str(path))
            process = subprocess.Popen([sys.executable, "-m", "reclamos.worker"],
                cwd=Path(__file__).resolve().parents[1], env=env, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            try:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    if process.poll() is not None:
                        self.fail("El proceso automático terminó antes de completar la comprobación.")
                    scans = [e for e in list_executions(path)
                             if e["tarea"] == "Revisión de vencimientos" and e["resultado"] == "Correcto"]
                    if len(scans) >= 2:
                        break
                    time.sleep(0.1)
                self.assertGreaterEqual(len(scans), 2)
                self.assertTrue(all(e["origen"] == "Automático" for e in scans))
                self.assertEqual(len(list_alerts(path)), 1)
                self.assertEqual(service_status(path)["estado"], "En ejecución")
            finally:
                process.terminate()
                try:
                    process.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate(timeout=5)
