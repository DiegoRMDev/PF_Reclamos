"""Alertas idempotentes, reportes diarios y coordinación del proceso automático."""
from datetime import datetime, time, timedelta
import json
from time import monotonic

from reclamos.store import LIMA, connect, utc_now

LEASE_SECONDS = 30


def initialize_automation_tables(db):
    """Amplía la base sin alterar reclamos, plazos ni resultados anteriores."""
    statements = (
        """CREATE TABLE IF NOT EXISTS configuracion (
            id INTEGER PRIMARY KEY CHECK(id = 1), plazo_horas INTEGER NOT NULL,
            intervalo_segundos INTEGER NOT NULL, hora_reporte TEXT NOT NULL,
            version INTEGER NOT NULL DEFAULT 0)""",
        """CREATE TABLE IF NOT EXISTS alertas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reclamo_id INTEGER NOT NULL REFERENCES reclamos(id), limite_en TEXT NOT NULL,
            detectada_en TEXT NOT NULL, activa INTEGER NOT NULL DEFAULT 1 CHECK(activa IN (0,1)),
            finalizada_en TEXT, motivo_fin TEXT, UNIQUE(reclamo_id, limite_en))""",
        """CREATE TABLE IF NOT EXISTS ejecuciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT, tarea TEXT NOT NULL, origen TEXT NOT NULL,
            inicio TEXT NOT NULL, fin TEXT, resultado TEXT NOT NULL,
            conteos_json TEXT NOT NULL DEFAULT '{}', detalle TEXT NOT NULL DEFAULT '', propietario TEXT)""",
        """CREATE TABLE IF NOT EXISTS reportes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, dia TEXT NOT NULL UNIQUE,
            periodo_desde TEXT NOT NULL, periodo_hasta TEXT NOT NULL, generado_en TEXT NOT NULL,
            origen TEXT NOT NULL, resultado_json TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS servicio_automatico (
            id INTEGER PRIMARY KEY CHECK(id = 1), propietario TEXT, concesion_hasta TEXT,
            estado TEXT NOT NULL DEFAULT 'Sin iniciar', iniciado_en TEXT, ultima_senal TEXT,
            proxima_revision TEXT, proximo_reporte TEXT)""",
    )
    for statement in statements:
        db.execute(statement)
    db.execute("INSERT OR IGNORE INTO configuracion VALUES (1, 48, 60, '09:00', 0)")
    db.execute("INSERT OR IGNORE INTO servicio_automatico(id) VALUES (1)")
    db.execute("CREATE INDEX IF NOT EXISTS idx_alertas_activas ON alertas(activa, reclamo_id)")


def read_config(db):
    """Lee una configuración usando la transacción del llamador."""
    return dict(db.execute("SELECT * FROM configuracion WHERE id = 1").fetchone())


def get_config(db_path):
    with connect(db_path) as db:
        return read_config(db)


def save_config(db_path, hours, interval, report_time, *, expected_version):
    """Aplica nuevos plazos a futuros registros y reaperturas, con control de versión."""
    if type(hours) is not int or not 1 <= hours <= 720:
        raise ValueError("El plazo interno debe estar entre 1 y 720 horas.")
    if type(interval) is not int or not 5 <= interval <= 3600:
        raise ValueError("La revisión debe estar entre 5 y 3600 segundos.")
    if not isinstance(report_time, str):
        raise ValueError("La hora del reporte debe usar HH:MM.")
    try:
        parsed = time.fromisoformat(report_time)
    except ValueError:
        raise ValueError("La hora del reporte debe usar HH:MM.") from None
    if parsed.tzinfo is not None or parsed.strftime("%H:%M") != report_time:
        raise ValueError("La hora del reporte debe usar HH:MM.")
    with connect(db_path) as db:
        cursor = db.execute("""UPDATE configuracion SET plazo_horas = ?, intervalo_segundos = ?,
            hora_reporte = ?, version = version + 1 WHERE id = 1 AND version = ?""",
            (hours, interval, report_time, expected_version))
        if cursor.rowcount != 1:
            raise ValueError("La configuración cambió en otra sesión. Actualiza antes de guardarla.")


def close_obsolete_alerts(db, at, claim_id=None):
    """Finaliza alertas que ya no corresponden conservando sus registros."""
    params = []
    condition = "activa = 1"
    if claim_id is not None:
        condition += " AND reclamo_id = ?"
        params.append(claim_id)
    rows = db.execute(f"SELECT * FROM alertas WHERE {condition}", params).fetchall()
    closed = 0
    for alert in rows:
        case = db.execute("SELECT estado, limite_en FROM reclamos WHERE id = ?",
                          (alert["reclamo_id"],)).fetchone()
        reason = ("Reclamo resuelto" if case["estado"] == "Resuelto" else
                  "Plazo reemplazado por reapertura" if case["limite_en"] != alert["limite_en"] else None)
        if reason:
            db.execute("UPDATE alertas SET activa = 0, finalizada_en = ?, motivo_fin = ? WHERE id = ?",
                       (at.isoformat(), reason, alert["id"]))
            closed += 1
    return closed


