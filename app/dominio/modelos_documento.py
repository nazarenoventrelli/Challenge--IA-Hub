from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.dominio.esquema_documento import DocumentoEsquema


class ErrorDocumentoBase(Exception):
    """Error base del dominio de documentos."""


class ErrorConfiguracionInfraestructura(ErrorDocumentoBase):
    """Error de configuracion del sistema."""


class ErrorProveedorLLM(ErrorDocumentoBase):
    """Error al llamar al proveedor LLM."""


class ErrorSalidaLLM(ErrorDocumentoBase):
    """Salida invalida o no parseable del LLM."""


class ErrorRespaldoLLM(ErrorDocumentoBase):
    """Fallaron todos los proveedores configurados."""


class SolicitudDocumento(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    texto: str = Field(min_length=1)


class ResultadoDocumento(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_original: str
    output_estructurado: DocumentoEsquema
    warnings: list[str]
