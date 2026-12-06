"""Cliente Groq con configuración local y errores que no revelan credenciales."""
from dataclasses import dataclass, field
import json
import os
import re
from pathlib import Path
import time
import unicodedata

from dotenv import dotenv_values
import requests

from reclamos.prompts import (ANALYSIS_SCHEMA, ANALYSIS_VERSION, CATEGORIES,
                              REPLY_SCHEMA, REPLY_VERSION, RECURRENCE_SCHEMA,
                              RECURRENCE_VERSION, build_messages)

ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"


class AIError(Exception):
    """Error apto para mostrarse en la interfaz sin datos del proveedor ni secretos."""

    def __init__(self, message, *, http_status=None, provider_code=None):
        super().__init__(message)
        self.http_status = http_status
        self.provider_code = provider_code


def http_error(response):
    """Clasifica un rechazo sin copiar mensajes, generaciones ni campos libres de la API."""
    status = response.status_code
    descriptions = {
        "json_validate_failed": "La salida generada no pasó la validación del formato JSON solicitado.",
        "invalid_json_schema": "La API rechazó el esquema JSON de la solicitud.",
        "model_not_found": "El modelo solicitado no está disponible para esta cuenta.",
        "model_decommissioned": "El modelo solicitado fue retirado.",
        "model_permission_blocked": "La cuenta no tiene habilitado el modelo solicitado.",
        "context_length_exceeded": "El contenido supera la capacidad de contexto del modelo.",
        "rate_limit_exceeded": "Se alcanzó un límite de uso de la API.",
        "invalid_api_key": "La API rechazó la autenticación de esta solicitud.",
    }
    code, parameter = None, None
    try:
        body = response.json()
        error = body.get("error") if isinstance(body, dict) else None
        if isinstance(error, dict):
            candidate = error.get("code")
            if isinstance(candidate, str) and candidate in descriptions:
                code = candidate
            candidate = error.get("param")
            if isinstance(candidate, str) and candidate in (
                "model", "response_format", "response_format.json_schema",
                "max_completion_tokens", "reasoning_effort", "temperature", "messages",
            ):
                parameter = candidate
    except (ValueError, TypeError):
        pass
    if status == 401:
        message = "Groq no aceptó la autenticación. Revisa la configuración de la cuenta."
    elif status == 403:
        message = "Groq rechazó el acceso a este recurso. Revisa los permisos de la cuenta y del modelo."
    elif status == 429:
        message = "Se alcanzó el límite de uso de Groq. Espera antes de reintentar."
    elif code:
        message = descriptions[code]
    elif status in (400, 422):
        message = "La API rechazó el formato o los parámetros de la solicitud."
    elif status == 404:
        message = "La API no encontró el recurso o modelo solicitado."
    elif status == 413:
        message = "La solicitud supera el tamaño permitido por la API."
    elif status >= 500:
        message = "La API devolvió un error de servidor. Puedes reintentar más tarde."
    else:
        message = "La API rechazó la solicitud."
    details = f"HTTP {status}"
    if code:
        details += f"; código {code}"
    if parameter:
        details += f"; parámetro {parameter}"
    return AIError(f"{message} ({details}).", http_status=status, provider_code=code)


@dataclass(frozen=True)
class Settings:
    # Evita que la representación del objeto muestre la clave al depurar.
    api_key: str = field(repr=False)
    model: str = DEFAULT_MODEL


def read_settings(*, env=None, path=None):
    """Lee .env local o el secreto de Docker; nunca exporta su contenido a la pantalla."""
    environment = os.environ if env is None else env
    file_path = Path(path or environment.get("RECLAMOS_ENV_FILE") or
                     Path(__file__).resolve().parents[1] / ".env")
    try:
        values = dotenv_values(file_path, interpolate=False, encoding="utf-8-sig") if file_path.is_file() else {}
    except (OSError, UnicodeError):
        raise AIError("No se pudo leer la configuración de IA. Revisa el archivo .env.") from None
    key = (environment.get("GROQ_API_KEY") or values.get("GROQ_API_KEY") or "").strip()
    model = (environment.get("GROQ_MODEL") or values.get("GROQ_MODEL") or DEFAULT_MODEL).strip()
    return Settings(key, model)


def validate_categories(values):
    """Acepta únicamente motivos conocidos, únicos y coherentes con la opción Otro."""
    if not isinstance(values, list) or not 1 <= len(values) <= len(CATEGORIES):
        raise ValueError("Selecciona al menos un motivo válido.")
    if any(not isinstance(v, str) or v not in CATEGORIES for v in values) or len(set(values)) != len(values):
        raise ValueError("Los motivos deben ser válidos y no repetirse.")
    if CATEGORIES[-1] in values and len(values) > 1:
        raise ValueError("Otro o información insuficiente debe seleccionarse sin otros motivos.")
    return values


