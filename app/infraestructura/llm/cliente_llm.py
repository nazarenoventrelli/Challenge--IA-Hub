from __future__ import annotations

from typing import Protocol

from app.dominio.modelos_documento import ErrorSalidaLLM
from app.infraestructura.llm.cliente_http_base import ClienteHTTPBase


class ClienteLLM(Protocol):
    proveedor: str
    modelo: str

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        ...


class ClienteGeminiLLM(ClienteHTTPBase):
    proveedor = "google"

    def __init__(self, api_key: str, modelo: str) -> None:
        self.api_key = api_key
        self.modelo = modelo
        self.url_base = "https://generativelanguage.googleapis.com/v1beta"

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        url = f"{self.url_base}/models/{self.modelo}:generateContent?key={self.api_key}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": instruccion}],
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
            },
        }

        datos = self._post_json(
            url=url,
            payload=payload,
            headers={"Content-Type": "application/json"},
            timeout_segundos=timeout_segundos,
            nombre_proveedor="Gemini",
        )

        try:
            texto = datos["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ErrorSalidaLLM("Gemini no devolvio contenido util.") from exc

        if not isinstance(texto, str) or not texto.strip():
            raise ErrorSalidaLLM("Gemini devolvio contenido vacio.")
        return texto
