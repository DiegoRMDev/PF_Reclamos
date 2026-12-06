"""Avisos breves para acciones y errores legibles junto al formulario."""
import streamlit as st


def notify_success(message):
    """Confirma una acción completada sin dejar un bloque de éxito permanente."""
    st.toast(message, icon="✅", duration=5)


def show_notice():
    """Consume una sola vez la confirmación pendiente después de st.rerun()."""
    notice = st.session_state.pop("notice", None)
    if notice:
        notify_success(notice)


def show_error(message):
    """Llama la atención con un toast y conserva la explicación para corregirla."""
    st.error(str(message))
    st.toast("No se completó la acción. Revisa el mensaje junto al formulario.",
             icon="⚠️", duration=6)


def show_ai_error(error):
    """Da una indicación breve y deja el diagnóstico seguro en un apartado opcional."""
    from reclamos.ai_client import AIError
    if not isinstance(error, AIError) or error.http_status is None:
        show_error(str(error))
        return
    status = error.http_status
    if status == 429:
        message = "El asistente alcanzó su límite de uso. Inténtalo más tarde."
    elif status in (401, 403):
        message = "El asistente no está disponible. Solicita revisar su configuración."
    elif status == 413 or error.provider_code == "context_length_exceeded":
        message = "Hay demasiada información para esta consulta. Reduce el periodo o el contenido e inténtalo de nuevo."
    elif status >= 500:
        message = "El asistente está temporalmente fuera de servicio. Inténtalo más tarde."
    else:
        message = "El asistente no pudo completar la consulta. Inténtalo de nuevo; si continúa, solicita ayuda."
    show_error(message)
    with st.expander("Detalles para soporte"):
        # El cliente ya limita este texto a diagnósticos permitidos, sin claves ni respuestas crudas.
        st.text(str(error))
