from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

from app.dominio.modelos_documento import ErrorProveedorLLM, ErrorRespaldoLLM, ErrorSalidaLLM
from app.infraestructura.llm.cliente_llm import ClienteLLM

LOGGER = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass
class ResultadoOrquestacionLLM(Generic[T]):
    resultado: T
    proveedor: str
    modelo: str
    intentos: int


class OrquestadorLLM:
    def __init__(
        self,
        proveedores: list[ClienteLLM],
        intentos_por_proveedor: int = 3,
        backoff_inicial_segundos: float = 1.0,
        timeout_segundos: int = 45,
        funcion_dormir: Callable[[float], None] | None = None,
    ) -> None:
        self._proveedores = proveedores
        self._intentos_por_proveedor = max(1, intentos_por_proveedor)
        self._backoff_inicial_segundos = max(0.1, backoff_inicial_segundos)
        self._timeout_segundos = max(1, timeout_segundos)
        self._funcion_dormir = funcion_dormir or time.sleep

    def generar(
        self,
        instruccion: str,
        procesador_salida: Callable[[str], T],
    ) -> ResultadoOrquestacionLLM[T]:
        errores: list[str] = []

        for proveedor in self._proveedores:
            for intento in range(1, self._intentos_por_proveedor + 1):
                try:
                    texto = proveedor.generar_texto(
                        instruccion=instruccion,
                        timeout_segundos=self._timeout_segundos,
                    )
                    resultado = procesador_salida(texto)

                    LOGGER.info(
                        "Respuesta LLM exitosa proveedor=%s modelo=%s intento=%s",
                        proveedor.proveedor,
                        proveedor.modelo,
                        intento,
                    )
                    return ResultadoOrquestacionLLM(
                        resultado=resultado,
                        proveedor=proveedor.proveedor,
                        modelo=proveedor.modelo,
                        intentos=intento,
                    )
                except (ErrorProveedorLLM, ErrorSalidaLLM) as exc:
                    detalle = (
                        f"proveedor={proveedor.proveedor} modelo={proveedor.modelo} "
                        f"intento={intento}/{self._intentos_por_proveedor} error={exc}"
                    )
                    errores.append(detalle)
                    LOGGER.warning("Fallo en llamada LLM: %s", detalle)

                    if intento < self._intentos_por_proveedor:
                        espera = self._backoff_inicial_segundos * (2 ** (intento - 1))
                        self._funcion_dormir(espera)
                        continue
                    break

        detalle_final = " | ".join(errores)
        raise ErrorRespaldoLLM(f"Fallaron todos los proveedores LLM. Detalles: {detalle_final}")
