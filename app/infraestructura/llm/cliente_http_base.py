from __future__ import annotations

from typing import Any

import requests

from app.dominio.modelos_documento import ErrorProveedorLLM, ErrorSalidaLLM


class ClienteHTTPBase:
    def _post_json(
        self,
        *,
        url: str,
        payload: dict[str, Any],
        headers: dict[str, str],
        timeout_segundos: int,
        nombre_proveedor: str,
    ) -> dict[str, Any]:
        try:
            respuesta = requests.post(
                url=url,
                json=payload,
                headers=headers,
                timeout=timeout_segundos,
            )
        except requests.RequestException as exc:
            raise ErrorProveedorLLM(f"{nombre_proveedor} fallo por error de red: {exc}") from exc

        if not respuesta.ok:
            raise ErrorProveedorLLM(
                f"{nombre_proveedor} devolvio status {respuesta.status_code}: {respuesta.text[:300]}"
            )

        try:
            datos = respuesta.json()
        except ValueError as exc:
            raise ErrorSalidaLLM(
                f"{nombre_proveedor} no devolvio JSON de transporte valido."
            ) from exc

        if not isinstance(datos, dict):
            raise ErrorSalidaLLM(
                f"{nombre_proveedor} devolvio un cuerpo JSON no valido (no es objeto)."
            )

        return datos
