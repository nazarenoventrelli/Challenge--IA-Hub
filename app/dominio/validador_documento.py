from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.dominio.esquema_documento import RespuestaDocumentoLLMEsquema
from app.dominio.modelos_documento import ErrorSalidaLLM


def validar_respuesta_documento_llm(
    contenido: dict[str, Any],
) -> RespuestaDocumentoLLMEsquema:
    try:
        return RespuestaDocumentoLLMEsquema.model_validate(contenido)
    except ValidationError as exc:
        raise ErrorSalidaLLM(f"El JSON no cumple el esquema esperado: {exc}") from exc
