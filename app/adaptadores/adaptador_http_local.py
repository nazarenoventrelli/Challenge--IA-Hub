from __future__ import annotations

import logging

from fastapi import Depends, FastAPI, HTTPException

from app.aplicacion.extractor_documento import ExtractorDocumento
from app.dominio.modelos_documento import (
    ErrorConfiguracionInfraestructura,
    ErrorDocumentoBase,
    ErrorRespaldoLLM,
    ResultadoDocumento,
    SolicitudDocumento,
)
from app.infraestructura.llm.fabrica_cliente_llm import obtener_extractor_documento

LOGGER = logging.getLogger(__name__)

aplicacion_http = FastAPI(title="challenge-iahub", version="1.0.0")


def dependencia_extractor_documento() -> ExtractorDocumento:
    return obtener_extractor_documento()


@aplicacion_http.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@aplicacion_http.post("/procesar")
def procesar_documento(
    solicitud: SolicitudDocumento,
    extractor: ExtractorDocumento = Depends(dependencia_extractor_documento),
) -> ResultadoDocumento:
    try:
        return extractor.extraer_documento(solicitud.texto)
    except ErrorConfiguracionInfraestructura as exc:
        LOGGER.exception("Error de configuracion: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ErrorRespaldoLLM as exc:
        LOGGER.exception("Error de respaldo LLM: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ErrorDocumentoBase as exc:
        LOGGER.exception("Error controlado de negocio: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        LOGGER.exception("Error inesperado en /procesar: %s", exc)
        raise HTTPException(status_code=500, detail="Error interno no controlado.") from exc
