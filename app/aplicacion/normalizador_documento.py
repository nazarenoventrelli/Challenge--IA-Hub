from __future__ import annotations

from app.dominio.esquema_documento import DocumentoEsquema


def generar_warnings_calidad_documento(documento: DocumentoEsquema) -> list[str]:
    warnings: list[str] = []

    if not documento.entidades_clave:
        warnings.append("No se detectaron entidades clave.")

    if not documento.conceptos_principales:
        warnings.append("No se detectaron conceptos principales.")

    if not documento.acciones_sugeridas:
        warnings.append("No se detectaron acciones sugeridas.")

    return list(dict.fromkeys(warnings))
