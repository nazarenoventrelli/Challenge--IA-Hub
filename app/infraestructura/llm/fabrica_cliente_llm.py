from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from app.aplicacion.extractor_documento import ExtractorDocumento
from app.dominio.modelos_documento import ErrorConfiguracionInfraestructura
from app.infraestructura.llm.cliente_groq_llm import ClienteGroqLLM
from app.infraestructura.llm.cliente_llm import ClienteGeminiLLM, ClienteLLM
from app.infraestructura.llm.cliente_openrouter_llm import ClienteOpenRouterLLM
from app.infraestructura.llm.orquestador_llm import OrquestadorLLM

RUTA_CONFIGURACION_LLM = Path("config.json")


@dataclass(frozen=True)
class ProveedorConfigurado:
    proveedor: str
    modelo: str


@dataclass(frozen=True)
class ConfiguracionOrquestadorLLM:
    principal: ProveedorConfigurado
    fallback: ProveedorConfigurado
    timeout_segundos: int
    intentos_por_proveedor: int
    backoff_inicial_segundos: float
    tiempo_maximo_total_segundos: float
    nivel_log: str


@dataclass(frozen=True)
class ConfiguracionLLM:
    google_cloud_key: str | None
    open_router_key: str | None
    groq_key: str | None

    @classmethod
    def desde_entorno(cls) -> "ConfiguracionLLM":
        load_dotenv()

        # .env solo se usa para credenciales.
        return cls(
            google_cloud_key=os.getenv("GOOGLE_CLOUD_KEY") or os.getenv("GOOGLE_API_KEY"),
            open_router_key=os.getenv("OPEN_ROUTER_KEY") or os.getenv("OPENROUTER_API_KEY"),
            groq_key=os.getenv("GROQ_KEY") or os.getenv("GROQ_API_KEY"),
        )


def _entero_config(datos: dict[str, Any], nombre: str, valor_por_defecto: int) -> int:
    valor = datos.get(nombre)
    if valor is None:
        return valor_por_defecto
    try:
        return int(valor)
    except (TypeError, ValueError):
        return valor_por_defecto


def _float_config(datos: dict[str, Any], nombre: str, valor_por_defecto: float) -> float:
    valor = datos.get(nombre)
    if valor is None:
        return valor_por_defecto
    try:
        return float(valor)
    except (TypeError, ValueError):
        return valor_por_defecto


def _texto_config(datos: dict[str, Any], nombre: str, valor_por_defecto: str) -> str:
    valor = datos.get(nombre)
    if valor is None:
        return valor_por_defecto
    texto = str(valor).strip()
    return texto or valor_por_defecto


def configurar_logging_global(nivel: str = "INFO") -> None:
    logger_raiz = logging.getLogger()
    if logger_raiz.handlers:
        return

    nivel_resuelto = getattr(logging, nivel.upper(), logging.INFO)
    logging.basicConfig(
        level=nivel_resuelto,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def _leer_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise ErrorConfiguracionInfraestructura(
            f"No se encontro archivo de configuracion LLM: {path}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise ErrorConfiguracionInfraestructura(
            f"El archivo de configuracion LLM no es JSON valido: {path}"
        ) from exc


def _parsear_proveedor(valor: Any, campo: str) -> ProveedorConfigurado:
    if not isinstance(valor, dict):
        raise ErrorConfiguracionInfraestructura(
            f"El campo '{campo}' debe ser un objeto con proveedor y modelo."
        )

    proveedor = str(valor.get("proveedor", "")).strip().lower()
    modelo = str(valor.get("modelo", "")).strip()
    if not proveedor or not modelo:
        raise ErrorConfiguracionInfraestructura(
            f"El campo '{campo}' requiere 'proveedor' y 'modelo' no vacios."
        )
    return ProveedorConfigurado(proveedor=proveedor, modelo=modelo)


def _cargar_configuracion_orquestador(path: Path) -> ConfiguracionOrquestadorLLM:
    datos = _leer_json(path)
    principal = _parsear_proveedor(datos.get("principal"), "principal")
    fallback = _parsear_proveedor(datos.get("fallback"), "fallback")
    return ConfiguracionOrquestadorLLM(
        principal=principal,
        fallback=fallback,
        timeout_segundos=_entero_config(datos, "timeout_segundos", 45),
        intentos_por_proveedor=_entero_config(datos, "intentos_por_proveedor", 3),
        backoff_inicial_segundos=_float_config(datos, "backoff_inicial_segundos", 1.0),
        tiempo_maximo_total_segundos=_float_config(
            datos, "tiempo_maximo_total_segundos", 90.0
        ),
        nivel_log=_texto_config(datos, "log_level", "INFO"),
    )


def _construir_cliente(
    proveedor_configurado: ProveedorConfigurado,
    configuracion: ConfiguracionLLM,
) -> ClienteLLM:
    proveedor = proveedor_configurado.proveedor
    modelo = proveedor_configurado.modelo

    if proveedor == "groq":
        if not configuracion.groq_key:
            raise ErrorConfiguracionInfraestructura(
                "Falta GROQ_KEY para el proveedor groq."
            )
        return ClienteGroqLLM(api_key=configuracion.groq_key, modelo=modelo)

    if proveedor == "google":
        if not configuracion.google_cloud_key:
            raise ErrorConfiguracionInfraestructura(
                "Falta GOOGLE_CLOUD_KEY para el proveedor google."
            )
        return ClienteGeminiLLM(api_key=configuracion.google_cloud_key, modelo=modelo)

    if proveedor == "openrouter":
        if not configuracion.open_router_key:
            raise ErrorConfiguracionInfraestructura(
                "Falta OPEN_ROUTER_KEY para el proveedor openrouter."
            )
        return ClienteOpenRouterLLM(api_key=configuracion.open_router_key, modelo=modelo)

    raise ErrorConfiguracionInfraestructura(
        f"Proveedor no soportado en configuracion: {proveedor}"
    )


@lru_cache(maxsize=1)
def obtener_extractor_documento() -> ExtractorDocumento:
    configuracion_credenciales = ConfiguracionLLM.desde_entorno()
    configuracion_orquestador = _cargar_configuracion_orquestador(RUTA_CONFIGURACION_LLM)
    configurar_logging_global(configuracion_orquestador.nivel_log)

    proveedores = [
        _construir_cliente(configuracion_orquestador.principal, configuracion_credenciales),
        _construir_cliente(configuracion_orquestador.fallback, configuracion_credenciales),
    ]

    orquestador_llm = OrquestadorLLM(
        proveedores=proveedores,
        intentos_por_proveedor=configuracion_orquestador.intentos_por_proveedor,
        backoff_inicial_segundos=configuracion_orquestador.backoff_inicial_segundos,
        timeout_segundos=configuracion_orquestador.timeout_segundos,
        tiempo_maximo_total_segundos=configuracion_orquestador.tiempo_maximo_total_segundos,
    )
    return ExtractorDocumento(orquestador_llm=orquestador_llm)

