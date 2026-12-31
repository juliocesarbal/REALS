# Estado general

**Organización local · 31 de diciembre de 2026 UTC.** Cinco líneas tienen motor y tres conservan guías de diseño. Telegram confirmó las cuatro revisiones nuevas y las cuatro copias de opinión. Las respuestas se consultan por versión. Los materiales de Roblox IA se mantienen separados.

| Línea | Próxima decisión cuando se retome |
|---|---|
| [Historias IA](agentes/historias-ia/PENDIENTES.md) | Revisar si se reconoce la finta de Nico en *El tercer golpe*. V1 de 41,6 s. |
| [Minecraft IA](agentes/minecraft-ia/PENDIENTES.md) | Evaluar el rescate y el regreso del zorro en *El último farol*. V1 de 43,4 s. |
| [Anime Tech IA](agentes/anime-tech-ia/PENDIENTES.md) | Comprobar si se entiende qué pasó con los bigotes de Michi en *¿Dónde quedó mi dibujo?*. V1 de 44,1 s. |
| [ASCII IA](agentes/ascii-ia/PENDIENTES.md) | Evaluar el paso de vinilo a lirios y el reinicio musical de *Flor de señal*. V1 de 20 s. |
| [Roblox IA](agentes/roblox-ia/PENDIENTES.md) | Telegram confirmó en ambos chats la V1, la [V2 con la manicura corregida](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md#v2--la-mano-de-sheyla) y la [V3 con las salteñas y el pelo negro de Julio](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md#v3--las-salteñas-y-el-pelo-de-julio). Consultar las respuestas por versión. El piloto V4 y las tareas de investigación se conservan por separado. |
| [8 bits IA](agentes/8-bits-ia/PENDIENTES.md) | Elegir una dirección visual y evaluar la primera prueba de sprites. |
| [Salud IA](agentes/salud-ia/PENDIENTES.md) | Definir el tema y el procedimiento de verificación de afirmaciones y de privacidad. |
| [Video generativo IA](agentes/generativo-ia/PENDIENTES.md) | Elegir el tipo de pieza y evaluar la continuidad y el coste de una muestra. |

## Común al equipo

La [arquitectura](ARQUITECTURA.md) y la [entrega compartida por Telegram](envios/telegram/README.md) están integradas. Los cuatro pilotos usan [producción local por versión](guias/flujo.md#producción-local-por-versión) y se entregaron con `finalizar` tras revisar las copias móviles. El editor conversacional de correcciones sigue asociado a Roblox IA.

- **Repositorio.** Julio hará manualmente la primera publicación privada. La [guía de colaboración](guias/repositorio.md) explica la separación de carpetas, cómo añadir una línea y qué comprobar antes de publicar.
- **Bot.** Mantener separadas aprobación y opinión. El [iniciador de Windows](envios/telegram/iniciar.cmd) se comprobó en simulación desde la raíz y otras cuatro carpetas. Usarlo solo cuando el receptor esté apagado. Queda recomendada la [rotación del token compartido previamente](guias/bot.md#datos-privados-y-rotación) mediante la terminal local, sin introducirlo en los archivos del proyecto.
- **[Correcciones por Telegram](guias/correcciones.md).** Se activó `atender --asistente` en el receptor local. El asistente admite cambios en toda la revisión y en planos o cuadros concretos. Dos pedidos de aspecto sobre la V2 pasaron juntos por Codex y se entregaron como V3. La copia móvil se comprime y la subida admite recuperación sobre el mismo mensaje. Para guion o voz se usa el MCP de ElevenLabs en Codex. Se verificó la lectura de una toma existente y sigue pendiente una corrección hablada real.
- **Operación futura.** La publicación automática y el VPS siguen en pausa. La [guía preliminar del servidor para Roblox](agentes/roblox-ia/guias/vps.md) parte de hardware supuesto.

No hay tareas de contenido programadas. [Volver al índice](README.md).
