from __future__ import annotations

from mangum import Mangum

from app.adaptadores.adaptador_http_local import aplicacion_http

manejador = Mangum(aplicacion_http)
handler = manejador
