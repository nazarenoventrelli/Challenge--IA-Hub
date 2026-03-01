import pytest
from pydantic import ValidationError

from app.modelos import RespuestaLLMEsperada


def test_respuesta_llm_valida_esquema_correcto() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Definición de arquitectura para sistema de recomendaciones",
            "resumen": "Se acordó arquitectura híbrida usando vector DB y servicio FastAPI",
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
                "Definir métricas (María)",
            ],
        },
        "warnings": [],
    }

    modelo = RespuestaLLMEsperada.model_validate(payload)
    assert modelo.output_estructurado.titulo.startswith("Definición")


def test_respuesta_llm_rechaza_campos_extra() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Titulo",
            "resumen": "Resumen",
            "entidades_clave": ["A"],
            "conceptos_principales": ["B"],
            "datos_relevantes": {"k": "v"},
            "acciones_sugeridas": ["C"],
            "campo_extra": "no permitido",
        },
        "warnings": [],
    }

    with pytest.raises(ValidationError):
        RespuestaLLMEsperada.model_validate(payload)


def test_respuesta_llm_rechaza_tipos_incorrectos() -> None:
    payload = {
        "output_estructurado": {
            "titulo": "Titulo",
            "resumen": "Resumen",
            "entidades_clave": "A, B, C",
            "conceptos_principales": ["B"],
            "datos_relevantes": {"k": "v"},
            "acciones_sugeridas": ["C"],
        },
        "warnings": [],
    }

    with pytest.raises(ValidationError):
        RespuestaLLMEsperada.model_validate(payload)

