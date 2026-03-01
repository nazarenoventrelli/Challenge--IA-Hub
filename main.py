from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

from app.dominio.modelos_documento import ErrorDocumentoBase
from app.infraestructura.llm.fabrica_cliente_llm import obtener_extractor_documento


def _leer_texto_desde_archivo(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _resolver_entradas(args: argparse.Namespace) -> list[tuple[str, str]]:
    entradas: list[tuple[str, str]] = []

    if args.texto:
        entradas.append(("texto_directo", args.texto))

    if args.archivo:
        ruta = Path(args.archivo)
        entradas.append((str(ruta), _leer_texto_desde_archivo(ruta)))

    if args.carpeta_inputs:
        carpeta = Path(args.carpeta_inputs)
        archivos = sorted(carpeta.glob("*.txt"))
        for archivo in archivos:
            entradas.append((str(archivo), _leer_texto_desde_archivo(archivo)))

    return entradas


def _serializar_resultados(resultados: Iterable[dict]) -> str:
    return json.dumps(list(resultados), ensure_ascii=False, indent=2, default=str)


def main() -> int:
    parser = argparse.ArgumentParser(description="Procesador de textos para challenge IA Hub.")
    parser.add_argument("--texto", type=str, help="Texto a procesar.")
    parser.add_argument("--archivo", type=str, help="Archivo .txt a procesar.")
    parser.add_argument("--carpeta-inputs", type=str, help="Carpeta con archivos .txt.")
    parser.add_argument("--salida", type=str, help="Ruta opcional para guardar el JSON final.")
    args = parser.parse_args()

    entradas = _resolver_entradas(args)
    if not entradas:
        parser.error("Debes indicar --texto, --archivo o --carpeta-inputs")

    extractor = obtener_extractor_documento()
    resultados = []

    for _, texto in entradas:
        try:
            resultado = extractor.extraer_documento(texto).model_dump(mode="json")
        except ErrorDocumentoBase as exc:
            resultado = {
                "input_original": texto,
                "output_estructurado": {
                    "titulo": "Sin titulo",
                    "resumen": "No se pudo procesar el input por error del proveedor.",
                    "entidades_clave": [],
                    "conceptos_principales": [],
                    "datos_relevantes": {
                        "volumen_estimado": "no disponible",
                        "latencia_objetivo": "no disponible",
                        "presupuesto": "no disponible",
                    },
                    "acciones_sugeridas": [],
                },
                "warnings": [str(exc)],
            }
        resultados.append(resultado)

    serializado = _serializar_resultados(resultados)
    print(serializado)

    if args.salida:
        Path(args.salida).write_text(serializado, encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
