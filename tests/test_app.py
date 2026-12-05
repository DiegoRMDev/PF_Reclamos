"""Recorrido de registro y consulta con Streamlit AppTest."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Requiere instalar requirements.txt")
class AppTests(unittest.TestCase):
    # Prueba el recorrido completo del formulario, no solo sus funciones internas.
    def test_invalid_registration_then_save_search_and_reopen(self):
        from streamlit.testing.v1 import AppTest

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"RECLAMOS_DB": str(Path(directory) / "test.db")}):
                app = AppTest.from_file(str(app_path), default_timeout=20).run()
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
                reopened = AppTest.from_file(str(app_path), default_timeout=20).run()
                reopened.sidebar.radio[0].set_value("Consultar reclamos").run()
                self.assertEqual(len(reopened.exception), 0)
                self.assertEqual(reopened.dataframe[0].value.iloc[0]["Código"], "REC-0001")

    def test_followup_notes_resolution_reopening_and_status_filter(self):
        from streamlit.testing.v1 import AppTest
        from reclamos.store import initialize, register, get_history

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "test.db"
            initialize(db_path)
            register(db_path, "CLI-001", "PED-001", "Mouse", "El producto no funciona.")
            with patch.dict(os.environ, {"RECLAMOS_DB": str(db_path)}):
                app = AppTest.from_file(str(app_path), default_timeout=20).run()
                app.sidebar.radio[0].set_value("Consultar reclamos").run()
                app.button[0].click().run()
                self.assertEqual(len(app.error), 1)
                app.text_area[0].set_value("Se revisará el producto recibido.")
                app.button[0].click().run()
                self.assertEqual(app.dataframe[0].value.iloc[0]["Estado"], "En atención")
                next(s for s in app.selectbox if s.label == "Acción").set_value("Resolver reclamo")
                app.text_area[0].set_value("Se entregó el reemplazo autorizado.")
                app.button[0].click().run()
                self.assertEqual(app.dataframe[0].value.iloc[0]["Estado"], "Resuelto")
                app.text_area[0].set_value("El cliente reporta nuevamente la falla.")
                app.button[0].click().run()
                self.assertEqual(app.dataframe[0].value.iloc[0]["Estado"], "En atención")
                self.assertEqual(len(get_history(db_path, 1)), 4)
                next(s for s in app.selectbox if s.label == "Estado").set_value("Resuelto").run()
                self.assertEqual(len(app.dataframe), 0)
                self.assertEqual(len(app.exception), 0)

    def test_csv_preview_confirmation_reimport_and_invalid_file(self):
        from streamlit.testing.v1 import AppTest
        from reclamos.importer import csv_template
        from reclamos.store import list_claims

        app_path = Path(__file__).resolve().parents[1] / "app.py"
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "test.db"
            with patch.dict(os.environ, {"RECLAMOS_DB": str(db_path)}):
                app = AppTest.from_file(str(app_path), default_timeout=20).run()
                app.sidebar.radio[0].set_value("Importar CSV").run()
                app.file_uploader[0].set_value(("casos.csv", csv_template(), "text/csv")).run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(list_claims(db_path)), 0)
                self.assertEqual(len(app.dataframe[0].value), 2)
                next(b for b in app.button if b.label == "Confirmar importación").click().run()
                self.assertIn("Importados: 2", app.success[0].value)
                next(b for b in app.button if b.label == "Confirmar importación").click().run()
                self.assertIn("Importados: 0", app.success[0].value)
                self.assertEqual(len(list_claims(db_path)), 2)
                app.file_uploader[0].set_value(("invalido.csv", b"a,b\n1,2", "text/csv")).run()
                self.assertEqual(len(app.error), 1)
                self.assertFalse(any(b.label == "Confirmar importación" for b in app.button))
                self.assertEqual(len(app.exception), 0)
