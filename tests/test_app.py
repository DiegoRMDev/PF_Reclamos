"""Recorrido de registro y consulta con Streamlit AppTest."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Requiere instalar requirements.txt")
class AppTests(unittest.TestCase):
    def test_invalid_registration_then_save_search_and_reopen(self):
        from streamlit.testing.v1 import AppTest

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"RECLAMOS_DB": str(Path(directory) / "test.db")}):
                app = AppTest.from_file(str(app_path)).run(timeout=20)
                self.assertEqual(len(app.exception), 0)
                app.button[0].click().run()
                self.assertEqual(len(app.error), 1)
                app.text_input[0].set_value("CLI-001")
                app.text_input[1].set_value("PED-001")
                app.text_area[0].set_value("El teclado no responde al conectarlo.")
                app.button[0].click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertIn("REC-0001", app.success[0].value)
                app.sidebar.radio[0].set_value("Consultar reclamos").run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe[0].value), 1)
                app.text_input[0].set_value("pedido inexistente").run()
                self.assertEqual(len(app.dataframe), 0)
                reopened = AppTest.from_file(str(app_path)).run(timeout=20)
                reopened.sidebar.radio[0].set_value("Consultar reclamos").run()
                self.assertEqual(len(reopened.exception), 0)
                self.assertEqual(reopened.dataframe[0].value.iloc[0]["Código"], "REC-0001")
