"""Indicadores y visualizaciones; recurrencias sugeridas siempre bajo acción explícita."""
from datetime import datetime
import json

import altair as alt
import pandas as pd
import streamlit as st

from reclamos.ai_client import AIError, read_settings
from reclamos.feedback import show_error
from reclamos.metrics import indicators
from reclamos.prompts import RECURRENCE_VERSION
from reclamos.recurrences import (MAX_SAMPLE, analyze_recurrences, latest_recurrence,
                                  review_recurrence, source_changed)
from reclamos.store import LIMA


def local_date(value):
    return datetime.fromisoformat(value).astimezone(LIMA).strftime("%d/%m/%Y %H:%M:%S")


def period_filters(prefix):
    left, right = st.columns(2)
    start = left.date_input("Recepción desde", value=None, format="DD/MM/YYYY", key=f"{prefix}_from")
    end = right.date_input("Recepción hasta", value=None, format="DD/MM/YYYY", key=f"{prefix}_to")
    st.caption("Fechas de recepción inclusivas en hora de Lima. Sin fechas, se incluyen todos los reclamos.")
    return start, end


def count_chart(counts, label, *, color="#2563A6"):
    """Compara conteos numéricos con etiquetas y detalle al pasar el cursor."""
    frame = pd.DataFrame([{"Etiqueta": key, "Cantidad": value} for key, value in counts.items()])
    chart = alt.Chart(frame).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("Cantidad:Q", title="Reclamos", axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("Etiqueta:N", title=None, sort="-x", axis=alt.Axis(labelLimit=260)),
        color=alt.value(color), tooltip=[alt.Tooltip("Etiqueta:N", title=label), "Cantidad:Q"]
    ).properties(height=max(150, len(frame) * 34))
    st.altair_chart(chart, width="stretch")


def render_indicators(db_path):
    """Muestra datos actuales del periodo sin alterar las capturas de reportes diarios."""
    st.subheader("Inicio e indicadores")
    st.write("Situación actual de los reclamos recibidos en el periodo seleccionado.")
    start, end = period_filters("indicators")
    st.button("Actualizar indicadores")
    try:
        data = indicators(db_path, start, end)
    except ValueError as error:
        show_error(str(error))
        return
    st.caption("Calculado: " + local_date(data["calculado_en"]) + " · Hora de Lima · No es una captura histórica.")
    first, second, third = st.columns(3)
    first.metric("Reclamos del periodo", data["total"])
    second.metric("Abiertos vencidos del periodo", data["abiertos_vencidos"])
    third.metric("Resueltos actuales del periodo", data["resueltos"])
    left, right = st.columns(2)
    percentage = data["porcentaje_resueltos"]
    average = data["promedio_resolucion_horas"]
    left.metric("Resueltos / total del periodo", f"{percentage:.1f} %" if percentage is not None else "Sin datos")
    right.metric("Promedio de resolución", f"{average:.1f} h" if average is not None else "Sin datos")
    st.caption("El promedio considera recepción y cierre vigente de los casos actualmente resueltos. Una reapertura sale del promedio hasta su nueva resolución.")
    if not data["total"]:
        st.info("No hay reclamos en el periodo seleccionado. Los gráficos aparecerán cuando existan datos.")
        return
    # Un gráfico por fila deja espacio para los motivos largos en ventanas estrechas.
    st.markdown("**Reclamos por estado actual**")
    count_chart(data["estados"], "Estado")
    st.markdown("**Motivos confirmados por el encargado**")
    if data["motivos"]:
        count_chart(data["motivos"], "Motivo", color="#18857C")
    else:
        st.info("Todavía no hay motivos confirmados en este periodo.")
    st.caption(f"Con motivos confirmados: {data['con_motivos_confirmados']}. Sin confirmar: {data['sin_motivos_confirmados']}. Se usa la última revisión humana disponible. Un reclamo puede tener varios motivos, por eso su suma puede superar el total.")
    st.markdown("**Reclamos por producto**")
    count_chart({k: v for k, v in data["por_producto"].items() if v}, "Producto")
    st.markdown("**Recepción por día**")
    frame = pd.DataFrame([{"Fecha": day, "Cantidad": count} for day, count in data["por_dia"].items()])
    st.altair_chart(alt.Chart(frame).mark_bar(color="#18857C").encode(
        x=alt.X("Fecha:O", title="Fecha de recepción en Lima"),
        y=alt.Y("Cantidad:Q", title="Reclamos", axis=alt.Axis(tickMinStep=1)),
        tooltip=["Fecha:O", "Cantidad:Q"]).properties(height=220), width="stretch")
    st.caption("Se muestran las fechas que tienen registros dentro del periodo.")
    with st.expander("Consultar los casos incluidos"):
        st.dataframe([{"Código": c["codigo"], "Producto": c["producto"], "Estado actual": c["estado_del_reclamo"],
            "Recepción (Lima)": local_date(c["recibido_en"]),
            "Motivos confirmados": ", ".join(c["motivos_confirmados"]) or "Sin confirmar"}
            for c in data["casos"]], hide_index=True, width="stretch")


