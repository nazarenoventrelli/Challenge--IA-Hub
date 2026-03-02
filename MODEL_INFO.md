# Informacion del Modelo Usado

## Eleccion
- **Categoria:** GROQ
- **Proveedor/Plataforma:** GROQ
- **Modelo:** openai/gpt-oss-120b
- **Fecha de acceso:** 2026-03-01

## Justificacion
Elegi Groq como plataforma de inferencia por estar optimizada para dar excelentes tiempos de respuesta.
En cuanto al modelo es mas que suficiente para la tarea de extraccion de datos y tiene una buena relacion precio/capacidad.


## Alternativas consideradas
- `google / gemini-3-flash-preview` como fallback en caso de error del proveedor principal. Lo elegi por ser un modelo sota con bajo precio por ser la version flash mas pequeña. Y buena capacidad de razonamiento.

- `openrouter qwen/qwen3.5-plus-02-15` como alternativa tambien con buena relacion precio/inteligencia.


Los 3 modelos son mas que suficientes para una tarea de extraccion de datos aunque para mayor confiabilidad se puede elegir un modelo mas fuerte en razonamiento sacrificando velocidad y costo.