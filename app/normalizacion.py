from __future__ import annotations

from app.modelos import DocumentoEstructurado


def generar_warnings_calidad(documento: DocumentoEstructurado) -> list[str]:
    warnings: list[str] = []

    if not documento.entidades_clave:
        warnings.append("No se detectaron entidades clave.")

    if not documento.conceptos_principales:
        warnings.append("No se detectaron conceptos principales.")

    if not documento.acciones_sugeridas:
        warnings.append("No se detectaron acciones sugeridas.")

    return list(dict.fromkeys(warnings))
