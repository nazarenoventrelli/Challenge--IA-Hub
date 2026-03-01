from __future__ import annotations


class PromptDocumento:
    VERSION = "1.0"

    TEMPLATE = """
Sos un extractor de informacion estructurada.
Tu tarea es convertir texto libre en JSON valido estricto.

Reglas:
- Responde solo JSON, sin markdown.
- Inclui exactamente estas claves en \"output_estructurado\":
  - titulo (string)
  - resumen (string)
  - entidades_clave (array de strings)
  - conceptos_principales (array de strings)
  - datos_relevantes (objeto con claves obligatorias: volumen_estimado, latencia_objetivo, presupuesto)
  - acciones_sugeridas (array de strings)
- Inclui una clave \"warnings\" (array de strings). Si no hay warnings usa [].
- Si falta informacion, no inventes datos concretos. Usa valores prudentes y agrega warning.

Estructura obligatoria de salida:
{{
  \"output_estructurado\": {{
    \"titulo\": \"...\",
    \"resumen\": \"...\",
    \"entidades_clave\": [\"...\"],
    \"conceptos_principales\": [\"...\"],
    \"datos_relevantes\": {{
      \"volumen_estimado\": \"...\",
      \"latencia_objetivo\": \"...\",
      \"presupuesto\": \"...\"
    }},
    \"acciones_sugeridas\": [\"...\"]
  }},
  \"warnings\": []
}}

Texto de entrada:
\"\"\"
{texto}
\"\"\"
""".strip()

    @classmethod
    def construir(cls, texto: str) -> str:
        return cls.TEMPLATE.format(texto=texto)


def construir_instruccion_documento(texto: str) -> str:
    return PromptDocumento.construir(texto)
