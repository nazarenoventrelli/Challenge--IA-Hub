from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

from app.aplicacion.extractor_documento import ExtractorDocumento
from app.dominio.modelos_documento import ErrorConfiguracionInfraestructura
from app.infraestructura.llm.cliente_llm import ClienteGeminiLLM
from app.infraestructura.llm.cliente_openrouter_llm import ClienteOpenRouterLLM
from app.infraestructura.llm.orquestador_llm import OrquestadorLLM


@dataclass(frozen=True)
class ConfiguracionLLM:
    google_cloud_key: str | None
    open_router_key: str | None
    modelo_gemini: str
    modelo_openrouter: str
    timeout_segundos: int
    intentos_por_proveedor: int
    backoff_inicial_segundos: float
    nivel_log: str

    @classmethod
    def desde_entorno(cls) -> "ConfiguracionLLM":
        load_dotenv()

        return cls(
            google_cloud_key=os.getenv("GOOGLE_CLOUD_KEY") or os.getenv("GOOGLE_API_KEY"),
            open_router_key=os.getenv("OPEN_ROUTER_KEY") or os.getenv("OPENROUTER_API_KEY"),
            modelo_gemini=os.getenv("MODELO_GEMINI", "gemini-3-flash-preview"),
            modelo_openrouter=os.getenv("MODELO_OPENROUTER", "qwen/qwen3.5-plus-02-15"),
            timeout_segundos=_entero_env("TIMEOUT_SEGUNDOS", 45),
            intentos_por_proveedor=_entero_env("INTENTOS_POR_PROVEEDOR", 3),
            backoff_inicial_segundos=_float_env("BACKOFF_INICIAL_SEGUNDOS", 1.0),
            nivel_log=os.getenv("LOG_LEVEL", "INFO"),
        )


def _entero_env(nombre: str, valor_por_defecto: int) -> int:
    valor = os.getenv(nombre)
    if valor is None:
        return valor_por_defecto
    try:
        return int(valor)
    except ValueError:
        return valor_por_defecto


def _float_env(nombre: str, valor_por_defecto: float) -> float:
    valor = os.getenv(nombre)
    if valor is None:
        return valor_por_defecto
    try:
        return float(valor)
    except ValueError:
        return valor_por_defecto


def configurar_logging_global(nivel: str = "INFO") -> None:
    logger_raiz = logging.getLogger()
    if logger_raiz.handlers:
        return

    nivel_resuelto = getattr(logging, nivel.upper(), logging.INFO)
    logging.basicConfig(
        level=nivel_resuelto,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


@lru_cache(maxsize=1)
def obtener_extractor_documento() -> ExtractorDocumento:
    configuracion = ConfiguracionLLM.desde_entorno()
    configurar_logging_global(configuracion.nivel_log)

    proveedores = []
    if configuracion.google_cloud_key:
        proveedores.append(
            ClienteGeminiLLM(
                api_key=configuracion.google_cloud_key,
                modelo=configuracion.modelo_gemini,
            )
        )
    if configuracion.open_router_key:
        proveedores.append(
            ClienteOpenRouterLLM(
                api_key=configuracion.open_router_key,
                modelo=configuracion.modelo_openrouter,
            )
        )

    if not proveedores:
        raise ErrorConfiguracionInfraestructura(
            "No hay proveedores configurados. Defini GOOGLE_CLOUD_KEY y/o OPEN_ROUTER_KEY."
        )

    orquestador_llm = OrquestadorLLM(
        proveedores=proveedores,
        intentos_por_proveedor=configuracion.intentos_por_proveedor,
        backoff_inicial_segundos=configuracion.backoff_inicial_segundos,
        timeout_segundos=configuracion.timeout_segundos,
    )
    return ExtractorDocumento(orquestador_llm=orquestador_llm)
