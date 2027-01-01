# Un reel por vez

[Volver al agente](../README.md) · [Qué aprendemos de las fichas](../investigacion/metodo/README.md) · [Perfil editable](../ops/serie.json) · [Instalación y recuperación](../ops/README.md)

El proceso permanente es [Python](../orquestar.py). Cada 60 s lee la bandeja local de Telegram y verifica si hay capacidad. **Si hay tres pendientes, espera sin abrir Codex, ElevenLabs, Chromium ni FFmpeg para un episodio nuevo.** En espera ocupa un lugar. La aprobación y la denegación liberan uno. También cuentan las revisiones manuales de Minecraft IA del mismo titular.

El mismo guionista escribe [textos por red](../reals/lotes/textos_redes.py) dentro de su respuesta y el comprobador revisa las tres versiones. Si se activó [Postiz](../../../envios/postiz/README.md), el titular ve los textos, la mezcla y las cuentas antes de aprobar. El receptor publica el máster por versión, con música en los tres destinos, al recibir esa aprobación. Se conservan las revisiones privadas anteriores.

## Reparto de trabajo

Una sesión independiente de [GPT‑6.2 Sol](https://developers.openai.com/api/docs/guides/model-selection) por función, con esfuerzo `medium`. Las ejecuta Python en serie mediante [Codex CLI](https://learn.chatgpt.com/docs/non-interactive-mode). Cada sesión recibe un encargo corto, devuelve datos validados y termina. No puede lanzar otros agentes, comandos, búsquedas ni envíos. La revisión visual necesita un modelo con entrada de imagen.

| Etapa | Trabajo | Condición para avanzar |
|---|---|---|
| Python | Reserva un número y tres referencias del [catálogo](../investigacion/roblox/fichas/README.md). | Un lugar libre, estado íntegro, margen de CPU, memoria y disco. |
| 1 · Conceptos | Propone tres ideas breves con conflictos distintos usando las lecciones elegidas. | Python elige una combinación válida y favorece cruces poco usados. Solo se desarrolla una. |
| 2 · Reparto y arte | Define dos modelos, objeto, tema y ambiente. | Nombres y diseños nuevos, siluetas distintas. Un reintento. |
| 3 · Guion y cámara | Escribe ocho escenas con un narrador, elige los planos de apertura y retorno, declara la regla y el giro. | Se validan acciones, posesión, lugares, originalidad, duración estimada y caracteres. |
| 4 · Comprobador | Lee el guion, la prueba de las fichas y los últimos relatos. | Debe aprobar apertura, reparto, aprendizaje, variedad, continuidad y desenlace. Puede devolver una corrección antes de encargar la voz. |
| Python | Recupera o pide una narración, alinea palabras, anima y exporta. | Una toma por texto. Una transcripción si faltan marcas fiables. El fondo habitual es *Numbers* instrumental, el de Farol. |
| 5 · Revisión visual | Contrasta muestras de la copia móvil con la acción prevista y las mediciones. | Puede cambiar el encuadre de hasta dos escenas una sola vez. La nueva versión requiere otro dictamen. |
| Python y Telegram | Contrasta dictamen, mediciones y huellas. Envía únicamente `telegram.mp4` con los botones de revisión. | Solo con dictamen listo y canal confirmado. El titular decide. |

En el caso normal hay **cinco consultas de modelo**. El límite de nueve cubre un segundo reparto, una segunda escritura con su comprobación y un segundo análisis visual. Se reserva cada consulta antes de ejecutarla en `consumo.json`. Los tokens que informa Codex y los créditos que informa ElevenLabs son mediciones distintas. Mantener un agente conversando durante la espera añadiría consumo innecesario.

## Rotación narrativa y visual

- [Ideas](../reals/lotes/conceptos.py). Seis mundos y ocho dinámicas. Un torneo medieval puede depender de un escudo, una expedición futurista puede seguir huellas sin poderes. La dinámica reaparece con otra función en la escena 5, 6 o 7. Cambia el momento entre episodios.
- [Suspenso de identidad y reconocimiento](../investigacion/suspenso.md). Si está disponible, una propuesta explora la ventaja del espectador sobre un personaje o un gesto que lo delata. Descansan tres historias entre ambas pautas y seis antes de repetir la misma. El revisor debe reconocer la señal, el cambio y la consecuencia. No se exige una pregunta final.
- **Ventanas mínimas**. Descansan tres episodios la mecánica, el conflicto y el tema. Descansan dos el mundo, el ambiente, la forma de abrir y la resolución. Cambian el objeto y el lugar inicial respecto del último reel. Se bloquean recorridos de acciones repetidos entre los seis últimos y las primeras tres palabras de las doce últimas aperturas.
- [Reparto](../reals/lotes/editorial.py). Se excluyen los nombres y las combinaciones de silueta, atuendo, detalle y paleta ya usados. Cambiar solo el tono de piel o el nombre no alcanza. No se repiten las dos siluetas del episodio anterior. Se descartan las mismas tres características principales en los seis últimos. Si faltan diseños, se amplía el catálogo.
- **Gancho integrado**. Pregunta, alerta, consecuencia, plazo, diálogo o negación. De tres a cinco palabras. La voz empieza dentro de 0,5 s. La señal se encuadra desde el comienzo, con una muestra a los 0,8 s. El impacto llega entre 0,65 y 2,15 s y la frase se completa en 3 s. En una carrera o un rastro, explicá con la acción por qué importa esa meta o esa pisada. La toma admite un ajuste local de hasta 15 % sin superar 1,25×. Si el resultado no entra, se conserva para revisión.
- **Control**. A los 0, 0,8, 1,8 y 2,8 s, en las ocho escenas, alrededor del traspaso o al final y al reaparecer la pista. FFmpeg recorre el MP4 para detectar negros, congelados y silencios largos. Se comprueban niveles, audio común entre móvil y máster, 120 s y 3.600 cuadros. Para declarar listo, el revisor describe qué se ve antes de un segundo y qué cambia al volver la pista. Julio conserva la revisión final.

## Música y archivos finales

- **`numbers-farol`** selecciona la copia privada de *Numbers* instrumental de TEMPOREX aportada por Julio. Se verifican su huella y 120 s disponibles. Se adopta el corte y el nivel de Farol V3, con factor 0,80 una sola vez. Para esta pista o una de biblioteca, `final.mp4` conserva las voces y efectos para TikTok y `final_musica.mp4` incluye la mezcla completa para otras redes.
- **`elevenlabs-…`** identifica una pista generada y archivada con [su declaración y huella](../recursos/README.md#fondos-de-la-serie). **`original-cielo`** usa la composición de Sound del episodio de Año Nuevo. Para ambas procedencias propias queda un único `final.mp4` con música para todas las redes. Se omiten el MP3 suelto y el MP4 sin música. El uso de ElevenLabs para la voz por sí solo no cambia la modalidad.
- En todos los casos se conserva un máster local y se envía solo un MP4 móvil a revisión. La [selección del final](../../../guias/flujo.md#revisión-privada) se actualiza al confirmar entregas y decisiones. Las ediciones ya cerradas conservan sus controles. La clasificación del fondo es operativa y la publicación se decide por separado.

## Qué aprende el episodio siguiente

Respondé al MP4 en Telegram con `/nota El giro se entiende, pero acercá la mano antes de que suelte la campana`. La nota queda asociada a esa revisión en la base privada, sin respuesta pública ni cambio de decisión. Se consideran las últimas tres devoluciones útiles entre seis revisiones, hasta 500 caracteres de la última nota de cada una, y las observaciones de los últimos tres controles de producción. Una denegación sola no explica el motivo. Las notas son datos editoriales y llegan a los agentes de Codex. Evitá información privada.

El histórico de `resultados/lotes/` conserva las fichas aprobadas por el control editorial, incluidas las que luego deniegue el titular. En cada número quedan `referencias.json`, `concepto.json`, `reparto.json`, los borradores y dictámenes, el uso y `revision.md`. Los editables viven en `produccion/lote-…/` y los medios en `resultados/lote-…/vNN/`. Ninguno de estos datos de operación entra en Git.

El [formato de El último farol](aventura-v2.md) y [sus controles de edición](retoques.md) se conservan para las versiones previas.
