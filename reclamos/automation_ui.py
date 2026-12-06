"""Pantallas de alertas, configuración, ejecuciones y reportes persistidos."""
from datetime import datetime, time
import json

import streamlit as st

from reclamos.automation import (generate_daily_report, get_config, list_alerts,
    list_executions, list_reports, save_config, scan_deadlines, service_status)
from reclamos.feedback import show_error
from reclamos.exports import report_payload, report_to_excel
from reclamos.store import LIMA


def local_date(value):
    return datetime.fromisoformat(value).astimezone(LIMA).strftime("%d/%m/%Y %H:%M:%S") if value else "—"


def execution_summary(value):
    """Presenta los resultados de la tarea sin mostrar JSON al encargado."""
    labels = {"vencidos": "Vencidos", "nuevas": "Alertas nuevas", "finalizadas": "Alertas finalizadas",
              "creados": "Reportes nuevos", "reclamos": "Reclamos incluidos"}
    try:
        counts = json.loads(value)
    except (ValueError, TypeError):
        return "Sin resumen disponible"
    if not isinstance(counts, dict):
        return "Sin resumen disponible"
    return " · ".join(f"{label}: {counts[key]}" for key, label in labels.items()
                      if key in counts and type(counts[key]) is int) or "Sin resumen disponible"


def render_automation(db_path):
    """Muestra datos reales del proceso sin iniciarlo ni ejecutar tareas al consultar."""
    st.subheader("Alertas y automatización")
    st.button("Actualizar panel", key="refresh_automation")
    service = service_status(db_path)
    config = get_config(db_path)
    if service["estado"] == "En ejecución":
        st.caption("Servicio automático en ejecución · Última señal: " + local_date(service["ultima_senal"]))
    elif service["estado"] == "Sin señal reciente":
        st.warning("El servicio automático no tiene una señal reciente. Comprueba que esté iniciado; mientras tanto, puedes revisar los vencimientos con el botón.")
    else:
        st.info("El servicio automático está detenido o todavía no se inició. Las revisiones manuales siguen disponibles.")
    st.caption("Pulsa Actualizar panel para consultar los últimos cambios.")
    alerts_tab, config_tab, executions_tab = st.tabs(
        ["Alertas", "Servicio y configuración", "Ejecuciones"], key="automation_tabs", on_change="rerun")
    with alerts_tab:
        st.write("Reclamos que siguen abiertos y alcanzaron su límite de atención.")
        st.caption("El plazo es una meta interna de atención, no un plazo legal.")
        if st.button("Revisar vencimientos ahora"):
            try:
                result = scan_deadlines(db_path)
            except (ValueError, OSError) as error:
                show_error(str(error))
            else:
                st.session_state["notice"] = f"Revisión terminada: {result['vencidos']} vencidos; {result['nuevas']} alertas nuevas."
                st.rerun()
        include_history = st.checkbox("Incluir alertas finalizadas")
        alerts = list_alerts(db_path, active_only=not include_history)
        if not alerts:
            st.info("No hay alertas registradas para esta vista.")
        else:
            st.dataframe([{"Reclamo": f"REC-{a['reclamo_id']:04d}", "Producto": a["producto"],
                "Estado actual": a["estado"], "Límite interno": local_date(a["limite_en"]),
                "Detectada": local_date(a["detectada_en"]), "Alerta": "Activa" if a["activa"] else "Finalizada",
                "Finalizada": local_date(a["finalizada_en"]), "Motivo de finalización": a["motivo_fin"] or "—"}
                for a in alerts], hide_index=True, width="stretch")
    with config_tab:
        st.write("Estado del servicio: " + service["estado"])
        st.write("Última señal: " + local_date(service["ultima_senal"]))
        st.write("Próxima revisión prevista: " + local_date(service["proxima_revision"]))
        st.write("Próximo reporte previsto: " + local_date(service["proximo_reporte"]))
        st.caption("Las tareas programadas se realizan mientras el servicio esté en ejecución.")
        with st.form(f"automation_config_{config['version']}"):
            hours = st.number_input("Plazo interno para nuevos reclamos y reaperturas (horas)",
                                    min_value=1, max_value=720, value=config["plazo_horas"])
            interval = st.number_input("Frecuencia de revisión (segundos)", min_value=5, max_value=3600,
                                       value=config["intervalo_segundos"], step=5)
            report_time = st.time_input("Hora del reporte diario", value=time.fromisoformat(config["hora_reporte"]), step=60)
            st.caption("El nuevo plazo se aplica a futuros reclamos y reaperturas. Los límites existentes se conservan.")
            submitted = st.form_submit_button("Guardar configuración")
        if submitted:
            try:
                save_config(db_path, int(hours), int(interval), report_time.strftime("%H:%M"), expected_version=config["version"])
            except ValueError as error:
                show_error(str(error))
            else:
                st.session_state["notice"] = "Configuración guardada. Los límites existentes se conservan."
                st.rerun()
    with executions_tab:
        st.caption("Últimas 100 tareas. El origen indica si se iniciaron automáticamente o con un botón.")
        executions = list_executions(db_path)
        if not executions:
            st.info("Todavía no hay ejecuciones registradas.")
        else:
            st.dataframe([{"Tarea": e["tarea"], "Origen": e["origen"], "Inicio": local_date(e["inicio"]),
                "Fin": local_date(e["fin"]), "Resultado": e["resultado"],
                "Resumen": execution_summary(e["conteos_json"]), "Detalle": e["detalle"]} for e in executions],
                hide_index=True, width="stretch")