def _check_owner(db, owner, at):
    if owner is None:
        return
    row = db.execute("SELECT * FROM servicio_automatico WHERE id = 1").fetchone()
    if row["propietario"] != owner or not row["concesion_hasta"] or at >= datetime.fromisoformat(row["concesion_hasta"]):
        raise ValueError("La ejecución ya no pertenece al proceso automático activo.")


def _run_task(db_path, task, source, at, operation, owner=None):
    """Registra cada intento y revierte la tarea completa si falla."""
    if source not in ("Automático", "Manual"):
        raise ValueError("Origen de ejecución inválido.")
    started = monotonic()
    with connect(db_path) as db:
        execution_id = db.execute("""INSERT INTO ejecuciones(tarea, origen, inicio, resultado, propietario)
            VALUES (?, ?, ?, 'En curso', ?)""", (task, source, at.isoformat(), owner)).lastrowid
    try:
        with connect(db_path) as db:
            db.execute("BEGIN IMMEDIATE")
            _check_owner(db, owner, at + timedelta(seconds=monotonic() - started))
            result = operation(db)
            db.execute("UPDATE ejecuciones SET fin = ?, resultado = 'Correcto', conteos_json = ? WHERE id = ?",
                       ((at + timedelta(seconds=monotonic() - started)).isoformat(),
                        json.dumps(result, ensure_ascii=False), execution_id))
        return result
    except Exception:
        with connect(db_path) as db:
            db.execute("UPDATE ejecuciones SET fin = ?, resultado = 'Error', detalle = ? WHERE id = ?",
                       ((at + timedelta(seconds=monotonic() - started)).isoformat(),
                        "La tarea falló; sus cambios fueron revertidos.", execution_id))
        raise


def scan_deadlines(db_path, *, now=None, source="Manual", owner=None):
    """Detecta plazos alcanzados sin duplicar alertas ni cambiar estados de reclamos."""
    at = utc_now(now)

    def operation(db):
        closed = close_obsolete_alerts(db, at)
        created, overdue = 0, 0
        for row in db.execute("SELECT id, limite_en FROM reclamos WHERE estado != 'Resuelto'").fetchall():
            if datetime.fromisoformat(row["limite_en"]) <= at:
                overdue += 1
                cursor = db.execute("""INSERT OR IGNORE INTO alertas(reclamo_id, limite_en, detectada_en)
                    VALUES (?, ?, ?)""", (row["id"], row["limite_en"], at.isoformat()))
                created += cursor.rowcount
        return {"vencidos": overdue, "nuevas": created, "finalizadas": closed}

    return _run_task(db_path, "Revisión de vencimientos", source, at, operation, owner)


def _report_snapshot(db, day, at):
    """Agrupa por recepción en Lima; estados y vencimientos corresponden a la captura."""
    start = datetime.combine(day, time.min, tzinfo=LIMA)
    end = start + timedelta(days=1)
    all_cases = [dict(row) for row in db.execute("SELECT * FROM reclamos ORDER BY id")]
    cases = [row for row in all_cases if start <= datetime.fromisoformat(row["recibido_en"]) < end]
    states = {state: sum(c["estado"] == state for c in cases)
              for state in ("Pendiente", "En atención", "Resuelto")}
    overdue = [f"REC-{c['id']:04d}" for c in cases
               if c["estado"] != "Resuelto" and datetime.fromisoformat(c["limite_en"]) <= at]
    overdue_all = [f"REC-{c['id']:04d}" for c in all_cases
                   if c["estado"] != "Resuelto" and datetime.fromisoformat(c["limite_en"]) <= at]
    return start, end, {"total": len(cases), "estados": states, "vencidos": len(overdue),
                        "codigos": [f"REC-{c['id']:04d}" for c in cases], "codigos_vencidos": overdue,
                        "vencidos_globales": len(overdue_all), "codigos_vencidos_globales": overdue_all}


def generate_daily_report(db_path, *, now=None, source="Manual", owner=None):
    """Guarda una captura única de los reclamos recibidos ayer, incluso sin registros."""
    at = utc_now(now)
    day = at.astimezone(LIMA).date() - timedelta(days=1)

    def operation(db):
        existing = db.execute("SELECT id FROM reportes WHERE dia = ?", (day.isoformat(),)).fetchone()
        if existing:
            return {"creados": 0, "reporte_id": existing["id"]}
        start, end, data = _report_snapshot(db, day, at)
        cursor = db.execute("""INSERT INTO reportes(dia, periodo_desde, periodo_hasta, generado_en,
            origen, resultado_json) VALUES (?, ?, ?, ?, ?, ?)""",
            (day.isoformat(), utc_now(start).isoformat(), utc_now(end).isoformat(), at.isoformat(),
             source, json.dumps(data, ensure_ascii=False)))
        return {"creados": 1, "reporte_id": cursor.lastrowid, "reclamos": data["total"]}

    return _run_task(db_path, "Reporte diario", source, at, operation, owner)


