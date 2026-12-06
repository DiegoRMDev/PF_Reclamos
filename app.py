"""Nexo Accesorios: registro, importación y seguimiento de reclamos."""
from datetime import datetime
from pathlib import Path
import os
import sqlite3

import streamlit as st
from reclamos.importer import csv_template, import_csv, parse_csv
from reclamos.ai_ui import render_ai
from reclamos.automation import get_config
from reclamos.automation_ui import render_automation, render_reports
from reclamos.analytics_ui import render_indicators
from reclamos.feedback import notify_success, show_error, show_notice
from reclamos.store import (ESTADOS, LIMA, PRODUCTOS, get_history, initialize,
                            list_claims, register, update_status)

# La ruta configurable funciona tanto con Python local como dentro de Docker.
DB_PATH = Path(os.environ.get("RECLAMOS_DB", str(Path(__file__).parent / "data" / "reclamos.db")))


def local_date(value):
    """Presenta las fechas almacenadas en UTC usando la hora de Lima."""
    return datetime.fromisoformat(value).astimezone(LIMA).strftime("%d/%m/%Y %H:%M") if value else "—"


def render_registration():
    """Recoge el reclamo y delega las validaciones y el guardado al módulo de datos."""
    st.subheader("Registrar un reclamo")
    st.write("Ingresa la referencia del cliente, los datos del pedido y lo ocurrido.")
    config = get_config(DB_PATH)
    with st.form("register", clear_on_submit=False):
        left, right = st.columns(2)
        customer = left.text_input("Referencia del cliente", placeholder="CLI-001", max_chars=60)
        order = right.text_input("Número de pedido", placeholder="PED-001", max_chars=60)
        product = st.selectbox("Producto", PRODUCTOS)
        description = st.text_area("Descripción del reclamo", height=160, max_chars=5000,
                                   placeholder="Describe qué ocurrió con el pedido o producto.")
        st.caption(f"Todos los campos son obligatorios. La recepción se registra al guardar. Meta interna: {config['plazo_horas']} horas corridas.")
        submitted = st.form_submit_button("Guardar reclamo", type="primary")
    if submitted:
        try:
            code = register(DB_PATH, customer, order, product, description)
        except ValueError as error:
            show_error(str(error))
        else:
            st.session_state["notice"] = f"Reclamo {code} registrado. Puedes revisarlo en Consultar reclamos."
            st.rerun()


def render_import():
    """Presenta una plantilla y una vista previa antes de confirmar la importación."""
    st.subheader("Importar reclamos")
    st.write("Carga varios reclamos usando la plantilla. Revisa la vista previa antes de confirmar.")
    st.download_button("Descargar plantilla CSV", data=csv_template(),
                       file_name="plantilla_reclamos.csv", mime="text/csv")
    st.caption("Los reclamos ya importados se omiten para evitar duplicados.")
    with st.expander("Cómo preparar el archivo"):
        st.write("Conserva los seis encabezados de la plantilla y asigna un código único a cada reclamo. Un mismo pedido puede tener varios reclamos con códigos diferentes.")
        st.write("Guarda el archivo como CSV UTF-8, con coma o punto y coma. Máximo: 500 reclamos y 1 MB.")
    with st.expander("Productos y fecha de recepción"):
        st.write("Productos permitidos: " + ", ".join(PRODUCTOS) + ".")
        st.write("Si dejas vacía la fecha de recepción, se usará la fecha y hora en que cargues el archivo. Para registrar un reclamo recibido anteriormente, completa su fecha siguiendo el ejemplo de abajo. Todos los reclamos ingresan con estado Pendiente.")
        st.caption("Ejemplo para la columna de fecha: 2026-12-01T10:00:00-05:00 corresponde al 1 de diciembre de 2026 a las 10:00 de la mañana, hora de Perú.")
    uploaded = st.file_uploader("Seleccionar CSV", type=["csv"], key="csv_upload")
    if uploaded is None:
        return
    payload = uploaded.getvalue()
    try:
        rows = parse_csv(payload)
    except ValueError as error:
        show_error(str(error))
        st.info("Corrige el archivo. No se importó ninguna fila.")
        return
    st.caption(f"Vista previa: {len(rows)} filas válidas. Todavía no se han guardado.")
    st.dataframe([{"Origen": r["origen_id"], "Cliente": r["fields"][0],
                   "Pedido": r["fields"][1], "Producto": r["fields"][2],
                   "Descripción": r["fields"][3], "Recepción": local_date(r["received"].isoformat())}
                  for r in rows], hide_index=True, width="stretch")
    if st.button("Confirmar importación", type="primary"):
        try:
            result = import_csv(DB_PATH, payload)
        except ValueError as error:
            show_error(str(error))
        else:
            notify_success(f"Importados: {len(result['created'])}. Ya registrados, sin volver a cargar: {len(result['skipped'])}.")
            if result["created"]:
                st.dataframe(result["created"], hide_index=True, width="stretch")
            if result["skipped"]:
                st.write("Códigos que ya estaban registrados: " + ", ".join(result["skipped"]))


def render_case_data(claim):
    """Presenta los datos originales del caso seleccionado."""
    left, right = st.columns(2)
    left.write(f"Cliente: {claim['referencia_cliente']}")
    right.write(f"Pedido: {claim['pedido']}")
    st.write(f"Producto: {claim['producto']}")
    st.markdown("**Descripción original**")
    st.text(claim["descripcion"])
    st.caption(f"Recepción: {local_date(claim['recibido_en'])} · Límite interno: {local_date(claim['limite_en'])}")
    if claim["resuelto_en"]:
        st.caption(f"Resolución vigente: {local_date(claim['resuelto_en'])}")
    if claim["origen_id"]:
        st.caption(f"Identificador de origen: {claim['origen_id']}")


