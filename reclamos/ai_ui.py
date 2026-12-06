"""Interfaz de asistencia: resultados sugeridos y revisión explícita del encargado."""
import json
import re
import unicodedata

import streamlit as st
from reclamos.ai_client import AIError, read_settings
from reclamos.ai_repository import confirm_categories, get_bundle, review_reply
from reclamos.ai_service import analyze_claim, draft_reply
from reclamos.feedback import show_ai_error, show_error
from reclamos.prompts import ANALYSIS_VERSION, CATEGORIES
from reclamos.review_guidance import reply_review_tips


def mentions_possible_hazard(description):
    """Señala menciones para revisión humana; no determina si existe peligro real."""
    normalized = "".join(c for c in unicodedata.normalize("NFKD", description.casefold())
                         if not unicodedata.combining(c))
    return bool(re.search(r"\b(chisp\w*|humo|hinchad\w*|sobrecalent\w*|quemadur\w*)\b|"
                          r"\bolor\s+a\s+quemado\b|\bdescarga\s+electrica\b", normalized))


def instruction_label(value, task="análisis"):
    """Distingue la versión de instrucciones del número de análisis o borradores."""
    match = re.search(r"-v(\d+)$", value)
    return f"Instrucciones de {task} · versión {match.group(1)}" if match else f"Instrucciones de {task} · versión anterior"


def render_ai(db_path, claim):
    """Presenta sugerencias y edición sin mostrar claves ni realizar consultas al abrir la página."""
    with st.container():
        st.subheader("Asistencia con IA")
        st.write("Analiza el reclamo para obtener un resumen y motivos sugeridos. Revisa los resultados antes de preparar una respuesta.")
        try:
            settings = read_settings()
        except AIError as error:
            st.info(str(error))
            return
        configured = bool(settings.api_key)
        analysis_failed = False
        if not configured:
            st.info("La conexión con el asistente aún no está configurada. Los registros y el seguimiento siguen disponibles.")
        if st.button("Analizar reclamo con IA", key=f"analyze_{claim['id']}", disabled=not configured):
            try:
                with st.spinner("Analizando el reclamo…"):
                    analyze_claim(db_path, claim["id"])
            except (AIError, ValueError) as error:
                show_ai_error(error)
                analysis_failed = True
            else:
                st.session_state["notice"] = "Análisis guardado. Revisa y confirma los motivos sugeridos."
                st.rerun()
        bundle = get_bundle(db_path, claim["id"])
        analysis, review, reply = bundle["analysis"], bundle["review"], bundle["reply"]
        if analysis:
            if analysis_failed:
                st.warning("No se guardó un nuevo análisis. Se muestra el análisis anterior conservado.")
            with st.expander("Detalles del análisis"):
                st.caption(instruction_label(analysis["prompt_version"]),
                           help="Identifica las instrucciones usadas por la IA, no la cantidad de análisis.")
            if analysis["prompt_version"] != ANALYSIS_VERSION:
                st.info("Hay una mejora del asistente disponible. Vuelve a analizar el reclamo antes de generar otra respuesta.")
            result = json.loads(analysis["resultado_json"])
            st.markdown("**Resumen sugerido**")
            st.text(result["resumen"])
            st.markdown("**Información que podría faltar**")
            if result["informacion_faltante"]:
                for item in result["informacion_faltante"]:
                    st.text("• " + item)
            else:
                st.write("El asistente no señaló información adicional.")
            current_review = review if review and review["analisis_id"] == analysis["id"] else None
            initial = json.loads(current_review["motivos_json"]) if current_review else result["motivos"]
            st.caption("Puedes corregir los motivos. El análisis original se conserva para su revisión.")
            with st.form(f"categories_{claim['id']}_{analysis['id']}_{review['id'] if review else 0}"):
                selected = st.multiselect("Motivos del reclamo", CATEGORIES, default=initial)
                confirmed = st.form_submit_button("Confirmar motivos")
            if confirmed:
                try:
                    confirm_categories(db_path, claim["id"], analysis["id"], selected,
                                       expected_review_id=review["id"] if review else None)
                except ValueError as error:
                    show_error(str(error))
                else:
                    st.session_state["notice"] = "Motivos revisados y guardados."
                    st.rerun()
            if st.button("Generar respuesta sugerida", key=f"reply_{claim['id']}",
                         disabled=not configured or current_review is None or analysis["prompt_version"] != ANALYSIS_VERSION):
                try:
                    with st.spinner("Preparando una respuesta…"):
                        draft_reply(db_path, claim["id"])
                except (AIError, ValueError) as error:
                    show_ai_error(error)
                else:
                    st.session_state["notice"] = "Borrador guardado. Revísalo antes de utilizarlo."
                    st.rerun()
            if current_review is None:
                st.caption("Confirma los motivos para habilitar la respuesta sugerida.")
        if reply:
            st.markdown("**Respuesta sugerida**")
            with st.expander("Detalles del borrador"):
                st.caption(instruction_label(reply["prompt_version"], "respuesta"),
                           help="Identifica las instrucciones usadas, no la cantidad de respuestas.")
            st.caption("Este texto no se envía automáticamente ni cambia el estado del reclamo.")
            if not analysis or reply["analisis_id"] != analysis["id"] or not review or reply["revision_motivos_id"] != review["id"]:
                st.info("Este borrador corresponde a una clasificación anterior. Genera otro si los cambios afectan la respuesta.")
            if mentions_possible_hazard(claim["descripcion"]):
                st.warning("El relato menciona un posible riesgo. Revisa si corresponde indicar mantener suspendido el uso, no reconectar ni intentar reparar y solicitar revisión por personal autorizado. No condiciones esa orientación a una foto.")
                st.caption("Este aviso ayuda a revisar el texto; no comprueba que la respuesta sea segura o esté completa.")
            with st.expander("Guía para revisar esta respuesta"):
                st.write("Comprueba que responda a lo relatado, aproveche los datos disponibles y no anuncie operaciones sin autorización.")
                tips = reply_review_tips(json.loads(reply["entrada_json"]))
                for category, tip in tips:
                    st.markdown(f"**{category}**")
                    st.write(tip)
                st.caption("Esta guía usa los motivos confirmados al generar el borrador. No comprueba si el texto es correcto; la decisión corresponde al encargado.")
            with st.form(f"review_reply_{claim['id']}_{reply['id']}_{reply['revision']}"):
                edited = st.text_area("Editar respuesta", value=reply["texto_revisado"] or reply["borrador_original"],
                                      height=240, max_chars=5000)
                checked = st.checkbox("He revisado el contenido y las condiciones ofrecidas al cliente")
                saved = st.form_submit_button("Guardar respuesta revisada")
            if saved:
                if not checked:
                    show_error("Confirma que revisaste la respuesta antes de guardarla.")
                else:
                    try:
                        review_reply(db_path, claim["id"], reply["id"], edited,
                                     expected_revision=reply["revision"], expected_case_version=claim["version"])
                    except ValueError as error:
                        show_error(str(error))
                    else:
                        st.session_state["notice"] = "Respuesta revisada guardada. No se ha enviado al cliente."
                        st.rerun()
            if st.checkbox("Consultar borrador original", key=f"original_{claim['id']}_{reply['id']}"):
                st.text(reply["borrador_original"])
            if reply["revisado_en"]:
                st.caption("Estado de la respuesta: revisada y guardada por el encargado.")
