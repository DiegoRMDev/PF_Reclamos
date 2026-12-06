"""Sugerencias de recurrencias con muestra acotada, trazabilidad y revisión humana."""
from datetime import date, datetime
import json

from reclamos.ai_client import GroqClient, validate_context, validate_output
from reclamos.metrics import calculate_snapshot, fingerprint, indicators
from reclamos.store import connect, text_field, utc_now

MAX_SAMPLE = 24
MAX_DESCRIPTION = 700


def initialize_recurrence_tables(db):
    db.execute("""CREATE TABLE IF NOT EXISTS recurrencias_ia (
        id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL,
        periodo_desde TEXT, periodo_hasta TEXT, calculado_en TEXT NOT NULL,
        huella TEXT NOT NULL, entrada_json TEXT NOT NULL, resultado_json TEXT NOT NULL,
        modelo TEXT NOT NULL, prompt_version TEXT NOT NULL,
        elapsed_ms INTEGER NOT NULL, total_tokens INTEGER NOT NULL,
        revision TEXT NOT NULL DEFAULT 'Pendiente', revisado_en TEXT,
        nota_revision TEXT NOT NULL DEFAULT '', version INTEGER NOT NULL DEFAULT 0)""")


def build_recurrence_context(snapshot):
    """No envía referencias de cliente/pedido ni más de 24 descripciones acotadas."""
    sample = snapshot["casos"][:MAX_SAMPLE]
    return {"periodo": {"desde": snapshot["desde"], "hasta": snapshot["hasta"],
                         "calculado_en": snapshot["calculado_en"]},
            "conteos": {key: snapshot[key] for key in ("total", "estados", "motivos", "abiertos_vencidos")},
            "cobertura": {"reclamos_enviados": len(sample), "criterio": "Hasta 24 reclamos más recientes por orden de registro",
                "textos_recortados": sum(len(c["descripcion"]) > MAX_DESCRIPTION for c in sample)},
            "muestra": [{"codigo": c["codigo"], "producto": c["producto"],
                "descripcion": c["descripcion"][:MAX_DESCRIPTION],
                "estado_del_reclamo": c["estado_del_reclamo"],
                "motivos_confirmados": c["motivos_confirmados"]} for c in sample]}


def analyze_recurrences(db_path, date_from=None, date_to=None, *, client=None):
    """Una consulta por pulsación; el fallo conserva los resultados guardados anteriormente."""
    snapshot = indicators(db_path, date_from, date_to)
    context = build_recurrence_context(snapshot)
    if len(context["muestra"]) < 2:
        raise ValueError("Se necesitan al menos dos reclamos en el periodo para buscar recurrencias.")
    generated = (client if client is not None else GroqClient()).generate("recurrences", context)
    # Revalidar también transportes sustituidos antes de escribir, sin corregir la salida.
    result = validate_output("recurrences", generated["original"])
    validate_context("recurrences", result, context)
    at = utc_now()
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        current = calculate_snapshot(db, date_from, date_to, at=datetime.fromisoformat(snapshot["calculado_en"]))
        if fingerprint(current) != fingerprint(snapshot):
            raise ValueError("Los datos del periodo cambiaron durante la consulta. Actualiza y vuelve a analizar.")
        cursor = db.execute("""INSERT INTO recurrencias_ia
            (fecha, periodo_desde, periodo_hasta, calculado_en, huella, entrada_json, resultado_json,
             modelo, prompt_version, elapsed_ms, total_tokens) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (at.isoformat(), snapshot["desde"], snapshot["hasta"], snapshot["calculado_en"], fingerprint(snapshot),
             json.dumps(context, ensure_ascii=False), generated["original"], generated["model"],
             generated["prompt_version"], generated["elapsed_ms"], generated["total_tokens"]))
        return cursor.lastrowid


def latest_recurrence(db_path, date_from=None, date_to=None):
    with connect(db_path) as db:
        row = db.execute("""SELECT * FROM recurrencias_ia WHERE periodo_desde IS ? AND periodo_hasta IS ?
            ORDER BY id DESC LIMIT 1""", (date_from.isoformat() if date_from else None,
                                         date_to.isoformat() if date_to else None)).fetchone()
        return dict(row) if row else None


def source_changed(db_path, analysis):
    start = date.fromisoformat(analysis["periodo_desde"]) if analysis["periodo_desde"] else None
    end = date.fromisoformat(analysis["periodo_hasta"]) if analysis["periodo_hasta"] else None
    snapshot = indicators(db_path, start, end, now=datetime.fromisoformat(analysis["calculado_en"]))
    return fingerprint(snapshot) != analysis["huella"]


def review_recurrence(db_path, analysis_id, decision, note, *, expected_version):
    """La revisión se aplica a la captura original; no sustituye sus hallazgos."""
    if decision not in ("Respaldado", "Requiere corrección"):
        raise ValueError("Selecciona un resultado de revisión válido.")
    cleaned = text_field(note, "Observación de revisión", 5 if decision == "Requiere corrección" else 0, 1000)
    with connect(db_path) as db:
        cursor = db.execute("""UPDATE recurrencias_ia SET revision = ?, revisado_en = ?, nota_revision = ?,
            version = version + 1 WHERE id = ? AND version = ?""",
            (decision, utc_now().isoformat(), cleaned, analysis_id, expected_version))
        if cursor.rowcount != 1:
            raise ValueError("La revisión cambió en otra sesión. Actualiza antes de guardar.")