def render_tracking(claim):
    """Registra acciones justificadas y conserva el historial de atención."""
    st.subheader("Seguimiento e historial")
    if claim["estado"] == "Pendiente":
        st.caption("Registra la primera gestión para iniciar la atención del reclamo.")
    elif claim["estado"] == "En atención":
        st.caption("Agrega una gestión o selecciona Resolver reclamo y describe la solución aplicada.")
    else:
        st.caption("El reclamo está resuelto. Si necesita nueva atención, puedes reabrirlo explicando el motivo.")
    actions = {
        "Pendiente": {"Iniciar atención": "En atención"},
        "En atención": {"Agregar observación": "En atención", "Resolver reclamo": "Resuelto"},
        "Resuelto": {"Reabrir reclamo": "En atención"},
    }[claim["estado"]]
    # La clave cambia con cada versión para no reutilizar notas de otro caso o acción.
    with st.form(f"followup_{claim['id']}_{claim['version']}"):
        action = st.selectbox("Acción", list(actions))
        note = st.text_area("Observación o solución aplicada", max_chars=2000,
                            help="Documenta la acción. Para resolver, describe la solución; para reabrir, explica el motivo.")
        submitted = st.form_submit_button("Guardar seguimiento", type="primary")
    if submitted:
        try:
            update_status(DB_PATH, claim["id"], actions[action], note,
                          expected_version=claim["version"])
        except ValueError as error:
            show_error(str(error))
        else:
            st.session_state["notice"] = f"Seguimiento de {claim['codigo']} guardado."
            st.rerun()
    st.markdown("**Historial de atención**")
    history = get_history(DB_PATH, claim["id"])
    st.dataframe([{"Fecha": local_date(e["fecha"]), "Acción": e["accion"],
                   "Estado anterior": e["estado_anterior"] or "—", "Estado nuevo": e["estado_nuevo"],
                   "Observación": e["observacion"]} for e in history], hide_index=True, width="stretch")


def render_details(claim):
    """Agrupa el detalle en pestañas sin mezclar IA con acciones de seguimiento."""
    st.markdown(f"### {claim['codigo']} · {claim['estado']}")
    # Conserva la pestaña elegida al procesar botones y ejecutar st.rerun().
    data_tab, ai_tab, tracking_tab = st.tabs(
        ["Datos del reclamo", "Asistencia con IA", "Seguimiento e historial"],
        key=f"claim_tabs_{claim['id']}", on_change="rerun")
    with data_tab:
        render_case_data(claim)
    with ai_tab:
        render_ai(DB_PATH, claim)
    with tracking_tab:
        render_tracking(claim)


def render_followup():
    """Combina búsqueda y filtros y permite abrir el historial de cada reclamo."""
    st.subheader("Consulta y seguimiento")
    search = st.text_input("Buscar por código, cliente, pedido, producto o descripción")
    state = st.selectbox("Estado", ("Todos", *ESTADOS))
    left, right = st.columns(2)
    start = left.date_input("Recepción desde", value=None, format="DD/MM/YYYY")
    end = right.date_input("Recepción hasta", value=None, format="DD/MM/YYYY")
    try:
        claims = list_claims(DB_PATH, search, state=None if state == "Todos" else state,
                             date_from=start, date_to=end)
    except ValueError as error:
        show_error(str(error))
        return
    st.caption(f"Coincidencias: {len(claims)}")
    if not claims:
        st.info("No hay reclamos que coincidan con la consulta.")
        return
    st.dataframe([{"Código": c["codigo"], "Cliente": c["referencia_cliente"],
                   "Pedido": c["pedido"], "Producto": c["producto"], "Estado": c["estado"],
                   "Recepción": local_date(c["recibido_en"]),
                   "Límite interno": local_date(c["limite_en"])} for c in claims],
                 hide_index=True, width="stretch")
    selected = st.selectbox("Ver detalle", [c["codigo"] for c in claims])
    render_details(next(c for c in claims if c["codigo"] == selected))


def main():
    """Prepara la base y la navegación y controla los errores de almacenamiento."""
    st.set_page_config(page_title="Nexo Accesorios · Reclamos", page_icon="📋", layout="wide")
    st.title("Nexo Accesorios")
    st.caption("Gestión de reclamos · Registro, seguimiento y asistencia con IA")
    with st.sidebar:
        st.markdown("## Nexo Accesorios")
        st.caption("GESTIÓN DE RECLAMOS")
        st.divider()
        st.markdown("**Menú principal**")
        with st.container(border=True):
            page = st.radio("Sección", ("Inicio e indicadores", "Registrar reclamo", "Consultar reclamos", "Importar CSV",
                                        "Alertas y automatización", "Reportes"), label_visibility="collapsed")
    try:
        initialize(DB_PATH)
        show_notice()
        {"Registrar reclamo": render_registration, "Consultar reclamos": render_followup,
         "Importar CSV": render_import, "Alertas y automatización": lambda: render_automation(DB_PATH),
         "Reportes": lambda: render_reports(DB_PATH), "Inicio e indicadores": lambda: render_indicators(DB_PATH)}[page]()
    except (sqlite3.Error, OSError):
        show_error("No se pudo completar la operación con la base de datos. Revisa el acceso y vuelve a consultar el caso antes de reintentar.")


if __name__ == "__main__":
    main()