def render_daily_reports(db_path):
    """Consulta capturas diarias calculadas por código, sin llamadas a IA."""
    st.subheader("Reportes diarios")
    config = get_config(db_path)
    st.write(f"El reporte del día anterior se genera a las {config['hora_reporte']} si el servicio automático está iniciado.")
    st.caption("El reporte conserva la información del momento en que se generó, aunque después cambien los reclamos.")
    if st.button("Generar reporte de ayer"):
        try:
            result = generate_daily_report(db_path)
        except (ValueError, OSError) as error:
            show_error(str(error))
        else:
            st.session_state["notice"] = "Reporte de ayer guardado." if result["creados"] else "El reporte de ayer ya existe. Se conserva sin cambios."
            st.rerun()
    st.button("Actualizar reportes")
    reports = list_reports(db_path)
    if not reports:
        st.info("Todavía no hay reportes diarios guardados.")
        return
    selected = st.selectbox("Día de recepción del reporte", [r["dia"] for r in reports],
                           format_func=lambda day: datetime.fromisoformat(day).strftime("%d/%m/%Y"))
    report = next(r for r in reports if r["dia"] == selected)
    data = json.loads(report["resultado_json"])
    st.caption(f"Generado: {local_date(report['generado_en'])} · Origen: {report['origen']}")
    st.caption("Reclamos recibidos el " + datetime.fromisoformat(report["dia"]).strftime("%d/%m/%Y"))
    left, right = st.columns(2)
    left.metric("Reclamos recibidos en el periodo", data["total"], border=True)
    right.metric("Abiertos vencidos de todos los días", data["vencidos_globales"], border=True)
    st.caption(f"Incluye vencidos de cualquier fecha. De ellos, {data['vencidos']} se recibieron el día seleccionado.")
    st.dataframe([{"Estado al generar": k, "Cantidad": v} for k, v in data["estados"].items()],
                 hide_index=True, width="stretch")
    from reclamos.analytics_ui import count_chart
    st.markdown("**Estados al generar el reporte**")
    if data["total"]:
        count_chart(data["estados"], "Estado al generar")
    else:
        st.info("No se recibieron reclamos ese día.")
    st.write("Reclamos incluidos: " + (", ".join(data["codigos"]) or "Sin registros"))
    st.write("Vencidos incluidos: " + (", ".join(data["codigos_vencidos"]) or "Ninguno"))
    st.write("Vencidos de todos los días al generar: " + (", ".join(data["codigos_vencidos_globales"]) or "Ninguno"))
    export = report_payload(report)
    st.download_button("Descargar reporte JSON", json.dumps(export, ensure_ascii=False, indent=2),
                       file_name=f"reporte_{report['dia']}.json", mime="application/json")
    st.download_button("Descargar también en Excel", report_to_excel(report),
                       file_name=f"reporte_{report['dia']}.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def render_reports(db_path):
    daily, recurring = st.tabs(["Reportes diarios", "Recurrencias con IA"], key="reports_tabs", on_change="rerun")
    with daily:
        render_daily_reports(db_path)
    with recurring:
        from reclamos.analytics_ui import render_recurrences
        render_recurrences(db_path)
