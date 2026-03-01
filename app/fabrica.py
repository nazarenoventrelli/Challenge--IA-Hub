from __future__ import annotations

from functools import lru_cache

from app.cliente_llm import ClienteGemini, ClienteLLMConFallback, ClienteOpenRouter
from app.configuracion import Configuracion
from app.excepciones import ErrorConfiguracion
from app.logging_config import configurar_logging
from app.servicio import ServicioProcesamiento


@lru_cache(maxsize=1)
def obtener_servicio() -> ServicioProcesamiento:
    configuracion = Configuracion.desde_entorno()
    configurar_logging(configuracion.nivel_log)

    proveedores = []
    if configuracion.google_cloud_key:
        proveedores.append(
            ClienteGemini(
                api_key=configuracion.google_cloud_key,
                modelo=configuracion.modelo_gemini,
            )
        )
    if configuracion.open_router_key:
        proveedores.append(
            ClienteOpenRouter(
                api_key=configuracion.open_router_key,
                modelo=configuracion.modelo_openrouter,
            )
        )

    if not proveedores:
        raise ErrorConfiguracion(
            "No hay proveedores configurados. Defini GOOGLE_CLOUD_KEY y/o OPEN_ROUTER_KEY."
        )

    cliente_respaldo = ClienteLLMConFallback(
        proveedores=proveedores,
        intentos_por_proveedor=configuracion.intentos_por_proveedor,
        backoff_inicial_segundos=configuracion.backoff_inicial_segundos,
        timeout_segundos=configuracion.timeout_segundos,
    )
    return ServicioProcesamiento(cliente_llm=cliente_respaldo)
