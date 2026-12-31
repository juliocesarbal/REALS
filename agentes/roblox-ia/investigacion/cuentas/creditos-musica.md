# Créditos de audio de Gelo Roblox y CusterBloxy

> Después del análisis de créditos, Julio eligió y aportó el MP3 para [la V4](../../produccion/musica/numbers-v4.md). No se certificó que los dos TikToks usen la misma edición.

Consulta del 31 de diciembre de 2026. Las fechas y horas se expresan en UTC.

**Los dos TikToks atribuyen el sonido a la cuenta que publicó cada video.** Los metadatos consultados no identifican una canción, un compositor, un intérprete ni una biblioteca de música de fondo. Los identificadores corresponden a dos sonidos distintos de TikTok. Por sí solos tampoco permiten determinar si ambos videos usan la misma música.

| Publicación y fecha | Cuenta de TikTok e ID | Etiqueta y autor del sonido en TikTok | ID de sonido y duración |
| --- | --- | --- | --- |
| [Soy un pedo… y nadie dice que es mi papá](https://www.tiktok.com/@gelo2mc1/video/7725147549019032854) · 31 dic., 00:30:00 | [@gelo2mc1](https://www.tiktok.com/@gelo2mc1) · `7694846665253028886` | «sonido original - Gelo Roblox» · Gelo Roblox | `7725147611405110038` · 98,586 s |
| [No le veas la cara, parte 1](https://www.tiktok.com/@custerbloxy/video/7710568165973036321) · 21 nov., 10:22:36 | [@custerbloxy](https://www.tiktok.com/@custerbloxy) · `7709129807799862304` | «sonido original» · CusterBloxy | `7710568222814210849` · 60,891 s |

## Coincidencias en YouTube

**Gelo.** El [Short de SoyGelo](https://www.youtube.com/shorts/yFOOmqSWgPk) tiene el mismo título y dura 99 s. Se publicó el 31 de diciembre a las 00:30:16, apenas 16 segundos después del TikTok. Su descripción enlaza a `tiktok.com/@gelo2mc1` bajo la etiqueta «Instagram» y a `@geloshorts` bajo «TikTok». La coincidencia de título, duración, hora y enlace respalda que se trata de la misma historia. YouTube muestra «Sonido original». La descripción del [canal @Gelo2MC](https://www.youtube.com/@Gelo2MC/shorts) menciona que el equipo de animación trabaja en Blender y cuida la edición de sonido, sin identificar una pieza o un músico para este video.

**Custer.** La [cuenta solicitada](https://www.tiktok.com/@custerbloxy) y [@custerrbloxy](https://www.tiktok.com/@custerrbloxy) tienen la misma biografía, pero la segunda se presenta como CusterKBloxy y tiene el ID `7708939032290100226`. El [canal de YouTube @Custer-Bloxy](https://www.youtube.com/@Custer-Bloxy) menciona en su descripción al TikTok Custerbloxy. No encontré un enlace recíproco que permitiera verificar la titularidad del canal. Dos Shorts relacionados por el título aportan pistas sobre la historia, sin acreditar la música ni demostrar que sean publicaciones de la cuenta solicitada.

| Short de YouTube | Fecha y duración | Qué se pudo comprobar |
| --- | --- | --- |
| [No le veas la cara, de @CusterkBloxy](https://www.youtube.com/shorts/zXaXU1U5W98) | 16 nov. · 121 s | Anterior al TikTok. Coincide el título principal, sin «parte 1». YouTube indica «Sonido original» y la descripción está vacía. |
| [No le veas la cara parte 1, de @soy_mqnny](https://www.youtube.com/shorts/ic0MUeYgyAI) | 29 dic. · 61 s | Posterior al TikTok. Coinciden el texto y los cinco hashtags. YouTube indica «Sonido original» y la descripción está vacía. |

## Cómo se verificó

En el HTML público de cada TikTok se consultó `webapp.video-detail.itemInfo.itemStruct`. En ambos casos, `music.original` vale `true`, `music.tt2dsp.tt_to_dsp_song_infos` está vacío y no aparecen los campos `matchedSong` ni `matchedPGCSound`. Los ID de cuenta y de sonido coinciden con las fichas de TikWM de [Gelo](https://www.tikwm.com/api/?url=7725147549019032854) y [Custer](https://www.tikwm.com/api/?url=7710568165973036321). En los tres Shorts se comprobó la etiqueta de YouTube en `soundAttributionTitle.content` y la descripción pública.

## Qué dicen los comentarios

Se buscaron intervenciones de cada cuenta por ID y nombre de usuario, además de menciones a música, canciones, instrumentos y créditos. Se distinguieron comentarios principales de respuestas y se eliminaron repeticiones por ID. Los contadores públicos cambiaron durante la consulta. Las páginas accesibles terminaban antes de alcanzar esos totales.

**Gelo.** Se recuperaron **114 entradas únicas de las 126** que marcaba el contador, 106 de ellas con texto. No apareció una respuesta del creador. La consulta de TikWM devolvió 88 comentarios principales distintos en tres páginas ([primera](https://www.tikwm.com/api/comment/list?url=7725147549019032854&count=50&cursor=0), [segunda](https://www.tikwm.com/api/comment/list?url=7725147549019032854&count=50&cursor=50) y [última](https://www.tikwm.com/api/comment/list?url=7725147549019032854&count=50&cursor=100)). La [paginación de 20 en 20](https://www.tikwm.com/api/comment/list?url=7725147549019032854&count=20&cursor=0) aportó otros tres. Los cuatro hilos disponibles sumaron 23 respuestas, entre ellas las [12 del hilo más extenso](https://www.tikwm.com/api/comment/reply?video_id=7725147549019032854&comment_id=7725268343607182102&count=50&cursor=0).

Dos espectadores escribieron «soy un pedo funk» y «En este pueblo funk». Ninguno indicó qué canción se oye ni quién la hizo. La segunda expresión ya aparecía el 17 de diciembre en comentarios de [otro video de Gelo](https://www.tikwm.com/video/7719996438977056022.html). Son menciones sin verificar.

**Custer.** Se revisaron ocho páginas de TikWM, desde la [primera](https://www.tikwm.com/api/comment/list?url=7710568165973036321&count=50&cursor=0) hasta la [última disponible](https://www.tikwm.com/api/comment/list?url=7710568165973036321&count=50&cursor=350), y los 53 hilos con respuestas. Se encontraron 347 comentarios principales únicos y 318 respuestas únicas. De esas 665 entradas, 563 tenían texto. El contador llegó a 1.453, de modo que la revisión es parcial. No se encontró una intervención de la cuenta. En el [hilo que pedía dar crédito a Gelo](https://www.tikwm.com/api/comment/reply?video_id=7710568165973036321&comment_id=7710734669351830273&count=50&cursor=0) los espectadores discutían las frases y el formato de las historias. Ninguno identificó la música.

**YouTube.** En las páginas móviles públicas se pudo revisar una vista previa de comentario en el [Short de SoyGelo](https://m.youtube.com/watch?v=yFOOmqSWgPk) y otra en el [de Custerk Blox](https://m.youtube.com/watch?v=zXaXU1U5W98). Una hablaba del fin de año y otra de la relación entre personajes. El [Short de @soy_mqnny](https://m.youtube.com/watch?v=ic0MUeYgyAI) no mostró ninguno. El HTML consultado no incluía los hilos completos.

La revisión se limitó a texto público. No se descargó ni reprodujo el material audiovisual. La etiqueta «sonido original» no acredita por sí sola la autoría de la música ni un permiso para reutilizarla.
