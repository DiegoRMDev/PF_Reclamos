"""Registro y consulta inicial. Fechas persistidas en UTC."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3

PRODUCTOS = ("Audífonos", "Teclado", "Mouse", "Cámara web", "Cargador", "Otro accesorio")


@contextmanager
def connect(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize(db_path):
    with connect(db_path) as db:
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


def text_field(value, label, minimum, maximum):
    if not isinstance(value, str):
        raise ValueError(f"{label}: se requiere texto.")
    cleaned = value.strip()
    if not minimum <= len(cleaned) <= maximum:
        raise ValueError(f"{label}: ingresa entre {minimum} y {maximum} caracteres.")
    return cleaned


def register(db_path, referencia_cliente, pedido, producto, descripcion, *, now=None):
    customer = text_field(referencia_cliente, "Referencia del cliente", 1, 60)
    order = text_field(pedido, "Número de pedido", 1, 60)
    description = text_field(descripcion, "Descripción", 10, 5000)
    if producto not in PRODUCTOS:
        raise ValueError("Selecciona un producto válido.")
    received = now if now is not None else datetime.now(timezone.utc)
    if received.tzinfo is None or received.utcoffset() is None:
        raise ValueError("La fecha de recepción debe incluir zona horaria.")
    received = received.astimezone(timezone.utc)
    deadline = received + timedelta(hours=48)
    with connect(db_path) as db:
        cursor = db.execute("""INSERT INTO reclamos
            (referencia_cliente, pedido, producto, descripcion, recibido_en, limite_en)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (customer, order, producto, description, received.isoformat(), deadline.isoformat()))
        number = cursor.lastrowid
    return f"REC-{number:04d}"


def list_claims(db_path, search=""):
    if not isinstance(search, str):
        raise ValueError("La búsqueda debe ser texto.")
    with connect(db_path) as db:
        rows = db.execute("SELECT * FROM reclamos ORDER BY id DESC").fetchall()
    result = []
    query = search.strip().casefold()
    for row in rows:
        item = dict(row)
        item["codigo"] = f"REC-{item['id']:04d}"
        fields = (item["codigo"], item["referencia_cliente"], item["pedido"],
                  item["producto"], item["descripcion"])
        if not query or any(query in field.casefold() for field in fields):
            result.append(item)
    return result
