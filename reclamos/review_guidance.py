"""Ayudas de revisión por motivos confirmados; no evalúan ni corrigen la salida de IA."""

GUIDANCE = {
    "Entrega y retrasos": "Distingue un pedido aún no recibido de una entrega tardía. Aprovecha las fechas conocidas y no anuncies entregas ni culpes al transportista sin respaldo.",
    "Funcionamiento del producto": "Comprueba el síntoma y las pruebas ya descritas. No atribuyas una causa técnica ni pidas repetir pruebas innecesarias o peligrosas.",
    "Daño físico": "Distingue el daño visible de una falla de funcionamiento. Solicita una foto solo si aporta información y no afirmes una causa no comprobada.",
    "Producto incorrecto": "Contrasta lo solicitado con lo recibido. No vuelvas a pedir una variante ya indicada ni anuncies un cambio o envío sin autorización.",
    "Pedido incompleto": "Identifica la unidad o el accesorio faltante. No repitas esa pregunta si ya está descrito ni prometas un envío sin autorización.",
    "Cobros y reembolsos": "Revisa importes, fechas y cargos reportados. No pidas datos completos de tarjeta ni anuncies correcciones o reembolsos sin autorización.",
    "Atención y seguimiento": "Reconoce la gestión pendiente y los contactos previos descritos. No inventes el canal de contacto, una respuesta enviada ni un plazo de atención.",
    "Otro o información insuficiente": "Pide una descripción concreta de lo ocurrido. No inventes una falla, un daño o una lista de documentos para completar la respuesta.",
}


def reply_review_tips(snapshot):
    """Usa los motivos del contexto original del borrador, no una clasificación posterior."""
    categories = snapshot.get("clasificacion_revisada_por_el_encargado", [])
    if not isinstance(categories, list):
        return []
    return [(category, text) for category, text in GUIDANCE.items() if category in categories]
