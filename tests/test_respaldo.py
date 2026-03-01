import json

import pytest

from app.dominio.modelos_documento import ErrorProveedorLLM, ErrorRespaldoLLM, ErrorSalidaLLM
from app.infraestructura.llm.orquestador_llm import OrquestadorLLM


class ProveedorSiempreFalla:
    proveedor = "google"
    modelo = "gemini-3-flash-preview"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        raise ErrorProveedorLLM("fallo de red simulado")


class ProveedorExitoso:
    proveedor = "openrouter"
    modelo = "qwen/qwen3.5-plus-02-15"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        return '{"valor": "ok"}'


class ProveedorConSalidaErronea:
    proveedor = "google"
    modelo = "gemini-3-flash-preview"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        return '{"otro": "sin_valor"}'


class ProveedorInestable:
    proveedor = "google"
    modelo = "gemini-3-flash-preview"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        if self.llamadas == 1:
            return "respuesta invalida"
        return '{"valor": "ok"}'


class RelojFalso:
    def __init__(self) -> None:
        self.t = 0.0

    def ahora(self) -> float:
        return self.t

    def dormir(self, segundos: float) -> None:
        self.t += segundos


def _procesar_json_objeto(texto: str) -> dict:
    try:
        contenido = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ErrorSalidaLLM("No se pudo parsear JSON") from exc
    if not isinstance(contenido, dict):
        raise ErrorSalidaLLM("El contenido no es un objeto JSON")
    return contenido


def test_respaldo_usa_segundo_proveedor() -> None:
    proveedor_falla = ProveedorSiempreFalla()
    proveedor_ok = ProveedorExitoso()

    orquestador = OrquestadorLLM(
        proveedores=[proveedor_falla, proveedor_ok],
        intentos_por_proveedor=2,
        backoff_inicial_segundos=0.01,
        timeout_segundos=1,
        funcion_dormir=lambda _: None,
    )
    resultado = orquestador.generar(
        instruccion="instruccion de prueba",
        procesador_salida=_procesar_json_objeto,
    )

    assert resultado.proveedor == "openrouter"
    assert resultado.resultado == {"valor": "ok"}
    assert proveedor_falla.llamadas == 2
    assert proveedor_ok.llamadas == 1


def test_reintento_en_mismo_proveedor_si_procesador_falla() -> None:
    proveedor = ProveedorInestable()
    orquestador = OrquestadorLLM(
        proveedores=[proveedor],
        intentos_por_proveedor=2,
        backoff_inicial_segundos=0.01,
        timeout_segundos=1,
        funcion_dormir=lambda _: None,
    )

    resultado = orquestador.generar(
        instruccion="instruccion",
        procesador_salida=_procesar_json_objeto,
    )
    assert resultado.proveedor == "google"
    assert resultado.intentos == 2
    assert proveedor.llamadas == 2


def test_fallback_si_procesador_lanza_error_no_tipado() -> None:
    proveedor_invalido = ProveedorConSalidaErronea()
    proveedor_ok = ProveedorExitoso()

    orquestador = OrquestadorLLM(
        proveedores=[proveedor_invalido, proveedor_ok],
        intentos_por_proveedor=1,
        timeout_segundos=1,
    )

    resultado = orquestador.generar(
        instruccion="instruccion",
        procesador_salida=lambda texto: json.loads(texto)["valor"],
    )

    assert resultado.resultado == "ok"
    assert resultado.proveedor == "openrouter"
    assert proveedor_invalido.llamadas == 1
    assert proveedor_ok.llamadas == 1


def test_corta_por_tiempo_maximo_total() -> None:
    reloj = RelojFalso()
    proveedor_falla = ProveedorSiempreFalla()

    orquestador = OrquestadorLLM(
        proveedores=[proveedor_falla],
        intentos_por_proveedor=5,
        backoff_inicial_segundos=10,
        timeout_segundos=30,
        tiempo_maximo_total_segundos=5,
        funcion_dormir=reloj.dormir,
        funcion_monotono=reloj.ahora,
    )

    with pytest.raises(ErrorRespaldoLLM):
        orquestador.generar(
            instruccion="instruccion",
            procesador_salida=_procesar_json_objeto,
        )

    assert proveedor_falla.llamadas == 1


def test_orquestador_es_generico_sin_json() -> None:
    proveedor = ProveedorExitoso()
    orquestador = OrquestadorLLM(
        proveedores=[proveedor],
        intentos_por_proveedor=1,
        timeout_segundos=1,
    )

    resultado = orquestador.generar(
        instruccion="instruccion",
        procesador_salida=lambda texto: texto.upper(),
    )
    assert isinstance(resultado.resultado, str)
