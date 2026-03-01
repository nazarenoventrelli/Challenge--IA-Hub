from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator


def _validar_lista_texto_estricta(valor: Any, nombre_campo: str) -> list[str]:
    if not isinstance(valor, list):
        raise ValueError(f"El campo {nombre_campo} debe ser una lista de strings.")
    salida = []
    for item in valor:
        if not isinstance(item, str):
            raise ValueError(f"El campo {nombre_campo} debe contener solo strings.")
        texto = item.strip()
        if not texto:
            raise ValueError(f"El campo {nombre_campo} no admite strings vacios.")
        salida.append(texto)
    return salida


class DocumentoEstructurado(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    titulo: str = Field(min_length=1)
    resumen: str = Field(min_length=1)
    entidades_clave: list[str]
    conceptos_principales: list[str]
    datos_relevantes: "DatosRelevantes"
    acciones_sugeridas: list[str]

    @field_validator("titulo", "resumen", mode="before")
    @classmethod
    def validar_texto_principal(cls, valor: Any) -> str:
        if valor is None:
            return ""
        texto = str(valor).strip()
        return texto

    @field_validator("entidades_clave", "conceptos_principales", "acciones_sugeridas", mode="before")
    @classmethod
    def validar_listas(cls, valor: Any, info: ValidationInfo) -> list[str]:
        return _validar_lista_texto_estricta(valor, info.field_name)

    @field_validator("datos_relevantes", mode="before")
    @classmethod
    def validar_datos_relevantes(cls, valor: Any) -> dict[str, Any] | DatosRelevantes:
        if isinstance(valor, DatosRelevantes):
            return valor
        if not isinstance(valor, dict):
            raise ValueError("El campo datos_relevantes debe ser un objeto JSON.")
        salida: dict[str, Any] = {}
        for clave, dato in valor.items():
            clave_limpia = str(clave).strip()
            if not clave_limpia:
                raise ValueError("datos_relevantes no admite claves vacias.")
            salida[clave_limpia] = dato
        return salida


class DatosRelevantes(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    volumen_estimado: str = Field(min_length=1)
    latencia_objetivo: str = Field(min_length=1)
    presupuesto: str = Field(min_length=1)


class ResultadoProceso(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_original: str
    output_estructurado: DocumentoEstructurado
    warnings: list[str]

    @field_validator("warnings", mode="before")
    @classmethod
    def validar_warnings(cls, valor: Any, info: ValidationInfo) -> list[str]:
        return _validar_lista_texto_estricta(valor, info.field_name)


class SolicitudProceso(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    texto: str = Field(min_length=1)


class RespuestaLLMEsperada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    output_estructurado: DocumentoEstructurado
    warnings: list[str]
