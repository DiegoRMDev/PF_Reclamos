"""Almacenamiento, registro e historial. Fechas persistidas en UTC."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
from time import monotonic, sleep

PRODUCTOS = ("Audífonos", "Teclado", "Mouse", "Cámara web", "Cargador", "Otro accesorio")
ESTADOS = ("Pendiente", "En atención", "Resuelto")
LIMA = timezone(timedelta(hours=-5))


@contextmanager
def connect(db_path):
    """Abre SQLite y confirma o revierte juntas las operaciones de cada tarea."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def enable_wal(db):
    """Coordina el primer cambio de journal cuando dos servicios arrancan juntos."""
    until = monotonic() + 10
    while True:
        try:
            db.execute("PRAGMA journal_mode = WAL")
            return
        except sqlite3.OperationalError as error:
            if getattr(error, "sqlite_errorcode", None) not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED) or monotonic() >= until:
                raise
            sleep(0.05)


def initialize(db_path):
    """Amplía la base del módulo 1 sin borrar sus reclamos ni cambiar sus códigos."""
    with connect(db_path) as db:
        enable_wal(db)
        # Interfaz y proceso automático pueden iniciar a la vez: serializar la migración.
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS reclamos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referencia_cliente TEXT NOT NULL,
            pedido TEXT NOT NULL,
            producto TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            recibido_en TEXT NOT NULL,
            limite_en TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Pendiente'
                CHECK (estado IN ('Pendiente', 'En atención', 'Resuelto')),
            resuelto_en TEXT
        )""")
        # La actualización solo agrega las columnas que falten.
        columns = {row["name"] for row in db.execute("PRAGMA table_info(reclamos)")}
        if "origen_id" not in columns:
            db.execute("ALTER TABLE reclamos ADD COLUMN origen_id TEXT")
        if "version" not in columns:
            db.execute("ALTER TABLE reclamos ADD COLUMN version INTEGER NOT NULL DEFAULT 0")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_origen ON reclamos(origen_id)")
        db.execute("""CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reclamo_id INTEGER NOT NULL REFERENCES reclamos(id),
            fecha TEXT NOT NULL,
            accion TEXT NOT NULL,
            estado_anterior TEXT,
            estado_nuevo TEXT NOT NULL,
            observacion TEXT NOT NULL
        )""")
        # Los casos antiguos reciben una marca de migración, no acciones inventadas.
        db.execute("""INSERT INTO historial
            (reclamo_id, fecha, accion, estado_anterior, estado_nuevo, observacion)
            SELECT r.id, ?, 'Migración', NULL, r.estado,
                   'Caso previo al módulo 2. El historial detallado comienza con esta actualización.'
            FROM reclamos r
            WHERE NOT EXISTS (SELECT 1 FROM historial h WHERE h.reclamo_id = r.id)""",
            (utc_now().isoformat(),))
        # Las tablas de IA se agregan sin cambiar los reclamos ni sus estados.
        from reclamos.ai_repository import initialize_ai_tables
        initialize_ai_tables(db)
        from reclamos.automation import initialize_automation_tables
        initialize_automation_tables(db)
        from reclamos.recurrences import initialize_recurrence_tables
        initialize_recurrence_tables(db)


def text_field(value, label, minimum, maximum):
    """Normaliza espacios externos y verifica la longitud de un campo de texto."""
    if not isinstance(value, str):
        raise ValueError(f"{label}: se requiere texto.")
    cleaned = value.strip()
    if not minimum <= len(cleaned) <= maximum:
        raise ValueError(f"{label}: ingresa entre {minimum} y {maximum} caracteres.")
    return cleaned


def utc_now(value=None):
    """Normaliza una fecha con zona horaria; rechaza fechas ambiguas."""
    value = value if value is not None else datetime.now(timezone.utc)
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("La fecha debe incluir zona horaria.")
    return value.astimezone(timezone.utc)


def validate_claim(referencia_cliente, pedido, producto, descripcion):
    """Reutiliza las mismas validaciones para formularios y archivos CSV."""
    customer = text_field(referencia_cliente, "Referencia del cliente", 1, 60)
    order = text_field(pedido, "Número de pedido", 1, 60)
    description = text_field(descripcion, "Descripción", 10, 5000)
    if producto not in PRODUCTOS:
        raise ValueError("Selecciona un producto válido.")
    return customer, order, producto, description


def append_event(db, claim_id, at, action, before, after, note):
    """Guarda una acción dentro de la misma transacción del reclamo."""
    db.execute("""INSERT INTO historial
        (reclamo_id, fecha, accion, estado_anterior, estado_nuevo, observacion)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (claim_id, at.isoformat(), action, before, after, note))