def render_recurrences(db_path):
    """Separa muestra original, sugerencia y validación humana de cada resultado."""
    st.subheader("Recurrencias con IA")
    st.write("Busca patrones en los datos actuales del periodo. No modifica los reportes diarios guardados.")
    start, end = period_filters("recurrences")
    try:
        data = indicators(db_path, start, end)
    except ValueError as error:
        show_error(str(error))
        return
    count = min(MAX_SAMPLE, data["total"])
    st.caption(f"Periodo: {data['total']} reclamos. Se enviarán hasta {count} casos recientes, sus textos acotados y conteos calculados. Solo se consulta la IA al pulsar el botón.")
    try:
        configured = bool(read_settings().api_key)
    except AIError as error:
        st.info(str(error))
        configured = False
    if not configured:
        st.info("La conexión de IA no está configurada; los indicadores y reportes siguen disponibles.")
    if count < 2:
        st.info("Se necesitan al menos dos reclamos del periodo. Eso no garantiza que exista un patrón repetido.")
    if st.button("Analizar recurrencias con IA", disabled=not configured or count < 2):
        try:
            with st.spinner("Buscando patrones respaldados por los casos…", show_time=True):
                analyze_recurrences(db_path, start, end)
        except (AIError, ValueError) as error:
            show_error(str(error))
        else:
            st.session_state["notice"] = "Sugerencia de recurrencias guardada. Contrástala con los casos utilizados."
            st.rerun()
    analysis = latest_recurrence(db_path, start, end)
    if not analysis:
        return
    if analysis["prompt_version"] != RECURRENCE_VERSION:
        st.info("Hay instrucciones de recurrencias actualizadas. El resultado guardado se conserva; vuelve a analizar para aplicar la mejora.")
    context = json.loads(analysis["entrada_json"])
    result = json.loads(analysis["resultado_json"])
    st.caption(f"Resultado guardado: {local_date(analysis['fecha'])} · Revisión: {analysis['revision']}")
    st.caption(f"Captura de datos: {local_date(analysis['calculado_en'])} · Casos utilizados: {len(context['muestra'])} de {context['conteos']['total']}")
    if source_changed(db_path, analysis):
        st.info("Los datos del periodo cambiaron. Este resultado corresponde a la captura indicada; puedes generar otro para revisar la situación actual.")
    st.write(result["observacion"])
    if not result["hallazgos"]:
        st.info("La IA no identificó recurrencias suficientes en esta muestra.")
    for index, finding in enumerate(result["hallazgos"], 1):
        st.markdown(f"**Hallazgo {index}**")
        st.write(finding["problema"])
        st.caption("Casos de respaldo: " + ", ".join(finding["codigos"]))
        st.write("Recomendación sugerida: " + finding["recomendacion"])
    st.caption("Que un código exista no demuestra el hallazgo. Revisa que los textos usados realmente respalden cada afirmación. No se ejecutan recomendaciones automáticamente.")
    with st.expander("Casos y conteos utilizados en esta captura"):
        st.caption(f"Total del periodo al consultar: {context['conteos']['total']} · Abiertos vencidos del periodo: {context['conteos']['abiertos_vencidos']}")
        st.dataframe([{"Estado al consultar": state, "Cantidad": total}
                      for state, total in context["conteos"]["estados"].items()], hide_index=True, width="stretch")
        if context["conteos"]["motivos"]:
            st.dataframe([{"Motivo confirmado": reason, "Cantidad": total}
                          for reason, total in context["conteos"]["motivos"].items()], hide_index=True, width="stretch")
        st.dataframe([{"Código": c["codigo"], "Producto": c["producto"], "Texto enviado": c["descripcion"],
                       "Motivos confirmados": ", ".join(c["motivos_confirmados"]) or "Sin confirmar"}
                      for c in context["muestra"]], hide_index=True, width="stretch")
        st.caption(f"Textos recortados: {context['cobertura']['textos_recortados']}. No se incluyen automáticamente referencias de cliente ni números de pedido; los textos libres pueden contener datos introducidos por el operador.")
    with st.form(f"review_recurrence_{analysis['id']}_{analysis['version']}"):
        decision = st.selectbox("Resultado de la revisión", ("Respaldado", "Requiere corrección"),
                                index=1 if analysis["revision"] == "Requiere corrección" else 0)
        note = st.text_area("Observación de la revisión", value=analysis["nota_revision"], max_chars=1000)
        checked = st.checkbox("He contrastado los hallazgos con los casos de esta captura")
        submitted = st.form_submit_button("Guardar revisión de recurrencias")
    if submitted:
        if not checked:
            show_error("Confirma que contrastaste el resultado con los casos antes de guardar.")
        else:
            try:
                review_recurrence(db_path, analysis["id"], decision, note, expected_version=analysis["version"])
            except ValueError as error:
                show_error(str(error))
            else:
                st.session_state["notice"] = "Revisión de recurrencias guardada. El resultado original se conserva."
                st.rerun()
