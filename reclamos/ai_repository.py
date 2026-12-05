"""Conserva resultados originales, clasificaciones humanas y respuestas revisadas."""
import json

from reclamos.store import append_event, connect, text_field, utc_now


def initialize_ai_tables(db):
    """Agrega tablas independientes para no sobrescribir el contenido original de la IA."""
    statements = (
        """CREATE TABLE IF NOT EXISTS analisis_ia (
            id INTEGER PRIMARY KEY AUTOINCREMENT, reclamo_id INTEGER NOT NULL REFERENCES reclamos(id),
            fecha TEXT NOT NULL, modelo TEXT NOT NULL, prompt_version TEXT NOT NULL,
            entrada_json TEXT NOT NULL, resultado_json TEXT NOT NULL,
            elapsed_ms INTEGER NOT NULL, total_tokens INTEGER NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS revisiones_motivos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, reclamo_id INTEGER NOT NULL REFERENCES reclamos(id),
            analisis_id INTEGER NOT NULL REFERENCES analisis_ia(id), fecha TEXT NOT NULL,
            motivos_json TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS respuestas_ia (
            id INTEGER PRIMARY KEY AUTOINCREMENT, reclamo_id INTEGER NOT NULL REFERENCES reclamos(id),
            analisis_id INTEGER NOT NULL REFERENCES analisis_ia(id),
            revision_motivos_id INTEGER NOT NULL REFERENCES revisiones_motivos(id),
            fecha TEXT NOT NULL, modelo TEXT NOT NULL, prompt_version TEXT NOT NULL,
            policy_version TEXT NOT NULL, entrada_json TEXT NOT NULL,
            original_json TEXT NOT NULL, borrador_original TEXT NOT NULL,
            texto_revisado TEXT, revisado_en TEXT, revision INTEGER NOT NULL DEFAULT 0,
            elapsed_ms INTEGER NOT NULL, total_tokens INTEGER NOT NULL)""",
    )
    for statement in statements:
        db.execute(statement)


def latest(db, table, claim_id):
    """Busca la última versión en una de las tablas internas permitidas."""
    if table not in ("analisis_ia", "revisiones_motivos", "respuestas_ia"):
        raise ValueError("Tabla de IA inválida.")
    row = db.execute(f"SELECT * FROM {table} WHERE reclamo_id = ? ORDER BY id DESC LIMIT 1",
                     (claim_id,)).fetchone()
    return dict(row) if row else None


def require_case(db, claim_id, expected_version=None):
    """Evita guardar una generación si el caso cambió mientras respondía Groq."""
    row = db.execute("SELECT * FROM reclamos WHERE id = ?", (claim_id,)).fetchone()
    if row is None:
        raise ValueError("No se encontró el reclamo.")
    case = dict(row)
    if expected_version is not None and case["version"] != expected_version:
        raise ValueError("El reclamo cambió durante la operación. Actualiza la página y revisa el caso.")
    return case


def get_bundle(db_path, claim_id):
    """Recupera el caso y sus últimas versiones; las anteriores se conservan en SQLite."""
    with connect(db_path) as db:
        case = require_case(db, claim_id)
        return {"case": case, "analysis": latest(db, "analisis_ia", claim_id),
                "review": latest(db, "revisiones_motivos", claim_id),
                "reply": latest(db, "respuestas_ia", claim_id)}


def save_analysis(db_path, claim_id, snapshot, generated, *, expected_version):
    """Añade un análisis válido con su entrada, modelo, versión, duración y consumo."""
    at = utc_now()
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        case = require_case(db, claim_id, expected_version)
        cursor = db.execute("""INSERT INTO analisis_ia
            (reclamo_id, fecha, modelo, prompt_version, entrada_json, resultado_json, elapsed_ms, total_tokens)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (claim_id, at.isoformat(), generated["model"], generated["prompt_version"],
             json.dumps(snapshot, ensure_ascii=False), generated["original"],
             generated["elapsed_ms"], generated["total_tokens"]))
        append_event(db, claim_id, at, "Análisis IA", case["estado"], case["estado"],
                     "Análisis generado; pendiente de revisión del encargado.")
        return cursor.lastrowid


def confirm_categories(db_path, claim_id, analysis_id, categories, *, expected_review_id):
    """Guarda una revisión humana nueva y mantiene intactos los motivos sugeridos."""
    from reclamos.ai_client import validate_categories
    validate_categories(categories)
    at = utc_now()
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        case = require_case(db, claim_id)
        analysis = latest(db, "analisis_ia", claim_id)
        review = latest(db, "revisiones_motivos", claim_id)
        if not analysis or analysis["id"] != analysis_id or (review["id"] if review else None) != expected_review_id:
            raise ValueError("El análisis o su revisión cambió. Actualiza la página antes de guardar.")
        cursor = db.execute("""INSERT INTO revisiones_motivos (reclamo_id, analisis_id, fecha, motivos_json)
            VALUES (?, ?, ?, ?)""", (claim_id, analysis_id, at.isoformat(), json.dumps(categories, ensure_ascii=False)))
        append_event(db, claim_id, at, "Revisión de motivos", case["estado"], case["estado"],
                     "Motivos confirmados por el encargado: " + ", ".join(categories))
        return cursor.lastrowid


def save_reply(db_path, claim_id, snapshot, generated, *, expected_version, analysis_id, review_id, policy_version):
    """Guarda un borrador solo si la clasificación revisada sigue siendo la vigente."""
    at = utc_now()
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        case = require_case(db, claim_id, expected_version)
        analysis = latest(db, "analisis_ia", claim_id)
        review = latest(db, "revisiones_motivos", claim_id)
        if (not analysis or not review or analysis["id"] != analysis_id or review["id"] != review_id
                or review["analisis_id"] != analysis_id):
            raise ValueError("Los motivos o el análisis cambiaron. Revísalos antes de generar otra respuesta.")
        cursor = db.execute("""INSERT INTO respuestas_ia
            (reclamo_id, analisis_id, revision_motivos_id, fecha, modelo, prompt_version,
             policy_version, entrada_json, original_json, borrador_original, elapsed_ms, total_tokens)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (claim_id, analysis_id, review_id, at.isoformat(), generated["model"],
             generated["prompt_version"], policy_version, json.dumps(snapshot, ensure_ascii=False),
             generated["original"], generated["result"]["borrador"], generated["elapsed_ms"], generated["total_tokens"]))
        append_event(db, claim_id, at, "Borrador IA", case["estado"], case["estado"],
                     "Borrador generado; no se ha enviado al cliente.")
        return cursor.lastrowid


def review_reply(db_path, claim_id, reply_id, text, *, expected_revision, expected_case_version):
    """Conserva el borrador original y guarda por separado la edición revisada."""
    edited = text_field(text, "Respuesta revisada", 20, 5000)
    at = utc_now()
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        case = require_case(db, claim_id, expected_case_version)
        reply = latest(db, "respuestas_ia", claim_id)
        if not reply or reply["id"] != reply_id or reply["revision"] != expected_revision:
            raise ValueError("La respuesta cambió en otra sesión. Actualiza la página antes de guardar.")
        db.execute("UPDATE respuestas_ia SET texto_revisado = ?, revisado_en = ?, revision = revision + 1 WHERE id = ?",
                   (edited, at.isoformat(), reply_id))
        append_event(db, claim_id, at, "Respuesta revisada", case["estado"], case["estado"],
                     "Respuesta revisada por el encargado; no se ha enviado al cliente.")
