from __future__ import annotations

import logging

from fastapi import Depends, FastAPI, HTTPException

from app.excepciones import ErrorConfiguracion, ErrorIAHub, ErrorRespaldoLLM
from app.fabrica import obtener_servicio
from app.modelos import ResultadoProceso, SolicitudProceso
from app.servicio import ServicioProcesamiento

LOGGER = logging.getLogger(__name__)

app_api = FastAPI(title="challenge-iahub", version="1.0.0")


def dependencia_servicio() -> ServicioProcesamiento:
    return obtener_servicio()


@app_api.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app_api.post("/procesar")
def procesar(
    solicitud: SolicitudProceso,
    servicio: ServicioProcesamiento = Depends(dependencia_servicio),
) -> ResultadoProceso:
    try:
        return servicio.procesar(solicitud.texto)
    except ErrorConfiguracion as exc:
        LOGGER.exception("Error de configuracion: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ErrorRespaldoLLM as exc:
        LOGGER.exception("Error de respaldo LLM: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ErrorIAHub as exc:
        LOGGER.exception("Error controlado de negocio: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        LOGGER.exception("Error inesperado en /procesar: %s", exc)
        raise HTTPException(status_code=500, detail="Error interno no controlado.") from exc
