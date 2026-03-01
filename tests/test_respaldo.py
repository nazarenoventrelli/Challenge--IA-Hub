from app.cliente_llm import ClienteLLMConFallback
from app.excepciones import ErrorProveedorLLM


class ProveedorSiempreFalla:
    proveedor = "google"
    modelo = "gemini-3-flash-preview"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        raise ErrorProveedorLLM("fallo de red simulado")


class ProveedorExitoso:
    proveedor = "openrouter"
    modelo = "qwen/qwen3.5-plus-02-15"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        return """
        {
          "output_estructurado": {
            "titulo": "Titulo",
            "resumen": "Resumen",
            "entidades_clave": ["A"],
            "conceptos_principales": ["B"],
            "datos_relevantes": {"clave": "valor"},
            "acciones_sugeridas": ["C"]
          },
          "warnings": []
        }
        """


class ProveedorInestable:
    proveedor = "google"
    modelo = "gemini-3-flash-preview"

    def __init__(self) -> None:
        self.llamadas = 0

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        self.llamadas += 1
        if self.llamadas == 1:
            return "respuesta invalida"
        return '{"output_estructurado": {"titulo": "Ok", "resumen": "Ok", "entidades_clave": [], "conceptos_principales": [], "datos_relevantes": {}, "acciones_sugeridas": []}, "warnings": []}'


def test_respaldo_usa_segundo_proveedor() -> None:
    proveedor_falla = ProveedorSiempreFalla()
    proveedor_ok = ProveedorExitoso()

    cliente = ClienteLLMConFallback(
        proveedores=[proveedor_falla, proveedor_ok],
        intentos_por_proveedor=2,
        backoff_inicial_segundos=0.01,
        timeout_segundos=1,
    )
    resultado = cliente.generar_json("prompt de prueba")

    assert resultado.proveedor == "openrouter"
    assert proveedor_falla.llamadas == 2
    assert proveedor_ok.llamadas == 1


def test_reintento_en_mismo_proveedor_si_json_invalido() -> None:
    proveedor = ProveedorInestable()
    cliente = ClienteLLMConFallback(
        proveedores=[proveedor],
        intentos_por_proveedor=2,
        backoff_inicial_segundos=0.01,
        timeout_segundos=1,
    )

    resultado = cliente.generar_json("prompt")
    assert resultado.proveedor == "google"
    assert resultado.intentos == 2
    assert proveedor.llamadas == 2
