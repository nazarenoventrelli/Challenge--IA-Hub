from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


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


@dataclass(frozen=True)
class Configuracion:
    google_cloud_key: str | None
    open_router_key: str | None
    modelo_gemini: str
    modelo_openrouter: str
    timeout_segundos: int
    intentos_por_proveedor: int
    backoff_inicial_segundos: float
    nivel_log: str

    @classmethod
    def desde_entorno(cls) -> "Configuracion":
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

