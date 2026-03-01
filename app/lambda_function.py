from __future__ import annotations

from mangum import Mangum

from app.api import app_api

manejador = Mangum(app_api)
handler = manejador

