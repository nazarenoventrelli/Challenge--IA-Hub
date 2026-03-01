from __future__ import annotations

from typing import Any

from app.dominio.modelos_documento import ErrorSalidaLLM
from app.validacion.validacion_json import extraer_primer_json


def procesar_texto_a_json_objeto(texto: str) -> dict[str, Any]:
    contenido = extraer_primer_json(texto)
    if not isinstance(contenido, dict):
        raise ErrorSalidaLLM("El contenido generado no es un objeto JSON.")
    return contenido
