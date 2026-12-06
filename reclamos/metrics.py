"""Indicadores calculados sobre una lectura consistente de reclamos y motivos revisados."""
from collections import Counter
from datetime import date, datetime
import hashlib
import json

from reclamos.store import ESTADOS, LIMA, PRODUCTOS, connect, utc_now


def validate_period(date_from, date_to):
    """Acepta fechas de recepción de Lima, inclusivas, sin intervalos invertidos."""
    for value in (date_from, date_to):
        if value is not None and (not isinstance(value, date) or isinstance(value, datetime)):
            raise ValueError("El periodo debe usar fechas válidas.")
    if date_from and date_to and date_from > date_to:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")


def calculate_snapshot(db, date_from=None, date_to=None, *, at):
    """Usa una conexión para que conteos, estados y categorías sean coherentes."""
    validate_period(date_from, date_to)
    reviews = {r["reclamo_id"]: r for r in db.execute("""SELECT v.* FROM revisiones_motivos v
        JOIN (SELECT reclamo_id, MAX(id) AS id FROM revisiones_motivos GROUP BY reclamo_id) x ON v.id=x.id""")}
    cases = []
    states = {state: 0 for state in ESTADOS}
    products = {product: 0 for product in PRODUCTOS}
    reasons, days = Counter(), Counter()
    durations, overdue, classified = [], 0, 0
    for row in db.execute("SELECT * FROM reclamos ORDER BY id DESC"):
        received = datetime.fromisoformat(row["recibido_en"])
        local_day = received.astimezone(LIMA).date()
        if (date_from and local_day < date_from) or (date_to and local_day > date_to):
            continue
        review = reviews.get(row["id"])
        confirmed = json.loads(review["motivos_json"]) if review else []
        states[row["estado"]] += 1
        products[row["producto"]] += 1
        days[local_day.isoformat()] += 1
        reasons.update(confirmed)
        classified += bool(confirmed)
        if row["estado"] == "Resuelto" and row["resuelto_en"]:
            hours = (datetime.fromisoformat(row["resuelto_en"]) - received).total_seconds() / 3600
            if hours < 0:
                raise ValueError("Se encontró un cierre anterior a la recepción. Revisa los datos del caso.")
            durations.append(hours)
        elif row["estado"] != "Resuelto" and datetime.fromisoformat(row["limite_en"]) <= at:
            overdue += 1
        cases.append({"codigo": f"REC-{row['id']:04d}", "producto": row["producto"],
            "descripcion": row["descripcion"], "estado_del_reclamo": row["estado"],
            "recibido_en": row["recibido_en"], "limite_en": row["limite_en"],
            "resuelto_en": row["resuelto_en"], "version": row["version"],
            "revision_motivos_id": review["id"] if review else None,
            "motivos_confirmados": confirmed})
    total = len(cases)
    return {"calculado_en": at.isoformat(), "desde": date_from.isoformat() if date_from else None,
        "hasta": date_to.isoformat() if date_to else None, "total": total, "estados": states,
        "abiertos_vencidos": overdue, "resueltos": states["Resuelto"],
        "porcentaje_resueltos": states["Resuelto"] * 100 / total if total else None,
        "promedio_resolucion_horas": sum(durations) / len(durations) if durations else None,
        "con_motivos_confirmados": classified, "sin_motivos_confirmados": total - classified,
        "motivos": dict(reasons), "por_producto": products, "por_dia": dict(sorted(days.items())),
        "casos": cases}


def indicators(db_path, date_from=None, date_to=None, *, now=None):
    at = utc_now(now)
    with connect(db_path) as db:
        db.execute("BEGIN")
        return calculate_snapshot(db, date_from, date_to, at=at)


def fingerprint(snapshot):
    """Detecta cambios de datos; no varía solo por volver a consultar el reloj."""
    data = {key: value for key, value in snapshot.items() if key != "calculado_en"}
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
