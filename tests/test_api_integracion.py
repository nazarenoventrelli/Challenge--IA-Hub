from __future__ import annotations

from fastapi.testclient import TestClient

from app.api import app_api, dependencia_servicio
from app.excepciones import ErrorRespaldoLLM
from app.modelos import DatosRelevantes, DocumentoEstructurado, ResultadoProceso


class ServicioFalsoExitoso:
    def procesar(self, texto: str) -> ResultadoProceso:
        return ResultadoProceso(
            input_original=texto,
            output_estructurado=DocumentoEstructurado(
                titulo="Titulo",
                resumen="Resumen",
                entidades_clave=["FastAPI"],
                conceptos_principales=["embeddings"],
                datos_relevantes=DatosRelevantes(
                    volumen_estimado="10k requests/hora",
                    latencia_objetivo="<200ms p95",
                    presupuesto="$50k USD",
                ),
                acciones_sugeridas=["Definir POC"],
            ),
            warnings=[],
        )


class ServicioFalsoConError:
    def procesar(self, texto: str) -> ResultadoProceso:
        raise ErrorRespaldoLLM("todos los proveedores fallaron")


def test_procesar_exitoso() -> None:
    app_api.dependency_overrides[dependencia_servicio] = lambda: ServicioFalsoExitoso()
    cliente = TestClient(app_api)

    respuesta = cliente.post("/procesar", json={"texto": "texto de prueba"})
    assert respuesta.status_code == 200
    data = respuesta.json()
    assert data["output_estructurado"]["titulo"] == "Titulo"
    assert data["output_estructurado"]["datos_relevantes"]["presupuesto"] == "$50k USD"

    app_api.dependency_overrides.clear()


def test_procesar_error_respaldo() -> None:
    app_api.dependency_overrides[dependencia_servicio] = lambda: ServicioFalsoConError()
    cliente = TestClient(app_api)

    respuesta = cliente.post("/procesar", json={"texto": "texto de prueba"})
    assert respuesta.status_code == 502
    assert "todos los proveedores fallaron" in respuesta.json()["detail"]

    app_api.dependency_overrides.clear()
