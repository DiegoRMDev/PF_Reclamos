"""Recorridos del asistente con transporte sustituido; no requieren clave real."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest
from reclamos.ai_client import AIError, DEFAULT_MODEL, GroqClient, Settings
from reclamos.ai_service import analyze_claim, draft_reply
from reclamos.ai_repository import confirm_categories, get_bundle
from reclamos.prompts import ANALYSIS_VERSION, REPLY_VERSION
from reclamos.store import connect, initialize, register


class AIUITests(unittest.TestCase):
    def test_guidance_uses_confirmed_reasons_of_reply_and_preserves_original_after_changes(self):
        with connect(self.path) as db:
            db.execute("UPDATE reclamos SET producto = ?, descripcion = ? WHERE id = 1",
                       ("Cámara web", "La cámara llegó tarde y con una grieta en el soporte."))
        client = Mock(generate=Mock(side_effect=self.fixture))
        analysis_id = analyze_claim(self.path, 1, client=client)
        review_id = confirm_categories(self.path, 1, analysis_id,
            ["Daño físico", "Entrega y retrasos"], expected_review_id=None)
        draft_reply(self.path, 1, client=client)
        before = get_bundle(self.path, 1)["reply"]
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.ai_ui.read_settings", return_value=Settings("clave-ficticia")):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Consultar reclamos").run()
            guide = next(e for e in app.expander if e.label == "Guía para revisar esta respuesta")
            text = " ".join(w.value for w in guide.markdown)
            self.assertIn("Daño físico", text)
            self.assertIn("Entrega y retrasos", text)
            self.assertNotIn("Cobros y reembolsos", text)
            confirm_categories(self.path, 1, analysis_id, ["Producto incorrecto"], expected_review_id=review_id)
            app.run()
            guide = next(e for e in app.expander if e.label == "Guía para revisar esta respuesta")
            text = " ".join(w.value for w in guide.markdown)
            self.assertIn("Daño físico", text)
            self.assertNotIn("Producto incorrecto", text)
            self.assertTrue(any("clasificación anterior" in i.value for i in app.info))
            self.assertEqual(get_bundle(self.path, 1)["reply"], before)
            self.assertEqual(client.generate.call_count, 2)
            self.assertEqual(len(app.exception), 0)

    def test_possible_hazard_notice_does_not_rewrite_reply_or_change_save_flow(self):
        with connect(self.path) as db:
            db.execute("UPDATE reclamos SET descripcion = ? WHERE id = 1",
                       ("El cargador emitió chispas; lo desconecté y dejé de usarlo.",))
        client = Mock(generate=Mock(side_effect=self.fixture))
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.ai_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.ai_service.GroqClient", return_value=client):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Consultar reclamos").run()
            app.session_state["claim_tabs_1"] = "Asistencia con IA"
            app.run()
            next(b for b in app.button if b.label == "Analizar reclamo con IA").click().run()
            next(b for b in app.button if b.label == "Confirmar motivos").click().run()
            next(b for b in app.button if b.label == "Generar respuesta sugerida").click().run()
            original = get_bundle(self.path, 1)["reply"]["borrador_original"]
            self.assertTrue(any("posible riesgo" in w.value for w in app.warning))
            edited = next(t for t in app.text_area if t.label == "Editar respuesta")
            self.assertEqual(edited.value, original)
            edited.set_value("Según nos indica, hubo chispas. Mantenga suspendido el uso, no lo reconecte ni intente repararlo. Solicite revisión por personal autorizado.")
            next(c for c in app.checkbox if c.label == "He revisado el contenido y las condiciones ofrecidas al cliente").check()
            next(b for b in app.button if b.label == "Guardar respuesta revisada").click().run()
            self.assertEqual(len(app.exception), 0)
            after = get_bundle(self.path, 1)
            self.assertEqual(after["reply"]["borrador_original"], original)
            self.assertNotEqual(after["reply"]["texto_revisado"], original)
            self.assertEqual(after["case"]["estado"], "Pendiente")
            self.assertEqual(client.generate.call_count, 2)

    def assert_success_toast_once(self, app):
        """Cada guardado confirma una vez y no reaparece en la siguiente recarga."""
        self.assertEqual(len(app.get("toast")), 1)
        self.assertEqual(app.get("toast")[0].proto.duration, 5)
        self.assertEqual(len(app.success), 0)
        app.run()
        self.assertEqual(len(app.get("toast")), 0)
        self.assertEqual(len(app.exception), 0)

    def assert_ai_tab_active(self, app):
        """Comprueba el estado persistido y la selección enviada al navegador."""
        self.assertEqual(app.session_state["claim_tabs_1"], "Asistencia con IA")
        container = next(node for node in app if node.type == "tab_container")
        self.assertEqual(container.proto.tab_container.default_tab_index, 1)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.db"
        initialize(self.path)
        register(self.path, "CLI-001", "PED-001", "Teclado", "El teclado no funciona al conectarlo.")
        self.app_path = Path(__file__).resolve().parents[1] / "app.py"

    def fixture(self, task, snapshot):
        result = ({"resumen": "El cliente informa una falla del teclado.",
                   "motivos": ["Funcionamiento del producto"], "informacion_faltante": []}
                  if task == "analysis" else {"borrador": "Lamentamos el inconveniente. Revisaremos el caso para orientarle sobre los siguientes pasos de atención."})
        return {"result": result, "original": json.dumps(result, ensure_ascii=False),
                "model": DEFAULT_MODEL, "prompt_version": ANALYSIS_VERSION if task == "analysis" else REPLY_VERSION,
                "elapsed_ms": 100, "total_tokens": 120}

    def test_analyze_confirm_edit_reply_and_preserve_state(self):
        client = Mock()
        client.generate.side_effect = self.fixture
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.ai_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.ai_service.GroqClient", return_value=client):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Consultar reclamos").run()
            self.assertEqual(client.generate.call_count, 0)
            self.assertEqual(len(app.get("toast")), 0)
            self.assertEqual([tab.label for tab in app.tabs],
                             ["Datos del reclamo", "Asistencia con IA", "Seguimiento e historial"])
            self.assertTrue(any("El teclado no funciona" in t.value for t in app.tabs[0].text))
            self.assertTrue(any(b.label == "Analizar reclamo con IA" for b in app.tabs[1].button))
            self.assertFalse(any(b.label == "Guardar seguimiento" for b in app.tabs[1].button))
            self.assertTrue(any(b.label == "Guardar seguimiento" for b in app.tabs[2].button))
            app.session_state["claim_tabs_1"] = "Asistencia con IA"
            app.run()
            next(b for b in app.button if b.label == "Analizar reclamo con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assert_ai_tab_active(app)
            self.assert_success_toast_once(app)
            self.assertTrue(next(b for b in app.button if b.label == "Generar respuesta sugerida").disabled)
            app.multiselect[0].set_value(["Producto incorrecto"])
            next(b for b in app.button if b.label == "Confirmar motivos").click().run()
            self.assert_ai_tab_active(app)
            self.assert_success_toast_once(app)
            next(b for b in app.button if b.label == "Generar respuesta sugerida").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assert_ai_tab_active(app)
            self.assert_success_toast_once(app)
            next(b for b in app.button if b.label == "Guardar respuesta revisada").click().run()
            self.assertTrue(any("Confirma" in e.value for e in app.error))
            self.assertEqual(app.get("toast")[0].proto.duration, 6)
            self.assert_ai_tab_active(app)
            next(t for t in app.text_area if t.label == "Editar respuesta").set_value(
                "Respuesta revisada: verificaremos el caso registrado y le orientaremos sobre el siguiente paso.")
            next(c for c in app.checkbox if c.label.startswith("He revisado")).check()
            next(b for b in app.button if b.label == "Guardar respuesta revisada").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assert_ai_tab_active(app)
            self.assert_success_toast_once(app)
            next(c for c in app.checkbox if c.label == "Consultar borrador original").check().run()
            self.assert_ai_tab_active(app)
            bundle = get_bundle(self.path, 1)
            self.assertEqual(bundle["case"]["estado"], "Pendiente")
            self.assertNotEqual(bundle["reply"]["borrador_original"], bundle["reply"]["texto_revisado"])
            self.assertEqual(json.loads(bundle["analysis"]["resultado_json"])["motivos"], ["Funcionamiento del producto"])
            self.assertEqual(json.loads(bundle["review"]["motivos_json"]), ["Producto incorrecto"])
            self.assertEqual(client.generate.call_count, 2)
            self.assertTrue(any(t.label == "Editar respuesta" for t in app.tabs[1].text_area))
            self.assertFalse(any(t.label == "Editar respuesta" for t in app.tabs[2].text_area))

    def test_error_shown_without_creating_analysis_or_changing_case(self):
        client = Mock()
        client.generate.side_effect = AIError("Sin conexión con Groq.")
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.ai_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.ai_service.GroqClient", return_value=client):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Consultar reclamos").run()
            app.session_state["claim_tabs_1"] = "Asistencia con IA"
            app.run()
            next(b for b in app.button if b.label == "Analizar reclamo con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assert_ai_tab_active(app)
            self.assertEqual(app.error[0].value, "Sin conexión con Groq.")
            self.assertEqual(app.get("toast")[0].proto.duration, 6)
            app.run()
            self.assertEqual(len(app.get("toast")), 0)
            bundle = get_bundle(self.path, 1)
            self.assertIsNone(bundle["analysis"])
            self.assertEqual(bundle["case"]["estado"], "Pendiente")

    def test_failed_http_request_labels_the_preserved_old_analysis(self):
        old = self.fixture("analysis", {})
        old["prompt_version"] = "analisis-v1"
        seed_client = Mock()
        seed_client.generate.return_value = old
        analyze_claim(self.path, 1, client=seed_client)
        before = get_bundle(self.path, 1)
        response = Mock(status_code=400, json=Mock(return_value={
            "error": {"code": "json_validate_failed", "message": "NO MOSTRAR"}}))
        post = Mock(return_value=response)
        client = GroqClient(Settings("clave-ficticia"), transport=post)
        with patch.dict(os.environ, {"RECLAMOS_DB": str(self.path)}), \
             patch("reclamos.ai_ui.read_settings", return_value=Settings("clave-ficticia")), \
             patch("reclamos.ai_service.GroqClient", return_value=client):
            app = AppTest.from_file(str(self.app_path), default_timeout=20).run()
            app.sidebar.radio[0].set_value("Consultar reclamos").run()
            app.session_state["claim_tabs_1"] = "Asistencia con IA"
            app.run()
            next(b for b in app.button if b.label == "Analizar reclamo con IA").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertNotIn("HTTP", app.error[0].value)
            self.assertTrue(any("HTTP 400" in t.value and "json_validate_failed" in t.value for t in app.text))
            self.assertTrue(any(e.label == "Detalles para soporte" for e in app.expander))
            self.assertTrue(any("análisis anterior conservado" in w.value for w in app.warning))
            self.assertTrue(any("Instrucciones de análisis · versión 1" in c.value for c in app.caption))
            self.assertTrue(next(b for b in app.button if b.label == "Generar respuesta sugerida").disabled)
            self.assert_ai_tab_active(app)
            self.assertEqual(get_bundle(self.path, 1), before)
            self.assertEqual(post.call_count, 1)