def _schedule(db, at, config):
    local = at.astimezone(LIMA)
    today = datetime.combine(local.date(), time.fromisoformat(config["hora_reporte"]), tzinfo=LIMA)
    yesterday = (local.date() - timedelta(days=1)).isoformat()
    exists = db.execute("SELECT 1 FROM reportes WHERE dia = ?", (yesterday,)).fetchone()
    next_report = today + timedelta(days=1) if exists else today
    return utc_now(next_report), local >= today and not exists


def worker_tick(db_path, owner, *, now=None):
    """Renueva una concesión breve y ejecuta solo tareas vencidas del proceso líder."""
    at = utc_now(now)
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        service = dict(db.execute("SELECT * FROM servicio_automatico WHERE id = 1").fetchone())
        if (service["propietario"] not in (None, owner) and service["concesion_hasta"]
                and datetime.fromisoformat(service["concesion_hasta"]) > at):
            return False
        config = read_config(db)
        changed_owner = service["propietario"] != owner
        if changed_owner:
            db.execute("""UPDATE ejecuciones SET resultado = 'Interrumpido', fin = ?,
                detalle = 'El proceso anterior se detuvo antes de terminar.'
                WHERE origen = 'Automático' AND resultado = 'En curso'""", (at.isoformat(),))
        next_scan = at if changed_owner or not service["proxima_revision"] else datetime.fromisoformat(service["proxima_revision"])
        next_scan = min(next_scan, at + timedelta(seconds=config["intervalo_segundos"]))
        next_report, report_due = _schedule(db, at, config)
        db.execute("""UPDATE servicio_automatico SET propietario = ?, concesion_hasta = ?,
            estado = 'En ejecución', iniciado_en = ?, ultima_senal = ?, proxima_revision = ?,
            proximo_reporte = ? WHERE id = 1""",
            (owner, (at + timedelta(seconds=LEASE_SECONDS)).isoformat(),
             at.isoformat() if changed_owner else service["iniciado_en"], at.isoformat(),
             next_scan.isoformat(), next_report.isoformat()))
    if at >= next_scan:
        try:
            scan_deadlines(db_path, now=at, source="Automático", owner=owner)
        finally:
            with connect(db_path) as db:
                db.execute("UPDATE servicio_automatico SET proxima_revision = ? WHERE id = 1 AND propietario = ?",
                           ((at + timedelta(seconds=config["intervalo_segundos"])).isoformat(), owner))
    if report_due:
        generate_daily_report(db_path, now=at, source="Automático", owner=owner)
        with connect(db_path) as db:
            next_report, _ = _schedule(db, at, config)
            db.execute("UPDATE servicio_automatico SET proximo_reporte = ? WHERE id = 1 AND propietario = ?",
                       (next_report.isoformat(), owner))
    return True


def stop_worker(db_path, owner):
    """Solo el propietario puede marcar su salida; un cierre abrupto se detecta por tiempo."""
    with connect(db_path) as db:
        db.execute("""UPDATE servicio_automatico SET propietario = NULL, concesion_hasta = NULL,
            estado = 'Detenido' WHERE id = 1 AND propietario = ?""", (owner,))


def service_status(db_path, *, now=None):
    at = utc_now(now)
    with connect(db_path) as db:
        result = dict(db.execute("SELECT * FROM servicio_automatico WHERE id = 1").fetchone())
    if result["estado"] == "En ejecución" and (
            not result["ultima_senal"] or at - datetime.fromisoformat(result["ultima_senal"]) > timedelta(seconds=LEASE_SECONDS)):
        result["estado"] = "Sin señal reciente"
    return result


def list_alerts(db_path, *, active_only=True):
    with connect(db_path) as db:
        return [dict(row) for row in db.execute("""SELECT a.*, r.estado, r.producto FROM alertas a
            JOIN reclamos r ON r.id = a.reclamo_id WHERE (? = 0 OR a.activa = 1) ORDER BY a.id DESC""",
            (int(active_only),))]


def list_executions(db_path):
    with connect(db_path) as db:
        return [dict(row) for row in db.execute("SELECT * FROM ejecuciones ORDER BY id DESC LIMIT 100")]


def list_reports(db_path):
    with connect(db_path) as db:
        return [dict(row) for row in db.execute("SELECT * FROM reportes ORDER BY dia DESC")]
