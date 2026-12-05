"""Lectura e importación validada de reclamos desde CSV."""
import csv
from datetime import datetime
import io

from reclamos.store import connect, insert_claim, text_field, utc_now, validate_claim

COLUMNS = ("origen_id", "referencia_cliente", "pedido", "producto", "descripcion", "recibido_en")
MAX_BYTES = 1024 * 1024
MAX_ROWS = 500


def csv_template():
    """Ofrece un ejemplo UTF-8; la recepción vacía usa la hora de carga."""
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(COLUMNS)
    writer.writerow(("EXT-001", "CLI-002", "PED-002", "Mouse", "Recibí un mouse con cable y pedí uno inalámbrico.", ""))
    writer.writerow(("EXT-002", "CLI-003", "PED-003", "Audífonos", "Uno de los audífonos no emite sonido al conectarlo.", ""))
    return output.getvalue().encode("utf-8-sig")


def parse_csv(payload, *, now=None):
    """Valida todo el archivo antes de escribir; informa la fila del primer error."""
    at = utc_now(now)
    if not isinstance(payload, bytes) or not payload or len(payload) > MAX_BYTES:
        raise ValueError("Selecciona un CSV de hasta 1 MB que contenga datos.")
    try:
        content = payload.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError("Guarda el archivo como CSV UTF-8 antes de importarlo.") from error
    if "\x00" in content:
        raise ValueError("El archivo contiene caracteres inválidos.")
    header = content.splitlines()[0] if content.splitlines() else ""
    # Las hojas de cálculo pueden separar columnas con coma o punto y coma.
    separator = ";" if ";" in header and "," not in header else ","
    reader = csv.DictReader(io.StringIO(content, newline=""), delimiter=separator, strict=True)
    try:
        names = reader.fieldnames
        if not names:
            raise ValueError("El archivo no tiene encabezados.")
        names = [name.strip() for name in names]
        if len(set(names)) != len(names) or set(names) != set(COLUMNS):
            raise ValueError("Usa los seis encabezados de la plantilla, sin columnas repetidas o adicionales.")
        reader.fieldnames = names
        rows = []
        for raw in reader:
            if None in raw or any(value is None for value in raw.values()):
                raise ValueError(f"Fila {reader.line_num}: cantidad de columnas incorrecta.")
            if not any(value.strip() for value in raw.values()):
                continue
            if len(rows) >= MAX_ROWS:
                raise ValueError(f"El archivo admite un máximo de {MAX_ROWS} reclamos.")
            try:
                origin = text_field(raw["origen_id"], "Identificador de origen", 1, 80)
                fields = validate_claim(raw["referencia_cliente"], raw["pedido"],
                                        raw["producto"].strip(), raw["descripcion"])
                timestamp = raw["recibido_en"].strip()
                try:
                    received = utc_now(datetime.fromisoformat(timestamp)) if timestamp else at
                except ValueError as error:
                    raise ValueError("Recepción: usa fecha ISO con zona, por ejemplo 2026-12-01T10:00:00-05:00, o déjala vacía.") from error
                if received > at:
                    raise ValueError("La recepción no puede estar en el futuro.")
            except ValueError as error:
                raise ValueError(f"Fila {reader.line_num}: {error}") from error
            rows.append({"origen_id": origin, "fields": fields, "received": received})
    except csv.Error as error:
        raise ValueError(f"CSV mal formado cerca de la fila {reader.line_num}: {error}") from error
    if not rows:
        raise ValueError("El archivo no contiene reclamos.")
    return rows


def import_csv(db_path, payload, *, now=None):
    """Importa en una transacción y omite IDs existentes sin reemplazar sus datos."""
    at = utc_now(now)
    rows = parse_csv(payload, now=at)
    created, skipped = [], []
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        for row in rows:
            origin = row["origen_id"]
            if db.execute("SELECT 1 FROM reclamos WHERE origen_id = ?", (origin,)).fetchone():
                skipped.append(origin)
                continue
            code = insert_claim(db, row["fields"], row["received"], origin, recorded_at=at)
            created.append({"origen_id": origin, "codigo": code})
    return {"created": created, "skipped": skipped}