def insert_claim(db, fields, received, origin=None, *, recorded_at=None):
    """Inserta el caso y su historial inicial; el ID externo evita reimportaciones."""
    from reclamos.automation import read_config
    hours = read_config(db)["plazo_horas"]
    cursor = db.execute("""INSERT INTO reclamos
        (referencia_cliente, pedido, producto, descripcion, recibido_en, limite_en, origen_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (*fields, received.isoformat(), (received + timedelta(hours=hours)).isoformat(), origin))
    number = cursor.lastrowid
    append_event(db, number, recorded_at or received, "Importación" if origin else "Registro",
                 None, "Pendiente", f"Importado desde CSV: {origin}." if origin else "Reclamo registrado.")
    return f"REC-{number:04d}"


def register(db_path, referencia_cliente, pedido, producto, descripcion, *, now=None):
    """Valida y guarda el reclamo junto con su primera entrada de historial."""
    fields = validate_claim(referencia_cliente, pedido, producto, descripcion)
    received = utc_now(now)
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        return insert_claim(db, fields, received)


def list_claims(db_path, search="", *, state=None, date_from=None, date_to=None):
    """Busca y filtra la recepción según la fecha de Lima sin alterar el texto original."""
    if not isinstance(search, str):
        raise ValueError("La búsqueda debe ser texto.")
    if state is not None and state not in ESTADOS:
        raise ValueError("Estado de filtro inválido.")
    if date_from and date_to and date_from > date_to:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")
    with connect(db_path) as db:
        rows = db.execute("SELECT * FROM reclamos ORDER BY id DESC").fetchall()
    result = []
    query = search.strip().casefold()
    for row in rows:
        item = dict(row)
        item["codigo"] = f"REC-{item['id']:04d}"
        local_day = datetime.fromisoformat(item["recibido_en"]).astimezone(LIMA).date()
        if state is not None and item["estado"] != state:
            continue
        if (date_from and local_day < date_from) or (date_to and local_day > date_to):
            continue
        fields = (item["codigo"], item["referencia_cliente"], item["pedido"],
                  item["producto"], item["descripcion"])
        if not query or any(query in field.casefold() for field in fields):
            result.append(item)
    return result


def get_history(db_path, claim_id):
    """Devuelve las acciones en su orden de registro, incluyendo cierres anteriores."""
    with connect(db_path) as db:
        return [dict(row) for row in db.execute(
            "SELECT * FROM historial WHERE reclamo_id = ? ORDER BY id", (claim_id,))]


def update_status(db_path, claim_id, new_state, note, *, expected_version, now=None):
    """Documenta atención, cierre o reapertura sin sobrescribir otra sesión."""
    observation = text_field(note, "Observación", 5, 2000)
    at = utc_now(now)
    with connect(db_path) as db:
        # El estado y su historial se actualizan juntos, bajo el mismo bloqueo.
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM reclamos WHERE id = ?", (claim_id,)).fetchone()
        if row is None:
            raise ValueError("El reclamo ya no existe.")
        if row["version"] != expected_version:
            raise ValueError("El caso cambió en otra sesión. Actualiza la página antes de continuar.")
        before = row["estado"]
        allowed = {"Pendiente": ("En atención",), "En atención": ("En atención", "Resuelto"),
                   "Resuelto": ("En atención",)}
        if new_state not in allowed[before]:
            raise ValueError("Cambio no permitido. Inicia la atención antes de resolver el caso.")
        last = db.execute("SELECT fecha FROM historial WHERE reclamo_id = ? ORDER BY id DESC LIMIT 1",
                          (claim_id,)).fetchone()
        if at < datetime.fromisoformat(row["recibido_en"]) or (last and at < datetime.fromisoformat(last["fecha"])):
            raise ValueError("La acción no puede ser anterior a la recepción o a la última acción.")
        reopening = before == "Resuelto"
        from reclamos.automation import close_obsolete_alerts, read_config
        deadline = (at + timedelta(hours=read_config(db)["plazo_horas"])).isoformat() if reopening else row["limite_en"]
        closed = at.isoformat() if new_state == "Resuelto" else None
        action = ("Reapertura" if reopening else "Resolución" if new_state == "Resuelto"
                  else "Observación" if before == new_state else "Inicio de atención")
        db.execute("""UPDATE reclamos SET estado = ?, limite_en = ?, resuelto_en = ?,
                   version = version + 1 WHERE id = ?""", (new_state, deadline, closed, claim_id))
        append_event(db, claim_id, at, action, before, new_state, observation)
        close_obsolete_alerts(db, at, claim_id)
