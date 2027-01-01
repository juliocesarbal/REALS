# Estado general

**Organización local · 1 de enero de 2027 UTC.** Cinco líneas tienen motor y tres conservan guías de diseño. Telegram confirmó las [cinco piezas de 120 s](guias/revision.html) y sus cinco copias de opinión. Los cuatro pilotos previos siguen disponibles. Se comprobó el botón **↩️ Responder** en los doce originales editables, incluidos los dos de Roblox. La [V3 de boxeo](guias/revision.html#el-tercer-golpe) conserva su revisión propia. Las decisiones se consultan por versión.

| Línea | Próxima decisión cuando se retome |
|---|---|
| [Historias IA](agentes/historias-ia/PENDIENTES.md) | *La última curva* V1 quedó aprobada. Se entregó *El tercer golpe* V3 con la Radio Edit. Consultar las decisiones de cada mezcla por separado. Hay guiones de boxeo y alta montaña. |
| [Minecraft IA](agentes/minecraft-ia/PENDIENTES.md) | Prioridad actual. Revisar *El cielo a sus pies* y medir un [piloto de la serie en el VPS](agentes/minecraft-ia/ops/README.md) después del traspaso autorizado. |
| [Anime Tech IA](agentes/anime-tech-ia/PENDIENTES.md) | Comprobar si se entiende qué pasó con los bigotes de Michi en *¿Dónde quedó mi dibujo?* V2. |
| [ASCII IA](agentes/ascii-ia/PENDIENTES.md) | *El tren de la lluvia* V1 quedó en espera. Mantener separada la revisión de *Flor de señal*. |
| [Roblox IA](agentes/roblox-ia/PENDIENTES.md) | Telegram confirmó en ambos chats la V1, la [V2 con la manicura corregida](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md#v2--la-mano-de-sheyla) y la [V3 con las salteñas y el pelo negro de Julio](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md#v3--las-salteñas-y-el-pelo-de-julio). Consultar las respuestas por versión. El piloto V4 y las tareas de investigación se conservan por separado. |
| [8 bits IA](agentes/8-bits-ia/PENDIENTES.md) | Elegir una dirección visual y evaluar la primera prueba de sprites. |
| [Salud IA](agentes/salud-ia/PENDIENTES.md) | Definir el tema y el procedimiento de verificación de afirmaciones y de privacidad. |
| [Video generativo IA](agentes/generativo-ia/PENDIENTES.md) | Elegir el tipo de pieza y evaluar la continuidad y el coste de una muestra. |

## Común al equipo

- **[Fondos de las cinco líneas](guias/musica.md).** Se instalaron y verificaron nueve grabaciones privadas distintas de diez MP3 aportados. Las mezclas nuevas con locución usan el 80 % del nivel musical anterior. Las aperturas ASCII analizan su pista principal. Solo se envió la V3 de boxeo, con acuses del titular y de la copia de opinión.
- **Control de la biblioteca.** Pasaron 537 pruebas entre la raíz y las cinco líneas. Se reprodujo la V3 a partir de la V2 y se verificaron la imagen y el audio de las pruebas locales de MTB, Minecraft y Anime Tech. El [visor](guias/revision.html) permite comparar las cuatro mezclas sin perder la posición del episodio.

La [arquitectura](ARQUITECTURA.md) y la [entrega compartida por Telegram](envios/telegram/README.md) están integradas. Las cuatro líneas nuevas usan [producción local por versión](guias/flujo.md#producción-local-por-versión). El [estudio por canal](guias/referencias.md) separa los créditos comprobados de las elecciones del montaje. El editor conversacional ya admite las cinco líneas activas. Los tres diseños que aún carecen de videos y motor quedan fuera del registro.

- **Repositorio.** Julio hará manualmente la primera publicación privada. La [guía de colaboración](guias/repositorio.md) explica la separación de carpetas, cómo añadir una línea y qué comprobar antes de publicar.
- **Bot.** Mantener separadas aprobación y opinión. El [iniciador de Windows](envios/telegram/iniciar.cmd) se comprobó en simulación desde la raíz y otras cuatro carpetas. Usarlo solo cuando el receptor esté apagado. Queda recomendada la [rotación del token compartido previamente](guias/bot.md#datos-privados-y-rotación) mediante la terminal local. El [traspaso manual](agentes/minecraft-ia/ops/README.md#exportación-manual-desde-la-pc) lee solo las claves de Telegram del archivo privado ignorado por Git.
- **[Correcciones por Telegram](guias/correcciones.md).** Se activó `atender --asistente` en el receptor local. El asistente admite cambios en toda la revisión y en planos o cuadros concretos. En Roblox, dos pedidos de aspecto sobre la V2 pasaron juntos por Codex y se entregaron como V3. Las otras cuatro líneas admiten cambios literales de volumen, materiales y subtítulos según la pieza. Se probaron dos pedidos consecutivos por cada uno de los nueve videos en una base aislada. La copia móvil se comprime y la subida admite recuperación sobre el mismo mensaje. Para guion o voz se usa el MCP de ElevenLabs en Codex. Se verificó la lectura de una toma existente y sigue pendiente una corrección hablada real.
- **Controles del 31 de diciembre.** Los 20 subagentes se distribuyeron en cuatro equipos de cinco. La prueba de conversación y entrega usó una base temporal para cada edición y cubrió los nueve originales nuevos y sus revisiones sucesivas. Se ejecutó una edición local completa por original. En los cinco retoques visuales de las piezas largas se conservó el audio AAC exacto. Las [comparaciones del visor](guias/revision.html) muestran el mismo fotograma antes y después. Se validaron los 14 MP4 largos, las nueve rutas de entrega desde dos directorios y 524 pruebas. El receptor local quedó activo con `--asistente` y `/ayuda` por versión.
- **Operación futura.** Queda por validar la conexión de Postiz en el VPS y el primer envío aprobado de Minecraft IA. Las demás líneas conservan la revisión privada. La [guía preliminar del servidor para Roblox](agentes/roblox-ia/guias/vps.md) parte de hardware supuesto.

No hay tareas de contenido programadas. [Volver al índice](README.md).
