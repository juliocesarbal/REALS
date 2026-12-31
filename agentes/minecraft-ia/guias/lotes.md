# Diez aventuras al día

[Dirección editorial](../produccion/lotes/prompt.md) · [Catálogo de Roblox](../investigacion/roblox/fichas/README.md) · [Cron del VPS](../ops/crontab.example)

| Turno en la zona del VPS | Aventuras de dos minutos |
|---|---:|
| 08:00 · Mañana | 3 |
| 12:00 · Mediodía | 3 |
| 18:00 · Tarde | 4 |

El comando guarda los guiones, consulta ElevenLabs para cada narración y usa el render local de Three.js. La pista predeterminada para revisión privada es *Still D.R.E. (Instrumental)*, aportada por Julio. Cada montaje valida cuadros, audio y huella y guarda el máster, la copia móvil, la versión limpia y las pistas separadas.

## Qué lee cada turno

1. El [prompt editorial](../produccion/lotes/prompt.md) y las observaciones guardadas por los últimos tres turnos. Los comentarios de Julio pueden quedar en `produccion/lotes/comentarios.local.md`. Se aplican al turno siguiente.
2. Una muestra de las 184 fichas importadas de Roblox. El turno prioriza referencias sin usar y cada guion anota su fuente. El modelo busca una técnica narrativa que pueda aplicar a una historia nueva.
3. El estado del turno. Si cron activa dos ejecuciones simultáneas en el mismo equipo, el segundo proceso detecta el bloqueo. Volver a ejecutar la misma fecha y turno conserva sus ideas y reutiliza las voces confirmadas.

## Cómo se revisa

Python verifica el guion, la continuidad del objeto, las pistas, la resolución y los 3.600 cuadros. GPT‑6.2 Sol redacta el lote. GPT‑6 Luna revisa una hoja de ocho fotogramas por episodio y las mediciones de audio. El revisor puede indicar un encuadre abierto, medio o de detalle en hasta dos escenas. Python genera una segunda versión con esas indicaciones y la devuelve al revisor en otra hoja. Los problemas restantes aparecen como «Revisar» en el informe del turno.

El primer pedido de ideas incluye las referencias del turno y el prompt breve. Si una ficha no pasa los controles, se vuelven a pedir solo las faltantes con un máximo de tres consultas en total. La revisión usa una consulta para toda la tanda. Solo los episodios reencuadrados entran en una segunda consulta visual. La voz confirmada se reutiliza en ambas versiones.

Cada turno deja `revision.md`, `revision.json`, las hojas de fotogramas y el uso de tokens informado por Codex bajo `resultados/lotes/AAAA-MM-DD-turno/`. Las observaciones se leen como datos editoriales en los turnos siguientes. El registro de voz anota caracteres y detecta solicitudes sin confirmar. Para recuperar una toma así, contrastá primero el historial del MCP.

## Preparar el VPS

En el usuario de producción instalá Python, las dependencias de [Minecraft IA](../requirements.txt), Node con `npm ci` en la carpeta del agente y Chromium o Chrome compatible con WebGL 2. Usá el mismo usuario para autenticar Codex CLI y el MCP de ElevenLabs. Restaurá desde el equipo el perfil privado del narrador Brian CM y el MP3 privado de la biblioteca. El [inventario](../../../guias/musica.md) documenta cómo instalar las copias de música.

Desde la raíz, usá el Python elegido para ese equipo.

```sh
.venv/bin/python -B agentes/minecraft-ia/lote.py --comprobar
.venv/bin/python -B agentes/minecraft-ia/lote.py --turno piloto --cantidad 1
```

El primer comando comprueba archivos, modelos y autenticación. El piloto produce un episodio real e informa su tiempo. El render depende del navegador y de la GPU del servidor. Medí el piloto en el VPS antes de activar cron. El intervalo más corto tiene cuatro horas para tres episodios. El turno de la tarde dispone de catorce horas hasta la mañana siguiente.

Instalá las tres líneas del [crontab de ejemplo](../ops/crontab.example) para el usuario autenticado. Adaptá la ruta, la zona horaria y el Python si se instaló en otro entorno. Conservá las demás tareas del usuario. Cada corrida deja sus resultados listos para revisar y la publicación se decide fuera del lote.

Referencias de operación. [Codex CLI](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [Formato de crontab](https://man7.org/linux/man-pages/man5/crontab.5.html)