def validate_output(task, content):
    """Comprueba el resultado antes de almacenarlo; JSON válido no garantiza contenido correcto."""
    try:
        result = json.loads(content)
        keys = {"analysis": {"resumen", "motivos", "informacion_faltante"},
                "reply": {"borrador"}, "recurrences": {"hallazgos", "observacion"}}[task]
        if not isinstance(result, dict) or set(result) != keys:
            raise ValueError("Esquema incorrecto")
        if task == "analysis":
            if not isinstance(result["resumen"], str) or not 5 <= len(result["resumen"].strip()) <= 2000:
                raise ValueError("Resumen inválido")
            validate_categories(result["motivos"])
            missing = result["informacion_faltante"]
            if not isinstance(missing, list) or len(missing) > 5:
                raise ValueError("Lista inválida")
            if any(not isinstance(v, str) or not 1 <= len(v.strip()) <= 400 for v in missing):
                raise ValueError("Dato faltante inválido")
        elif task == "reply":
            if not isinstance(result["borrador"], str) or not 20 <= len(result["borrador"].strip()) <= 5000:
                raise ValueError("Borrador inválido")
        else:
            findings = result["hallazgos"]
            if not isinstance(findings, list) or len(findings) > 3:
                raise ValueError("Hallazgos inválidos")
            if not isinstance(result["observacion"], str) or not 5 <= len(result["observacion"].strip()) <= 1200:
                raise ValueError("Observación inválida")
            for finding in findings:
                if not isinstance(finding, dict) or set(finding) != {"problema", "codigos", "recomendacion"}:
                    raise ValueError("Hallazgo incompleto")
                for field in ("problema", "recomendacion"):
                    if not isinstance(finding[field], str) or not 5 <= len(finding[field].strip()) <= 800:
                        raise ValueError("Texto de hallazgo inválido")
                ids = finding["codigos"]
                if not isinstance(ids, list) or not 2 <= len(ids) <= 24:
                    raise ValueError("Respaldo insuficiente")
                if any(not isinstance(code, str) or not re.fullmatch(r"REC-\d{4,}", code) for code in ids) or len(set(ids)) != len(ids):
                    raise ValueError("Códigos inválidos o repetidos")
    except (ValueError, TypeError, KeyError):
        raise AIError("La IA devolvió una respuesta incompleta o con formato incorrecto. Puedes reintentar.") from None
    return result


def validate_context(task, result, snapshot):
    """Impide mostrar como faltante el número de pedido que ya está registrado."""
    if task == "recurrences":
        allowed = {case["codigo"] for case in snapshot["muestra"]}
        if any(not set(finding["codigos"]) <= allowed for finding in result["hallazgos"]):
            raise AIError("La IA citó reclamos fuera de la muestra. No se guardó el resultado; puedes reintentar.")
        return
    if task != "analysis" or not snapshot.get("pedido_registrado"):
        return
    for missing in result["informacion_faltante"]:
        normalized = "".join(c for c in unicodedata.normalize("NFKD", missing.casefold())
                             if not unicodedata.combining(c))
        if re.search(r"\b(numero|codigo|identificador|referencia|id)\s+(?:(de|del)\s+(la\s+)?)?(pedido|orden)\b", normalized):
            raise AIError("El asistente pidió un dato que ya está registrado. No se guardó ese análisis; vuelve a intentarlo.")


class GroqClient:
    def __init__(self, settings=None, *, transport=None):
        """Permite sustituir el transporte en pruebas sin consultar la API real."""
        self.settings = settings if settings is not None else read_settings()
        self.transport = transport if transport is not None else requests.post

    def generate(self, task, snapshot):
        """Hace una solicitud explícita, valida la salida y conserva metadatos de evaluación."""
        if task not in ("analysis", "reply", "recurrences"):
            raise ValueError("Tarea de IA inválida.")
        key = self.settings.api_key
        if not key or any(c.isspace() for c in key):
            raise AIError("Configura tu clave de Groq en el archivo .env para usar la IA.")
        if self.settings.model not in (DEFAULT_MODEL, "openai/gpt-oss-120b"):
            raise AIError("El modelo configurado no está habilitado para este módulo. Usa openai/gpt-oss-20b.")
        schema, version = {"analysis": (ANALYSIS_SCHEMA, ANALYSIS_VERSION),
                           "reply": (REPLY_SCHEMA, REPLY_VERSION),
                           "recurrences": (RECURRENCE_SCHEMA, RECURRENCE_VERSION)}[task]
        payload = {"model": self.settings.model, "messages": build_messages(task, snapshot),
                   "temperature": 0.2, "max_completion_tokens": 2048, "reasoning_effort": "low",
                   "response_format": {"type": "json_schema", "json_schema": {
                       "name": task, "strict": True, "schema": schema}}}
        started = time.perf_counter()
        try:
            response = self.transport(ENDPOINT, headers={"Authorization": f"Bearer {key}"},
                                      json=payload, timeout=(10, 45), allow_redirects=False)
        except requests.exceptions.Timeout:
            raise AIError("El asistente tardó demasiado en responder. Tus datos siguen guardados; puedes reintentar.") from None
        except requests.exceptions.RequestException:
            raise AIError("No se pudo conectar con Groq. Revisa tu conexión e inténtalo de nuevo.") from None
        status = response.status_code
        if not 200 <= status < 300:
            raise http_error(response)
        try:
            body = response.json()
            choice = body["choices"][0]
            if choice.get("finish_reason") != "stop":
                raise ValueError("Respuesta sin terminar")
            content = choice["message"]["content"]
            if not isinstance(content, str) or len(content) > 20000:
                raise ValueError("Respuesta inválida")
            usage = body.get("usage", {})
            tokens = usage.get("total_tokens", 0)
            if type(tokens) is not int or tokens < 0:
                tokens = 0
        except (ValueError, TypeError, KeyError, IndexError, AttributeError):
            raise AIError("No se recibió una respuesta completa de Groq. Puedes reintentar.") from None
        result = validate_output(task, content)
        validate_context(task, result, snapshot)
        return {"result": result, "original": content, "model": self.settings.model,
                "prompt_version": version, "elapsed_ms": round((time.perf_counter() - started) * 1000),
                "total_tokens": tokens}
