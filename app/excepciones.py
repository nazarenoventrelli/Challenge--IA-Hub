class ErrorIAHub(Exception):
    """Error base del sistema."""


class ErrorConfiguracion(ErrorIAHub):
    """Error de configuracion del servicio."""


class ErrorProveedorLLM(ErrorIAHub):
    """Error al llamar al proveedor LLM."""


class ErrorSalidaLLM(ErrorIAHub):
    """Salida invalida o no parseable del LLM."""


class ErrorRespaldoLLM(ErrorIAHub):
    """Fallaron todos los proveedores configurados."""
