"""Módulo 1: registro y consulta. Ejecutar: python -m streamlit run app.py"""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import os
import sqlite3

import streamlit as st
from reclamos.store import PRODUCTOS, initialize, list_claims, register

DB_PATH = Path(os.environ.get("RECLAMOS_DB", str(Path(__file__).parent / "data" / "reclamos.db")))
LIMA = timezone(timedelta(hours=-5))


def local_date(value):
    return datetime.fromisoformat(value).astimezone(LIMA).strftime("%d/%m/%Y %H:%M")


st.set_page_config(page_title="Atención de reclamos", page_icon="📋", layout="wide")
st.title("Atención de reclamos")
st.caption("Tienda de accesorios tecnológicos · Registro y consulta")
try:
    initialize(DB_PATH)
except (sqlite3.Error, OSError):
    st.error("No se pudo abrir la base de datos. Revisa el acceso a la carpeta de datos.")
    st.stop()

st.sidebar.title("Navegación")
page = st.sidebar.radio("Sección", ("Registrar reclamo", "Consultar reclamos"))
st.sidebar.caption("Primera versión: registro y consulta. Los demás módulos se incorporarán por etapas.")

if page == "Registrar reclamo":
    st.subheader("Registrar un reclamo")
    st.write("Ingresa la referencia del cliente, los datos del pedido y lo ocurrido.")
    notice = st.session_state.pop("notice", None)
    if notice:
        st.success(notice)
    with st.form("register", clear_on_submit=False):
        left, right = st.columns(2)
        customer = left.text_input("Referencia del cliente", placeholder="CLI-001", max_chars=60)
        order = right.text_input("Número de pedido", placeholder="PED-001", max_chars=60)
        product = st.selectbox("Producto", PRODUCTOS)
        description = st.text_area("Descripción del reclamo", height=160, max_chars=5000,
                                   placeholder="Describe qué ocurrió con el pedido o producto.")
        st.caption("Todos los campos son obligatorios. La recepción se registra al guardar. Meta interna inicial: 48 horas corridas.")
        submitted = st.form_submit_button("Guardar reclamo", type="primary")
    if submitted:
        try:
            code = register(DB_PATH, customer, order, product, description)
        except ValueError as error:
            st.error(str(error))
        except (sqlite3.Error, OSError):
            st.error("No se pudo guardar el reclamo. Revisa la base de datos antes de reintentar.")
        else:
            st.session_state["notice"] = f"Reclamo {code} registrado. Puedes revisarlo en Consultar reclamos."
            st.rerun()
else:
    st.subheader("Consultar reclamos")
    search = st.text_input("Buscar por código, cliente, pedido, producto o descripción")
    try:
        claims = list_claims(DB_PATH, search)
    except (sqlite3.Error, OSError):
        st.error("No se pudieron consultar los reclamos.")
        st.stop()
    st.caption(f"Coincidencias: {len(claims)} · Fechas en hora de Lima")
    if not claims:
        st.info("No hay reclamos que coincidan con la consulta.")
    else:
        st.dataframe([{"Código": c["codigo"], "Cliente": c["referencia_cliente"],
                       "Pedido": c["pedido"], "Producto": c["producto"], "Estado": c["estado"],
                       "Recepción": local_date(c["recibido_en"]),
                       "Límite interno": local_date(c["limite_en"])} for c in claims],
                     hide_index=True, width="stretch")
        selected = st.selectbox("Ver detalle", [c["codigo"] for c in claims])
        claim = next(c for c in claims if c["codigo"] == selected)
        st.markdown("**Descripción original**")
        st.text(claim["descripcion"])
        st.caption("El seguimiento y el análisis con IA se incorporarán en los próximos módulos.")
