from __future__ import annotations

import json
import re
from typing import Any

from app.dominio.modelos_documento import ErrorSalidaLLM

PATRON_BLOQUE_JSON = re.compile(r"```(?:json)?\s*(.*?)```", re.IGNORECASE | re.DOTALL)


def _intentar_parsear_json(texto: str) -> Any:
    return json.loads(texto)


def _extraer_objeto_balanceado(texto: str) -> str | None:
    inicio = None
    nivel = 0
    for indice, caracter in enumerate(texto):
        if caracter == "{":
            if inicio is None:
                inicio = indice
            nivel += 1
        elif caracter == "}":
            if inicio is None:
                continue
            nivel -= 1
            if nivel == 0:
                return texto[inicio : indice + 1]
    return None


def extraer_primer_json(texto: str) -> Any:
    contenido = texto.strip()
    if not contenido:
        raise ErrorSalidaLLM("El proveedor devolvio una respuesta vacia.")

    try:
        return _intentar_parsear_json(contenido)
    except json.JSONDecodeError:
        pass

    bloque = PATRON_BLOQUE_JSON.search(contenido)
    if bloque:
        candidato = bloque.group(1).strip()
        try:
            return _intentar_parsear_json(candidato)
        except json.JSONDecodeError:
            pass

    balanceado = _extraer_objeto_balanceado(contenido)
    if balanceado:
        try:
            return _intentar_parsear_json(balanceado)
        except json.JSONDecodeError as exc:
            raise ErrorSalidaLLM("Se detecto JSON pero no pudo parsearse.") from exc

    raise ErrorSalidaLLM("No se encontro JSON util en la respuesta del LLM.")
