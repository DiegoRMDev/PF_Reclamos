"""Coordina prompts, consultas a Groq y persistencia sin cambiar estados del reclamo."""
import json

from reclamos.ai_client import GroqClient
from reclamos.ai_repository import get_bundle, save_analysis, save_reply
from reclamos.prompts import ANALYSIS_VERSION, POLICY_VERSION
from reclamos.store import get_history


def base_snapshot(case):
    """Envía solo el contexto necesario, sin referencia del cliente ni número de pedido."""
    return {"producto": case["producto"], "descripcion": case["descripcion"],
            "pedido_registrado": bool(case["pedido"]),
            "datos_ya_disponibles": ["Producto", "Descripción del reclamo"] +
                (["Número de pedido: ya registrado; no solicitarlo otra vez"] if case["pedido"] else [])}


def recent_actions(db_path, claim_id):
    """Aporta las mismas gestiones acotadas al análisis y al borrador."""
    history = [e for e in get_history(db_path, claim_id)
               if e["accion"] in ("Inicio de atención", "Observación", "Resolución", "Reapertura")]
    return [{"accion": e["accion"], "nota": e["observacion"][:500]} for e in history[-5:]]


def analyze_claim(db_path, claim_id, *, client=None):
    """Genera y almacena el análisis; un fallo de API deja intactos los datos previos."""
    case = get_bundle(db_path, claim_id)["case"]
    snapshot = base_snapshot(case)
    snapshot["gestiones_registradas"] = recent_actions(db_path, claim_id)
    generated = (client if client is not None else GroqClient()).generate("analysis", snapshot)
    return save_analysis(db_path, claim_id, snapshot, generated, expected_version=case["version"])


def draft_reply(db_path, claim_id, *, client=None):
    """Exige revisar los motivos antes de generar una respuesta según las políticas."""
    bundle = get_bundle(db_path, claim_id)
    case, analysis, review = bundle["case"], bundle["analysis"], bundle["review"]
    if not analysis or not review or review["analisis_id"] != analysis["id"]:
        raise ValueError("Primero analiza el reclamo y confirma sus motivos.")
    if analysis["prompt_version"] != ANALYSIS_VERSION:
        raise ValueError("Vuelve a analizar el reclamo con la mejora del asistente y confirma sus motivos antes de generar la respuesta.")
    snapshot = base_snapshot(case)
    # Un nombre explícito evita confundir el estado del reclamo con el del pedido.
    snapshot.update({"estado_del_reclamo": case["estado"], "analisis": json.loads(analysis["resultado_json"]),
                     "clasificacion_revisada_por_el_encargado": json.loads(review["motivos_json"]),
                     "gestiones_registradas": recent_actions(db_path, claim_id)})
    generated = (client if client is not None else GroqClient()).generate("reply", snapshot)
    return save_reply(db_path, claim_id, snapshot, generated, expected_version=case["version"],
                      analysis_id=analysis["id"], review_id=review["id"], policy_version=POLICY_VERSION)
