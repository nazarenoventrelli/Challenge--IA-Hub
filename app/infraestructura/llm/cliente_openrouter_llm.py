from __future__ import annotations

from app.dominio.modelos_documento import ErrorSalidaLLM
from app.infraestructura.llm.cliente_http_base import ClienteHTTPBase


class ClienteOpenRouterLLM(ClienteHTTPBase):
    proveedor = "openrouter"

    def __init__(self, api_key: str, modelo: str) -> None:
        self.api_key = api_key
        self.modelo = modelo
        self.url = "https://openrouter.ai/api/v1/chat/completions"

    def generar_texto(self, instruccion: str, timeout_segundos: int) -> str:
        payload = {
            "model": self.modelo,
            "messages": [
                {
                    "role": "system",
                    "content": "Responde unicamente JSON valido.",
                },
                {
                    "role": "user",
                    "content": instruccion,
                },
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
        }

        datos = self._post_json(
            url=self.url,
            payload=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            timeout_segundos=timeout_segundos,
            nombre_proveedor="OpenRouter",
        )

        try:
            texto = datos["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ErrorSalidaLLM("OpenRouter no devolvio contenido util.") from exc

        if not isinstance(texto, str) or not texto.strip():
            raise ErrorSalidaLLM("OpenRouter devolvio contenido vacio.")
        return texto
