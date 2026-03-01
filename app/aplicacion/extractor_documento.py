from __future__ import annotations

import logging
from time import perf_counter

from app.aplicacion.normalizador_documento import generar_warnings_calidad_documento
from app.aplicacion.procesador_salida_llm import procesar_texto_a_json_objeto
from app.dominio.modelos_documento import ResultadoDocumento
from app.dominio.validador_documento import validar_respuesta_documento_llm
from app.infraestructura.instrucciones.instruccion_documento import construir_instruccion_documento
from app.infraestructura.llm.orquestador_llm import OrquestadorLLM

LOGGER = logging.getLogger(__name__)


class ExtractorDocumento:
    def __init__(self, orquestador_llm: OrquestadorLLM) -> None:
        self._orquestador_llm = orquestador_llm

    def extraer_documento(self, texto: str) -> ResultadoDocumento:
        inicio = perf_counter()
        instruccion = construir_instruccion_documento(texto)
        resultado_orquestado = self._orquestador_llm.generar(
            instruccion=instruccion,
            procesador_salida=self._procesar_respuesta_textual,
        )

        respuesta_llm = resultado_orquestado.resultado
        warnings_calidad = generar_warnings_calidad_documento(respuesta_llm.output_estructurado)
        warnings = list(dict.fromkeys(respuesta_llm.warnings + warnings_calidad))

        duracion_ms = int((perf_counter() - inicio) * 1000)
        LOGGER.info(
            "Extraccion finalizada proveedor=%s modelo=%s intentos=%s duracion_ms=%s warnings=%s",
            resultado_orquestado.proveedor,
            resultado_orquestado.modelo,
            resultado_orquestado.intentos,
            duracion_ms,
            len(warnings),
        )

        return ResultadoDocumento(
            input_original=texto,
            output_estructurado=respuesta_llm.output_estructurado,
            warnings=warnings,
        )

    @staticmethod
    def _procesar_respuesta_textual(texto: str):
        contenido = procesar_texto_a_json_objeto(texto)
        return validar_respuesta_documento_llm(contenido)
