from __future__ import annotations

import logging
from time import perf_counter
from typing import Any

from app.cliente_llm import ClienteLLMConFallback
from pydantic import ValidationError

from app.excepciones import ErrorSalidaLLM
from app.modelos import RespuestaLLMEsperada, ResultadoProceso
from app.normalizacion import generar_warnings_calidad
from app.prompt import construir_prompt_documento

LOGGER = logging.getLogger(__name__)


class ServicioProcesamiento:
    def __init__(self, cliente_llm: ClienteLLMConFallback) -> None:
        self._cliente_llm = cliente_llm

    def procesar(self, texto: str) -> ResultadoProceso:
        inicio = perf_counter()
        prompt = construir_prompt_documento(texto)
        resultado_llm = self._cliente_llm.generar_json(
            prompt,
            validador_respuesta=self._validar_esquema_respuesta_llm,
        )

        respuesta_llm = RespuestaLLMEsperada.model_validate(resultado_llm.contenido)
        warnings_automaticos = generar_warnings_calidad(respuesta_llm.output_estructurado)
        warnings_modelo = self._extraer_warnings_modelo(resultado_llm.contenido)
        warnings = list(dict.fromkeys(warnings_modelo + warnings_automaticos))

        duracion_ms = int((perf_counter() - inicio) * 1000)

        LOGGER.info(
            "Proceso finalizado proveedor=%s modelo=%s intentos=%s duracion_ms=%s warnings=%s",
            resultado_llm.proveedor,
            resultado_llm.modelo,
            resultado_llm.intentos,
            duracion_ms,
            len(warnings),
        )

        return ResultadoProceso(
            input_original=texto,
            output_estructurado=respuesta_llm.output_estructurado,
            warnings=warnings,
        )

    @staticmethod
    def _validar_esquema_respuesta_llm(respuesta: dict[str, Any]) -> None:
        try:
            RespuestaLLMEsperada.model_validate(respuesta)
        except ValidationError as exc:
            raise ErrorSalidaLLM(f"El JSON no cumple el esquema esperado: {exc}") from exc

    @staticmethod
    def _extraer_warnings_modelo(respuesta: dict[str, Any]) -> list[str]:
        warnings = respuesta.get("warnings", [])
        if isinstance(warnings, str):
            warnings = [warnings]
        if not isinstance(warnings, list):
            return ["El modelo devolvio warnings en formato invalido."]

        salida: list[str] = []
        for warning in warnings:
            texto = str(warning).strip()
            if texto:
                salida.append(texto)
        return list(dict.fromkeys(salida))
