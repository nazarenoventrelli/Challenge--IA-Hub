from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any, Callable, Protocol

import requests

from app.excepciones import ErrorProveedorLLM, ErrorRespaldoLLM, ErrorSalidaLLM
from app.util_json import extraer_primer_json

LOGGER = logging.getLogger(__name__)


class ProveedorLLM(Protocol):
    proveedor: str
    modelo: str

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        ...


@dataclass
class ResultadoGeneracionLLM:
    contenido: dict[str, Any]
    proveedor: str
    modelo: str
    intentos: int


class ClienteGemini:
    proveedor = "google"

    def __init__(self, api_key: str, modelo: str) -> None:
        self.api_key = api_key
        self.modelo = modelo
        self.url_base = "https://generativelanguage.googleapis.com/v1beta"

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        url = f"{self.url_base}/models/{self.modelo}:generateContent?key={self.api_key}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
            },
        }

        try:
            respuesta = requests.post(
                url=url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=timeout_segundos,
            )
        except requests.RequestException as exc:
            raise ErrorProveedorLLM(f"Gemini fallo por error de red: {exc}") from exc

        if not respuesta.ok:
            raise ErrorProveedorLLM(f"Gemini devolvio status {respuesta.status_code}: {respuesta.text[:300]}")

        try:
            datos = respuesta.json()
        except ValueError as exc:
            raise ErrorSalidaLLM("Gemini no devolvio JSON de transporte valido.") from exc

        try:
            texto = datos["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ErrorSalidaLLM("Gemini no devolvio contenido util.") from exc

        if not isinstance(texto, str) or not texto.strip():
            raise ErrorSalidaLLM("Gemini devolvio contenido vacio.")
        return texto


class ClienteOpenRouter:
    proveedor = "openrouter"

    def __init__(self, api_key: str, modelo: str) -> None:
        self.api_key = api_key
        self.modelo = modelo
        self.url = "https://openrouter.ai/api/v1/chat/completions"

    def generar(self, prompt: str, timeout_segundos: int) -> str:
        payload = {
            "model": self.modelo,
            "messages": [
                {
                    "role": "system",
                    "content": "Responde unicamente JSON valido.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
        }

        try:
            respuesta = requests.post(
                url=self.url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=timeout_segundos,
            )
        except requests.RequestException as exc:
            raise ErrorProveedorLLM(f"OpenRouter fallo por error de red: {exc}") from exc

        if not respuesta.ok:
            raise ErrorProveedorLLM(
                f"OpenRouter devolvio status {respuesta.status_code}: {respuesta.text[:300]}"
            )

        try:
            datos = respuesta.json()
        except ValueError as exc:
            raise ErrorSalidaLLM("OpenRouter no devolvio JSON de transporte valido.") from exc

        try:
            texto = datos["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ErrorSalidaLLM("OpenRouter no devolvio contenido util.") from exc

        if not isinstance(texto, str) or not texto.strip():
            raise ErrorSalidaLLM("OpenRouter devolvio contenido vacio.")
        return texto


class ClienteLLMConFallback:
    def __init__(
        self,
        proveedores: list[ProveedorLLM],
        intentos_por_proveedor: int = 3,
        backoff_inicial_segundos: float = 1.0,
        timeout_segundos: int = 45,
    ) -> None:
        self._proveedores = proveedores
        self._intentos_por_proveedor = max(1, intentos_por_proveedor)
        self._backoff_inicial_segundos = max(0.1, backoff_inicial_segundos)
        self._timeout_segundos = max(1, timeout_segundos)

    def generar_json(
        self,
        prompt: str,
        validador_respuesta: Callable[[dict[str, Any]], None] | None = None,
    ) -> ResultadoGeneracionLLM:
        errores: list[str] = []

        for proveedor in self._proveedores:
            for intento in range(1, self._intentos_por_proveedor + 1):
                try:
                    texto = proveedor.generar(prompt=prompt, timeout_segundos=self._timeout_segundos)
                    contenido = extraer_primer_json(texto)
                    if not isinstance(contenido, dict):
                        raise ErrorSalidaLLM("El contenido generado no es un objeto JSON.")
                    if validador_respuesta is not None:
                        validador_respuesta(contenido)

                    LOGGER.info(
                        "Respuesta LLM exitosa proveedor=%s modelo=%s intento=%s",
                        proveedor.proveedor,
                        proveedor.modelo,
                        intento,
                    )
                    return ResultadoGeneracionLLM(
                        contenido=contenido,
                        proveedor=proveedor.proveedor,
                        modelo=proveedor.modelo,
                        intentos=intento,
                    )
                except (ErrorProveedorLLM, ErrorSalidaLLM) as exc:
                    detalle = (
                        f"proveedor={proveedor.proveedor} modelo={proveedor.modelo} "
                        f"intento={intento}/{self._intentos_por_proveedor} error={exc}"
                    )
                    errores.append(detalle)
                    LOGGER.warning("Fallo en llamada LLM: %s", detalle)

                    if intento < self._intentos_por_proveedor:
                        espera = self._backoff_inicial_segundos * (2 ** (intento - 1))
                        time.sleep(espera)
                        continue
                    break

        detalle_final = " | ".join(errores)
        raise ErrorRespaldoLLM(f"Fallaron todos los proveedores LLM. Detalles: {detalle_final}")
