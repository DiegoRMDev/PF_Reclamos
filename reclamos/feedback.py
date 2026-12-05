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
