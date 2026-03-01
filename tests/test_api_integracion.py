from fastapi.testclient import TestClient

from app.adaptadores.adaptador_http_local import aplicacion_http, dependencia_extractor_documento
from app.dominio.esquema_documento import DatosRelevantesEsquema, DocumentoEsquema
from app.dominio.modelos_documento import ErrorRespaldoLLM, ResultadoDocumento


class ExtractorFalsoExitoso:
    def extraer_documento(self, texto: str) -> ResultadoDocumento:
        return ResultadoDocumento(
            input_original=texto,
            output_estructurado=DocumentoEsquema(
                titulo="Titulo",
                resumen="Resumen",
                entidades_clave=["FastAPI"],
                conceptos_principales=["embeddings"],
                datos_relevantes=DatosRelevantesEsquema(
                    volumen_estimado="10k requests/hora",
                    latencia_objetivo="<200ms p95",
                    presupuesto="$50k USD",
                ),
                acciones_sugeridas=["Definir POC"],
            ),
            warnings=[],
        )


class ExtractorFalsoConError:
    def extraer_documento(self, texto: str) -> ResultadoDocumento:
        raise ErrorRespaldoLLM("todos los proveedores fallaron")


def test_procesar_exitoso() -> None:
    aplicacion_http.dependency_overrides[dependencia_extractor_documento] = lambda: ExtractorFalsoExitoso()
    cliente = TestClient(aplicacion_http)

    respuesta = cliente.post("/procesar", json={"texto": "texto de prueba"})
    assert respuesta.status_code == 200
    data = respuesta.json()
    assert data["output_estructurado"]["titulo"] == "Titulo"
    assert data["output_estructurado"]["datos_relevantes"]["presupuesto"] == "$50k USD"

    aplicacion_http.dependency_overrides.clear()


def test_procesar_error_respaldo() -> None:
    aplicacion_http.dependency_overrides[dependencia_extractor_documento] = lambda: ExtractorFalsoConError()
    cliente = TestClient(aplicacion_http)

    respuesta = cliente.post("/procesar", json={"texto": "texto de prueba"})
    assert respuesta.status_code == 502
    assert "todos los proveedores fallaron" in respuesta.json()["detail"]

    aplicacion_http.dependency_overrides.clear()
