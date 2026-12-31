# TikTok · «La última letra»

> **Fase aplazada.** La [mezcla privada V4](../../produccion/musica/numbers-v4.md) ya se entregó a los dos chats. Esta guía se refiere a la base limpia para una posible edición futura. No hay publicación activada.

**Recomendación para Julio** · Abrí [V4 con voz y efectos](../../resultados/La-ultima-letra-V4.mp4) en el editor de TikTok y elegí la música desde la cuenta que va a publicar en Bolivia. El video dura 59,63 s. La [ficha de entrega](../../produccion/la-ultima-letra/entrega-v4.json) prevé entretenimiento orgánico sin campaña contratada. La copia con música se entregó por Telegram. No se publicó en TikTok.

**Qué está confirmado** · El [sencillo «Numbers» de TEMPOREX](https://music.apple.com/us/album/numbers-single/1734345798) figura en el catálogo de Apple Music desde el 16 de mayo de 2017. La referencia del episodio repite la introducción instrumental. La ficha del sencillo no acredita que TikTok ofrezca esa edición, que permita usarla en Bolivia o que cubra una campaña. La consulta pública del 31 de diciembre de 2026 UTC no permitió verificar esos puntos.

## Comprobación en el teléfono

1. Comprobá el perfil activo. Tocá **+ → Cargar** y elegí `La-ultima-letra-V4.mp4`. Si una aplicación autorizada ya lo envió a tu bandeja, abrí la notificación de TikTok para editarlo y evitá duplicar la carga.
2. Tocá **Agregar sonido** y buscá `Numbers TEMPOREX`. Revisá artista, edición, duración permitida y usos disponibles en esa cuenta. Si solo aparece «sonido original» de otro usuario, una versión con voz o una remezcla, dejá pendiente la elección. Un título parecido no identifica el fragmento pedido.
3. Si encontrás la edición habilitada, mantené el audio original y bajá la música añadida hasta entender la primera frase. Si el editor permite ajustar por tramos, dejá el fondo en silencio de **37,31 a 40,975 s**. Tienen que distinguirse dos golpes y tres de respuesta. Comprobá también la pregunta de Lía en 47,55–48,91 s y la última palabra al cierre. Si el control es global, priorizá los golpes y la voz durante todo el video. Respetá el tramo ofrecido sin acortar la historia.
4. Revisá el texto de la [ficha](../../produccion/la-ultima-letra/entrega-v4.json), la audiencia, la privacidad y las declaraciones. Como el episodio usa [voces sintéticas](../../produccion/la-ultima-letra/locucion.json), activá **Contenido generado por IA**. [TikTok exige identificar el audio realista generado por IA](https://newsroom.tiktok.com/tiktok-nuevas-etiquetas-contenido-inteligencia-artificial-ia?lang=es-419), incluso si la imagen es animada.
5. Antes de confirmar, anotá la cuenta, el país, la fecha, el título y el artista visibles, la versión, el enlace o identificador del sonido, la duración y el uso permitido. Si falta la edición o el permiso, conservá V4 y dejá la publicación pendiente. Para otra red, repetí la comprobación en su catálogo.

## Qué biblioteca corresponde

| Situación | Dónde comprobar la música |
|---|---|
| Cuenta personal y relato sin promoción | El [selector de la cuenta personal](https://ads.tiktok.com/resources/help/article/how-to-use-the-commercial-music-library?lang=es-419) muestra los sonidos disponibles. También permite elegir **Sonidos → Sonidos comerciales**. |
| Cuenta de empresa | Al agregar sonido, TikTok muestra la [Biblioteca de música comercial](https://ads.tiktok.com/resources/help/article/commercial-music-library?lang=es) (CML). Esto también se aplica a publicaciones orgánicas de la empresa. |
| Promoción de marca propia, patrocinio o anuncio | Activá el [aviso de contenido comercial](https://ads.tiktok.com/resources/help/article/how-to-turn-on-the-commercial-content-disclosure-setting-in-tiktok?lang=es-419) según corresponda. Verificá en la [CML](https://ads.tiktok.com/business/creativecenter/music/pc/en) la región de difusión, el emplazamiento y la duración. Fuera de la CML hacen falta permisos suficientes para ese uso. Volvé a comprobarlos antes de promocionar un video ya publicado. |

**Monetización** · Con 59,63 s este episodio queda por debajo del mínimo de duración de [Creator Rewards](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en). Ese programa también exige una cuenta personal elegible en una región habilitada. No se verificó su disponibilidad para esta cuenta boliviana. Elegir música en la app no garantiza ingresos.

## Qué puede hacer una integración

La [Content Posting API](https://developers.tiktok.com/docs/en/content-posting-api-overview) distingue dos rutas. Para este episodio conviene conservar la edición final en el teléfono. La carga manual funciona sin integrar una API. Las dos vías de [REALS](../../../../guias/redes.md#tiktok) siguen sin activar.

| Ruta | Qué permite | Límites y comprobación |
|---|---|---|
| [Upload Inbox](https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content) | Una app aprobada y autorizada con `video.upload` inicia [`POST /v2/post/publish/inbox/video/init/`](https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video) y transfiere el MP4. Esta llamada no adjunta música. Julio completa sonido, privacidad y publicación en TikTok. | Hasta 5 cargas pendientes por usuario en 24 h y 6 inicializaciones por minuto por token. `SEND_TO_USER_INBOX` significa que se envió el aviso. |
| [Direct Post](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post) | Con `video.publish` y Direct Post habilitado, la app consulta al [creador](https://developers.tiktok.com/docs/en/content-posting-api-reference-query-creator-info), verifica duración y opciones, muestra una vista previa y recoge elección de privacidad, declaración de música, promoción, IA y consentimiento expreso antes de [publicar](https://developers.tiktok.com/docs/en/content-sharing-guidelines). Usa `POST /v2/post/publish/video/init/` y `post_info.is_aigc` para la etiqueta de IA. | 6 inicializaciones por minuto por token. El tope por creador varía y ronda 15 publicaciones en 24 h, compartidas entre clientes de Direct Post. Hay además una cuota de creadores por cliente. |

**Música por Direct Post** · Con el permiso adicional de aplicación `discovery.cml.read` y un token de cliente, [Get Popular Tracks](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-popular-tracks) devuelve hasta 100 tendencias de la CML por región, género y período. Para Bolivia se puede consultar `country_code=BO` si el servicio admite esa combinación. Omitirlo consulta Estados Unidos. El límite es 50 solicitudes por minuto por clave de cliente. Un resultado vacío o la ausencia del título en esas tendencias no resuelven si está en el catálogo completo.

Cuando el usuario elige un fragmento válido de esa lista, el servicio pasa su [`song_clip_id` en `post_info.music_sound_info.music_sound_id`](https://developers.tiktok.com/docs/en/content-posting-api-add-music) con el token del usuario. La referencia no documenta búsqueda libre en la biblioteca general, control de volumen ni fundidos por tramo. No se puede prometer «Numbers» ni la pausa de los golpes por esta vía.

**Límite para una herramienta privada** · Las [reglas de Direct Post](https://developers.tiktok.com/docs/en/content-sharing-guidelines) excluyen una utilidad dedicada solo a gestionar cuentas propias o del equipo. Sin auditoría, el cliente queda limitado a 5 usuarios por 24 h, cuentas privadas y visibilidad `SELF_ONLY`. Para publicar en público por esta vía habría que elegir un servicio auditado apto que cumpla el flujo de consentimiento.

**Seguimiento** · Conservá el `publish_id` y consultá el [estado del envío](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-video-status/) hasta 30 veces por minuto por token. `FAILED` incluye el motivo. `PUBLISH_COMPLETE` confirma que se publicó. Para acreditar visibilidad pública, comprobá el perfil y el identificador público tras la moderación.
