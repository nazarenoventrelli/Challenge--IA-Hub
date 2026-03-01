import pytest
from pydantic import ValidationError

from app.dominio.esquema_documento import RespuestaDocumentoLLMEsquema


def test_respuesta_llm_valida_esquema_correcto() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Definicion de arquitectura para sistema de recomendaciones",
            "resumen": "Se acordo arquitectura hibrida usando vector DB y servicio FastAPI",
            "entidades_clave": ["API Gateway", "Pinecone", "FastAPI", "Redis"],
            "conceptos_principales": ["Filtrado colaborativo", "Embeddings", "Eventos Kafka"],
            "datos_relevantes": {
                "volumen_estimado": "10k requests/hora",
                "latencia_objetivo": "<200ms p95",
                "presupuesto": "$50k USD",
            },
            "acciones_sugeridas": [
                "Investigar vector DB (Juan)",
                "Preparar dataset (Ana)",
                "Definir metricas (Maria)",
            ],
        },
        "warnings": [],
    }

    modelo = RespuestaDocumentoLLMEsquema.model_validate(payload)
    assert modelo.output_estructurado.titulo.startswith("Definicion")


def test_respuesta_llm_rechaza_campos_extra() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Titulo",
            "resumen": "Resumen",
            "entidades_clave": ["A"],
            "conceptos_principales": ["B"],
            "datos_relevantes": {
                "volumen_estimado": "10k requests/hora",
                "latencia_objetivo": "<200ms p95",
                "presupuesto": "$50k USD",
            },
            "acciones_sugeridas": ["C"],
            "campo_extra": "no permitido",
        },
        "warnings": [],
    }

    with pytest.raises(ValidationError):
        RespuestaDocumentoLLMEsquema.model_validate(payload)


def test_respuesta_llm_rechaza_tipos_incorrectos() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Titulo",
            "resumen": "Resumen",
            "entidades_clave": "A, B, C",
            "conceptos_principales": ["B"],
            "datos_relevantes": {
                "volumen_estimado": "10k requests/hora",
                "latencia_objetivo": "<200ms p95",
                "presupuesto": "$50k USD",
            },
            "acciones_sugeridas": ["C"],
        },
        "warnings": [],
    }

    with pytest.raises(ValidationError):
        RespuestaDocumentoLLMEsquema.model_validate(payload)
