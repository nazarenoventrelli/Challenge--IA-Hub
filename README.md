# Challenge IA Hub - Opcion C

## Descripcion del proyecto
Este proyecto resuelve la opcion C del challenge: convertir minutas/notas en texto libre a un JSON estructurado.

El flujo principal es:
1. Recibir texto desde CLI, archivo o carpeta.
2. Enviar una instruccion estricta al LLM.
3. Parsear y validar la respuesta con esquema Pydantic.
4. Devolver `input_original`, `output_estructurado` y `warnings`.

## Ejecucion

 docker compose up --build

## Configuracion opcional
- `.env`: solo credenciales (`GROQ_KEY`, `GOOGLE_CLOUD_KEY`, `OPEN_ROUTER_KEY`). (incluido en zip)
- `config.json`: proveedor/modelo principal y fallback, `timeout_segundos`, `intentos_por_proveedor`, `backoff_inicial_segundos`, `tiempo_maximo_total_segundos`, `log_level`.

## Archivos de prueba incluidos
- `inputs/input 1.txt`: caso ideal
- `inputs/input 2.txt`: caso ambiguo/incompleto
- `inputs/input 3.txt`: caso ruidoso/contradictorio
- `outputs.json`: resultados de ejemplo para esos 3 inputs


