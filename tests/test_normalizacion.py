from app.modelos import DocumentoEstructurado
from app.normalizacion import generar_warnings_calidad


def test_generar_warnings_calidad_detecta_faltantes_semanticos() -> None:
    documento = DocumentoEstructurado(
        titulo="Titulo",
        resumen="Resumen",
        entidades_clave=[],
        conceptos_principales=[],
        datos_relevantes={
            "volumen_estimado": "10k requests/hora",
            "latencia_objetivo": "<200ms p95",
            "presupuesto": "$50k USD",
        },
        acciones_sugeridas=[],
    )
    warnings = generar_warnings_calidad(documento)

    assert "No se detectaron entidades clave." in warnings
    assert "No se detectaron conceptos principales." in warnings
    assert "No se detectaron acciones sugeridas." in warnings


def test_generar_warnings_calidad_sin_alertas() -> None:
    documento = DocumentoEstructurado(
        titulo="Doc",
        resumen="Resumen",
        entidades_clave=["FastAPI", "Redis", "Pinecone"],
        conceptos_principales=["embeddings"],
        datos_relevantes={
            "volumen_estimado": "10k requests/hora",
            "latencia_objetivo": "<200ms p95",
            "presupuesto": "$50k USD",
        },
        acciones_sugeridas=["Definir POC", "medir latencia"],
    )

    warnings = generar_warnings_calidad(documento)
    assert warnings == []
