# Proceso de Desarrollo

## Herramientas de IA Usadas
- [ ] GitHub Copilot
- [ ] Cursor
- [x] ChatGPT
- [ ] Claude
- [x] Otra: Codex (GPT-5.3-Codex razonamiento medium o extra-high) 
             e inicialmente Kiro con Claude Opus 4.6

## Mi Flujo de Trabajo

### 1. Planificacion

Inicialmente me gusta interpretar los requisitos y hacer un listado de las tareas a completar en limpio.
Despues hice algo de brainstorming con chatgpt para validar mis ideas o tener nuevas.
Le di un prompt con varios de los puntos que considere a dos agentes, Kiro y Codex en simultaneo.
Me quede con la solucion de codex por ser mas clara y ordenada.
Hice algunas pruebas locales anotando los puntos del codigo que queria corregir.
Agregue algunos detalles en el codigo con codex.
Y documente.


### 2. Prompts que me funcionaron

 "Dado el documento challenge_IAHUB.md completa el desafio con lo que pida cumpliendo ademas lo siguiente:

-codigo en python en español
-llm client con fallback mechanism entre google cloud gemini-3-flash-preview y openrouter qwen/qwen3.5-plus-02-15
-logging
-retries y manejo de excepciones
-pydantic para validar el modelo generado
-lambda simple exponiendo endpoint process 
-dockerizacion para correr local
-unit testing y tests de integracion 
no escribas .mds"

"verifica que todo en el proyecto este en español, el endpoint /process deberia ser procesar por ejemplo "

"-Hace que pydantic valide el esquema del json esperado, los objetos anidados deben incluirse por ej los de datos_relevantes con volumen_estimado,latencia_objetivo y presupuesto { 
"input_original": "Minuta de reunión de arquitectura...",
"output_estructurado": {
"titulo": "Definición de arquitectura para sistema de recomendaciones",
"resumen": "Se acordó arquitectura híbrida usando vector DB y servicio FastAPI",
"entidades_clave": ["API Gateway", "Pinecone", "FastAPI", "Redis"],
"conceptos_principales": ["Filtrado colaborativo", "Embeddings", "Eventos Kafka"],
"datos_relevantes": {
"volumen_estimado": "10k requests/hora",
"latencia_objetivo": "<200ms p95",
"presupuesto": "$50k USD"
},
"acciones_sugeridas": [
"Investigar vector DB (Juan)",
"Preparar dataset (Ana)",
"Definir métricas (María)"
]
},
"warnings": []
}"

"ordena el codigo aplicando capas y renombrando los archivos de forma descriptiva segun corresponda para todo el proyecto"



### 3. Partes donde IA me ayudo

La IA genero todo el codigo, armo los inputs de prueba, valido mi plan de arquitectura y ayudo en refactorizacion. Realmente hizo la mayor carga de trabajo, yo solamente di lineamientos generales y probe que funcione como esperaba.


### 4. Decisiones Tecnicas
| Decision |  Con ayuda de IA? | Justificacion |

#| Elegir Opción C | No | Es el caso que mas me atrajo por complejidad y era el sugerido. Permite evaluar mejor extracción semántica, manejo de incertidumbre y generación de warnings. |

| Diseñar el sistema como función lambda ejecutable localmente | No | Elegi un diseño serverless porque veo todo el proyecto como un proceso que se ejecuta bajo demanda ademas de ser stateless.   |

| Separar arquitectura por capas | SI | Separar por capas facilita mantenimiento, testeo y evolución del sistema sin acoplamiento. La IA en particular organizo los archivos en cada capa|

| Mantener clientes LLM específicos por proveedor (Gemini, OpenRouter) | No | Cada proveedor tiene contratos HTTP, payloads y formatos de respuesta distintos. Un cliente por proveedor evita condicionales complejos y reduce acoplamiento. |

| Dockerizar solo como entorno de ejecución local | Si | Ya que mi diseño era serverless, Docker no tenia mucho sentido en una lambda por lo que usarlo como medio simple para hacer pruebas locales quedaba como buen añadido|

| No usar tool calling / structured outputs nativos | No | Preferi portabilidad entre proveedores y control explícito del parsing y validación. El esquema queda forzado por prompt y validacion post llm.

| Uso de retries, fallback con multiples proveedores, versionado de prompt, Manejo de  throttling | No | Lo añadi como lo estandar que suelo añadir en proyectos con ia generativa, todos los llamados a un llm pueden fallar porque se supere una cuota, acaben creditos. Por lo que una logica de reintentos,fallback o espera soluciona muchos de esos problemas. 



|----------|-------------------|---------------|


### 5. Desafios Encontrados


Si bien no hubo bloqueos tecnicos por ser una solucion simple. El desafio quizas fue mas bien estructurar el codigo de forma clara con responsabilidades acotadas y de forma simple. Los agentes tienden a sobreingenierizar las soluciones o escribir codigo no tan mantenible.

### 6. Que haria diferente
Para el ejercicio planteado creo la solucion actual es suficiente asi que no cambiaria nada.

Si, en un contexto de produccion añadiria metricas de calidad de respuestas por un lado y separaria el proyecto en fases.
En una primera etapa reuniria metricas del uso y datos del dominio que al ser acotado
es perfecto para implementar en una segunda fase una solucion con NLP que es deterministico, rapido (en el orden de ms), y significativamente mas economico. 

La solucion con LLMS es mas trivial para una fase inicial al ser buena generalizando casos.
