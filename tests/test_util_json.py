from app.dominio.modelos_documento import ErrorSalidaLLM
from app.validacion.validacion_json import extraer_primer_json


def test_extraer_json_directo() -> None:
    texto = '{"a": 1, "b": "ok"}'
    resultado = extraer_primer_json(texto)
    assert resultado == {"a": 1, "b": "ok"}


def test_extraer_json_desde_bloque_markdown() -> None:
    texto = "respuesta:\n```json\n{\"x\": [1,2,3]}\n```"
    resultado = extraer_primer_json(texto)
    assert resultado == {"x": [1, 2, 3]}


def test_error_si_no_hay_json() -> None:
    texto = "esto no tiene contenido estructurado"
    try:
        extraer_primer_json(texto)
    except ErrorSalidaLLM:
        assert True
        return
    assert False, "Se esperaba ErrorSalidaLLM"
