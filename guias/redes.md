# Entregar un episodio a cada red

> La serie de Minecraft IA puede publicar a través de [Postiz](../envios/postiz/README.md) tras la aprobación de una tarjeta explícita en [Telegram](bot.md). Las rutas directas descritas abajo son alternativas de diseño. La [guía de música por plataforma](../agentes/roblox-ia/guias/bibliotecas/README.md) detalla los límites de cada biblioteca y la selección en el teléfono.

**Guía de integración futura · fuentes oficiales consultadas el 31 de diciembre de 2026 UTC.** Las cuentas, sus permisos reales, cuotas disponibles y elegibilidad comercial aún requieren comprobación en cada servicio. Este documento no publica, programa, envía ni da de alta ninguna cuenta.

[Revisión por Telegram](telegram.md) · [Instagram](#instagram-reels) · [Facebook](#facebook-reels) · [YouTube](#youtube-shorts) · [TikTok](#tiktok) · [Prueba de salida](#prueba-de-salida)

## Qué se puede autorizar

La ficha de Telegram identifica cada archivo y cuenta con su título, visibilidad, declaración de IA y opciones de publicación. La habilitación operativa sigue siendo independiente por red. Si falta un permiso, falla solo esa entrega. Una cuenta distinta o un recorte nuevo requieren otra revisión.

| Destino | Cuenta y vía | Cuándo dar por terminada la entrega |
|---|---|---|
| Instagram | Profesional, Business o Creator. [API de Instagram](https://developers.facebook.com/documentation/instagram-platform/content-publishing) | ID del medio y comprobación del Reel en la cuenta seleccionada |
| Facebook | Página administrada. [Reels Publishing API](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) | Fase de publicación confirmada y Reel localizado en la Página |
| YouTube | Canal autorizado por OAuth. [YouTube Data API](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) | Video procesado y visibilidad comprobada. Comprobar también su clasificación como Short |
| TikTok A | [Borrador para completar en la app](https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content) | Distinguir el aviso en la bandeja de la publicación que realiza el creador |
| TikTok B | [Servicio con Direct Post apto y auditado](https://developers.tiktok.com/docs/en/content-sharing-guidelines) | El servicio ha obtenido consentimiento y confirma el resultado de publicación y la visibilidad solicitada |

**TikTok sigue sin ruta elegida.** Las dos alternativas se conservan para decidir después. El envío inicial deja ese destino deshabilitado. Una aprobación interna de Telegram por sí sola no cumple la experiencia que TikTok exige a una aplicación de Direct Post.

```mermaid
flowchart TD
    A[Revisión completa y vigente] --> B[Verificar archivo, cuenta, permiso y cuota]
    B --> C{¿Destino aprobado?}
    C -- Instagram --> D[Contenedor y carga]
    D --> E[FINISHED y media_publish]
    C -- Facebook --> F[Sesión y transferencia]
    F --> G[Finalizar y consultar publicación]
    C -- YouTube --> H[Subida reanudable y privacidad explícita]
    H --> I[Comprobar procesamiento y visibilidad]
    C -- TikTok --> J{¿Vía elegida?}
    J -- Pendiente --> K[Sin entrega]
    J -- Borrador --> L[Aviso en TikTok]
    L --> M[El creador completa la publicación]
    J -- Proveedor --> N[El creador revisa opciones y consiente]
    N --> O[El proveedor confirma el resultado]
    E --> P[Conciliar cada destino por separado]
    G --> P
    I --> P
    M --> P
    O --> P
    P --> Q[Guardar ID, URL, visibilidad y hora]
```

## Archivo de entrega común

Para la primera prueba, preparar una copia **MP4 vertical de 1080 × 1920, 30 fps constantes, H.264 progresivo 4:2:0, GOP cerrado de dos segundos, bitrate variable con tope de 20 Mb/s y AAC-LC estéreo de 128 kb/s a 48 kHz**. Colocar el índice `moov` al principio y evitar listas de edición `elst`. Es una decisión de compatibilidad, elegida al cruzar las especificaciones de [Instagram](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media), [Facebook](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) y [TikTok](https://developers.tiktok.com/docs/en/content-posting-api-media-requirements). Guardá el máster aparte. No se presupone que el render nativo ya cumpla todas estas propiedades.

| Red | Controles propios del canal de entrega |
|---|---|
| [Instagram Reels](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media) | MOV o MP4, 3 s a 15 min, 300 MB como máximo, 23 a 60 fps, hasta 1.920 píxeles horizontales, H.264 o HEVC hasta 25 Mb/s. AAC 128 kb/s, máximo 48 kHz. 9∶16 recomendado. |
| [Facebook Reels en Página](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) | 9∶16, desde 540 × 960, 24 a 60 fps fijos, de 3 a 90 s y GOP de 2 a 5 s. AAC-LC estéreo 48 kHz desde 128 kb/s. Al compartirlo como historia de Página el máximo baja a 60 s. |
| [YouTube Shorts](https://support.google.com/youtube/answer/15424877?hl=es) | Para las subidas actuales, relación cuadrada o vertical y hasta 3 min. Con más de un minuto y una reclamación activa de Content ID se bloquea el Short. |
| [TikTok](https://developers.tiktok.com/docs/en/content-posting-api-media-requirements) | Lados de 360 a 4.096 píxeles, 23 a 60 fps, hasta 4 GB. MP4 y H.264 recomendados. La transferencia admite hasta 10 min. La duración que se puede publicar depende del creador. |

La guía técnica de Meta es más reciente y restrictiva en tamaño que la [colección de ejemplo de Instagram](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api?entity=request-23987686-894be833-d0b6-4877-859e-c61ae6474d64), que aún expresa 1 GB. La [colección de Facebook](https://www.postman.com/meta/facebook/documentation/r56bjfd/facebook-api) muestra 4 a 60 s. Se prioriza la especificación del endpoint de la versión elegida. En esta consulta Meta mostraba v27.0. Conviene fijar la versión en la integración y revisar el [ciclo de versiones de Graph](https://developers.facebook.com/docs/graph-api/guides/versioning) antes de actualizarla.

**Duración editorial.** Una pieza de 59 s encaja por duración en las cuatro redes. Para evaluar [Creator Rewards de TikTok](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en) habría que diseñar otro episodio original que supere el minuto y verificar la elegibilidad real de cuenta y país. Para una prueba común, 65 a 85 s dejan margen bajo el límite de Facebook. Una historia de 100 s puede conservar su duración donde se admita y tener un montaje más breve para la Página. Cada montaje entra en la ficha de aprobación. La duración por sí sola no garantiza ingresos.

## Instagram Reels

### Elegir una sola familia de credenciales

Para una integración nueva, [Meta recomienda Unified Login](https://developers.facebook.com/documentation/instagram-platform/overview). Los tres caminos se diferencian en credenciales, permisos y host. Si también se quiere Facebook, hay que autorizar la Página por separado.

| Inicio de sesión | Permisos de publicación y credencial | Host del flujo |
|---|---|---|
| [Unified Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/permissions) | `instagram_basic` y `instagram_content_publish`. Token de usuario del sistema de integración empresarial. Puede funcionar sin Página vinculada. | `graph.facebook.com` |
| [Instagram Login](https://developers.facebook.com/documentation/instagram-platform/content-publishing) | `instagram_business_basic` y `instagram_business_content_publish`. Token del usuario de Instagram. | `graph.instagram.com` |
| [Facebook Login](https://developers.facebook.com/documentation/instagram-platform/content-publishing) | Cuenta profesional vinculada a una Página. Token de Página, `instagram_basic`, `instagram_content_publish` y `pages_read_engagement`. Para enumerar páginas, revisar `pages_show_list`. | `graph.facebook.com` |

Para cuentas propias o administradas, revisar los roles y el [acceso estándar de Instagram](https://developers.facebook.com/documentation/instagram-platform/overview). Para atender clientes ajenos sin esos roles, Meta pide acceso avanzado, revisión de la aplicación y verificación empresarial. Si el rol llega a través de Business Manager, las referencias [general de publicación](https://developers.facebook.com/documentation/instagram-platform/content-publishing) y [específica de creación](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media) difieren sobre la combinación de `ads_management` y `ads_read`. Verificá la exigencia para ese activo antes de pedir acceso a publicidad. Completar las autorizaciones de Página y la autenticación de dos factores si se exigen.

### Entrega paso a paso

1. Verificar que el ID profesional y el nombre coincidan con la ficha. Consultar [`GET /{ig_id}/content_publishing_limit`](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit). La [guía general](https://developers.facebook.com/documentation/instagram-platform/content-publishing) publica 100 entradas por ventana móvil de 24 h, mientras la referencia de cuota incluye una configuración de 50. Registrar `quota_usage` y, cuando el endpoint lo proporcione, `config.quota_total` y `quota_duration`. Respetar la respuesta efectiva y las restricciones de la cuenta. No codificar una cantidad universal.
2. Después de aprobar, [crear el contenedor](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media) mediante `POST /{ig_id}/media` con `media_type=REELS`, texto, opciones de portada y `share_to_feed` explícito. Verificar la opción `is_ai_generated` descrita abajo. La referencia admite hasta 2.200 caracteres en el pie, 30 hashtags y 20 menciones. Mantener la descripción breve y sin cuentas etiquetadas por accidente.
3. Si se usa `video_url`, Meta necesita leer el archivo desde sus servidores. Usar una URL HTTPS temporal de un único objeto, sin autenticación interactiva, con tiempo suficiente para la transferencia. Nunca exponer el directorio de producción. Para los flujos compatibles con subida reanudable, solicitar `upload_type=resumable` y usar la URI devuelta. [Transferencia y diferencias por inicio de sesión](https://developers.facebook.com/documentation/instagram-platform/content-publishing).
4. Guardar `creation_id`. [Consultar el estado](https://developers.facebook.com/documentation/instagram-platform/content-publishing) con `GET /{creation_id}?fields=status_code`. Si devuelve `IN_PROGRESS`, Meta recomienda una consulta por minuto durante un máximo de cinco minutos. Si sigue pendiente, apartar para conciliación. `ERROR` pide diagnóstico y `EXPIRED` exige revisar vigencia antes de sustituirlo. Cada contenedor caduca a las 24 h y se pueden crear hasta 400 por cuenta en una ventana móvil de 24 h. [Límites de creación](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media).
5. Solo en `FINISHED`, con aprobación aún válida y sin una publicación ya iniciada, llamar a `POST /{ig_id}/media_publish` con el `creation_id`. Guardar el ID del medio. Ante respuesta ambigua, consultar el contenedor. `PUBLISHED` indica que el medio se publicó. Verificar cuenta, enlace y `media_product_type`, ya que `media_type` puede devolver `VIDEO` para un Reel. [Publicación y comprobación](https://developers.facebook.com/documentation/instagram-platform/content-publishing).

## Facebook Reels

Este flujo requiere **una Página**, con visibilidad pública para los Reels publicados. Explicitar el alcance en Telegram. El token de Página se obtiene con Facebook Login de una persona con la tarea `CREATE_CONTENT`. Se requieren `pages_show_list`, `pages_read_engagement` y `pages_manage_posts`. [Requisitos de Reels para Páginas](https://developers.facebook.com/documentation/video-api/guides/reels-publishing).

1. Seleccionar la Página autorizada y comprobar su ID y tareas [en la lista de Páginas](https://www.postman.com/meta/facebook/http-request/23987686-4437f4e3-569e-4982-95ba-69a9c2452500). La cuota indicada es de 30 Reels mediante API en una ventana móvil de 24 h. [Inicio y límites](https://developers.facebook.com/documentation/video-api/guides/reels-publishing).
2. Iniciar `POST /{page_id}/video_reels` con `upload_phase=start`. Registrar `video_id` y guardar en privado la URL de carga devuelta. Transferir a esa URL el archivo binario con tamaño y desplazamiento, o una URL de archivo accesible mediante `file_url`. Si se interrumpe, consultar el desplazamiento del servidor antes de continuar. [Carga de un Reel](https://developers.facebook.com/documentation/video-api/guides/reels-publishing).
3. Comprobar `GET /{video_id}?fields=status`. Para publicar, enviar al mismo endpoint de Página `upload_phase=finish`, `video_id`, `video_state=PUBLISHED`, título, descripción y la declaración de IA de la ficha. La guía admite también `DRAFT` y `SCHEDULED` para operaciones expresamente elegidas. Nunca cambiar de borrador a público por un fallo. [Parámetros de publicación](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) y [ejemplo oficial de finalización](https://www.postman.com/meta/facebook/request/juhnm3q/4-publish-reel).
4. Consultar de nuevo el estado. Comprobar `publishing_phase.status=completed` y `publish_status=published` dentro de esa fase. Una carga aceptada aún necesita procesamiento. Contrastá el ID con `GET /{page_id}/video_reels` antes de informar éxito. [Fases y lista de publicaciones](https://developers.facebook.com/documentation/video-api/guides/reels-publishing).

## YouTube Shorts

**Seleccionar siempre la privacidad.** El [cambio del 2 de noviembre de 2026](https://developers.google.com/youtube/data/revision_history?hl=en) eliminó la antigua restricción general a privado por falta de auditoría del proyecto. Al omitir `status.privacyStatus`, el valor predeterminado puede ser público. Para cualquier prueba real autorizada, establecer `private` de forma explícita. Revisar también la configuración y las restricciones del canal. Una carga privada real sigue siendo una transferencia externa.

1. Crear un proyecto con YouTube Data API habilitada y [OAuth 2.0 del propietario del canal](https://developers.google.com/youtube/data/guides/authentication). Para un servidor que funciona sin sesión abierta, solicitar acceso sin conexión y guardar el token de renovación de forma segura. Confirmar el canal con [`channels.list` y `mine=true`](https://developers.google.com/youtube/data/reference/rest/v3/channels/list). Una clave de API para consulta pública no autoriza cargas.
2. Pedir los permisos adecuados a cada función. [`videos.insert`](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) acepta `youtube.upload`. Para consultar recursos privados o detalles del propietario, [`videos.list`](https://developers.google.com/youtube/data/reference/rest/v3/videos/list) acepta `youtube.readonly`, entre otros. Para cambiar posteriormente la privacidad con [`videos.update`](https://developers.google.com/youtube/data/reference/rest/v3/videos/update), verificar un permiso de escritura admitido, como `youtube.force-ssl`. Evitar pedir permisos adicionales cuando el flujo solo necesita insertar y comprobar.
3. Usar [subida reanudable](https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol) con `videos.insert`. Guardar la URI de sesión en almacenamiento protegido. Incluir todas las partes escritas en `part`. Enviar el título de hasta 100 caracteres, descripción de hasta 5.000 caracteres, idioma de texto y audio en español, visibilidad, audiencia y declaración de IA. Si hay emplazamiento de producto, registrar la decisión en `paidProductPlacementDetails.hasPaidProductPlacement`. [Campos del video](https://developers.google.com/youtube/data/reference/rest/v3/videos) y [cambios en declaraciones comerciales](https://developers.google.com/youtube/data/revision_history?hl=en).
4. Si se corta la conexión, consultar los bytes recibidos en esa misma URI. `308 Resume Incomplete` permite reanudar desde el siguiente byte confirmado. Una respuesta final puede incluir el recurso ya creado. Tras obtener el ID, consultar `status` y `processingDetails`. Antes de comunicar éxito, comprobar `uploadStatus=processed`, `processingStatus=succeeded` y la privacidad resultante. Ante `failed` o `rejected`, conservar el motivo. [Protocolo de reanudación](https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol) y [estados posibles](https://developers.google.com/youtube/data/reference/rest/v3/videos).
5. La [clasificación como Short](https://support.google.com/youtube/answer/15424877?hl=es) depende del formato y duración. Se usa la misma vía de subida de videos. Confirmar después su ubicación en el canal. Para una publicación diferida expresamente aprobada, `status.publishAt` requiere un video privado nunca publicado. Una fecha pasada puede publicarlo de inmediato. Al [actualizar una parte](https://developers.google.com/youtube/data/reference/rest/v3/videos/update), revisar sus valores actuales porque varios campos omitidos se restablecen.
6. [La cuota publicada para `videos.insert`](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) es de una unidad por carga en su cupo específico, con valores predeterminados de 100 cargas diarias y 100 por minuto por proyecto. Verificar los valores asignados en Google Cloud y los límites reales del canal antes de iniciar el envío.

## TikTok

### Vía A. Borrador que termina el creador

1. Registrar la app y solicitar Content Posting API y el permiso `video.upload`. Hace falta aprobación de la aplicación para ese alcance y autorización del titular. Si todavía no existe acceso, el usuario puede cargar el archivo de forma manual en TikTok. [Requisitos del borrador](https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content).
2. Identificar la cuenta y pedir consentimiento para enviar el archivo a su bandeja. [Iniciar la carga](https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video) con `POST /v2/post/publish/inbox/video/init/`, registrar `publish_id` y aplicar el método de transferencia adecuado. El usuario debe saber que tendrá que terminar el texto, las etiquetas, la privacidad y la publicación en TikTok.
3. [Consultar el estado](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-video-status). `SEND_TO_USER_INBOX` equivale a *aviso enviado al creador*. Registrar *pendiente en TikTok*. El usuario abre la notificación, revisa la edición y publica. Solo entonces puede llegar `PUBLISH_COMPLETE`. El material del borrador puede cambiar en la aplicación y la decisión final queda en manos del creador.
4. Antes de enviar otro borrador, comprobar si hay pendientes. [TikTok admite hasta cinco borradores cargados sin publicar en 24 h](https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content). Si aparece `spam_risk_too_many_pending_share`, detener nuevos envíos y revisar los anteriores.

### Vía B. Proveedor con Direct Post

Las [reglas de uso de TikTok](https://developers.tiktok.com/docs/en/content-sharing-guidelines) excluyen de Direct Post las utilidades internas destinadas solo a cargar contenido en cuentas propias o del equipo. Una futura selección de proveedor debe comprobar licencia de uso, alcance `video.publish`, auditoría vigente, soporte para la cuenta y las opciones de consentimiento. A día de hoy no se ha elegido proveedor.

- Una aplicación sin auditar queda limitada a cuentas privadas y visibilidad `SELF_ONLY`, con hasta cinco usuarios por 24 h. También hay límites por cliente y por creador. TikTok cita unas 15 publicaciones diarias por creador como referencia variable compartida entre clientes. Obtener auditoría no resuelve por sí sola la falta de elegibilidad de una utilidad privada. [Direct Post, restricciones y uso previsto](https://developers.tiktok.com/docs/en/content-sharing-guidelines).
- La experiencia del proveedor debe [consultar los datos vigentes del creador](https://developers.tiktok.com/docs/en/content-posting-api-reference-query-creator-info), mostrar su identidad, respetar `max_video_post_duration_sec` y detenerse si la cuenta no puede publicar. El creador ve la pieza, puede editar el texto y elige manualmente de entre `privacy_level_options`, sin valor predeterminado. Comentarios, Duet y Stitch se ofrecen solo cuando estén permitidos y sin premarcarlos. Incluir las declaraciones sobre promoción comercial y los avisos de uso de música que correspondan. [Requisitos de interfaz y consentimiento](https://developers.tiktok.com/docs/en/content-sharing-guidelines).
- Después del consentimiento expreso, el servicio usa [`POST /v2/post/publish/video/init/`](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post) con `video.publish` y los valores elegidos. El campo `post_info.title` admite hasta 2.200 unidades UTF-16 según la referencia. Comprobar que el proveedor permita `is_aigc` y que devuelva un identificador o comprobante consultable. Registrar cualquier cambio de contenido hecho en la interfaz del servicio antes de confirmar la decisión.
- [Transferencia](https://developers.tiktok.com/docs/en/content-posting-api-media-transfer-guide). Para archivos ya alojados en servidor, TikTok indica `PULL_FROM_URL` desde un dominio o prefijo HTTPS verificado por la aplicación, sin redirecciones y accesible durante toda la descarga, que agota el tiempo a la hora. En una integración de terceros, confirmar qué dominio verificó el proveedor y cómo recibe el archivo. Para un archivo del dispositivo del usuario se contempla `FILE_UPLOAD`. [Criterio de elección de TikTok](https://developers.tiktok.com/docs/en/content-sharing-guidelines).
- [Estado de cualquiera de las dos rutas](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-video-status). `POST /v2/post/publish/status/fetch/` recibe el `publish_id`. `PUBLISH_COMPLETE` confirma la publicación. Para verificar que quedó **pública**, buscar los ID comunicados después de la moderación y contrastar el perfil. La referencia escribe el campo `publicaly_available_post_id` y puede devolver varios ID para un solo borrador. `FAILED` incluye un motivo. Respetar los límites de seis inicializaciones por minuto por token en [carga](https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video) y [publicación directa](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post), y 30 consultas de estado por minuto por token.

## IA, audiencia y originalidad

**Criterio editorial para la serie.** La animación de bloques, los personajes, las situaciones y los diálogos deben tener identidad propia. Registrar procedencia, permisos, plan de voz aplicable en la fecha de generación, autores y archivos de trabajo. Una referencia del catálogo aporta ideas sobre ritmo o claridad. Traducir una historia existente o cambiar el color de sus personajes no aporta por sí solo una obra original.

| Destino | Decisión que debe figurar en la revisión |
|---|---|
| Meta | [Meta incluye audio realista generado con IA](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/). La actualización del 2 de diciembre de 2026 advierte que omitir una etiqueta exigida puede afectar las recomendaciones. Para voces sintéticas de sonido natural, declarar el uso de IA. En [Instagram](https://developers.facebook.com/documentation/instagram-platform/content-publishing) usar `is_ai_generated=true` al crear el contenedor para los inicios de sesión documentados y comprobar disponibilidad con Unified Login. En [Facebook](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) se especifica al finalizar. Si el flujo elegido no admite una declaración necesaria, detenerse y usar la interfaz oficial apta. |
| YouTube | [Las escenas estilizadas suelen quedar fuera de la declaración por realismo](https://support.google.com/youtube/answer/14328491?hl=es). Revisar voz y contexto por separado. En la ficha, indicar que la narración es sintética y declarar material realista alterado o generado cuando proceda. Guardar la respuesta de escritura de [`status.containsSyntheticMedia`](https://developers.google.com/youtube/data/reference/rest/v3/videos), ya que `videos.list` no devuelve ese campo. Evaluar [si se dirige a menores](https://support.google.com/youtube/answer/9528076?hl=es) por intención, lenguaje, personajes, tema y destinatario real antes de elegir `status.selfDeclaredMadeForKids`. La estética y que sea apto para familias no resuelven solas esta decisión. |
| TikTok | Para audio sintético realista usar la [declaración de IA de TikTok](https://newsroom.tiktok.com/new-labels-for-disclosing-ai-generated-content?lang=en). En borrador, el creador la activa al terminar. En Direct Post, [`post_info.is_aigc=true`](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post). Evitar marcas de agua de terceros y material promocional superpuesto por la integración, según las [reglas de intercambio](https://developers.tiktok.com/docs/en/content-sharing-guidelines). |

[YouTube evalúa la producción repetitiva a escala de canal](https://support.google.com/youtube/answer/1311392?hl=es) y [Facebook reduce el alcance del material sin aportación original](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/). Antes de aprobar una tanda, comparar los últimos episodios y comprobar que cambian el conflicto, la puesta en escena, el costo de la decisión y el desenlace. Un nuevo número en el mismo contador con idéntica resolución merece reescritura.

## Prueba de salida

- [ ] Abrir el archivo de entrega completo con y sin sonido. Revisar orientación, duración, sincronía, contraste, encuadre móvil y ausencia de silencios o cuadros negros accidentales.
- [ ] Verificar cuenta e ID, vigencia del acceso, cuota disponible y permisos específicos. Mantener tokens, URL de sesión y enlaces firmados fuera de Git y de los informes.
- [ ] Confirmar texto, portada, destino, visibilidad, IA, audiencia y derechos. Si TikTok sigue sin decisión, mostrarlo como omitido.
- [ ] Exigir la [aprobación de la versión exacta](telegram.md) y volver a comprobar la huella antes de cada envío.
- [ ] Simular primero las cuatro salidas sin red. Incluir token caducado, rechazo de formato, límite agotado, corte tras la subida y una red ya publicada.
- [ ] En la etapa real, registrar por destino la sesión y los ID remotos, hora UTC, versión, estado y visibilidad observados. Informar resultados parciales con enlaces comprobados.
- [ ] Ante cuotas o fallos transitorios, respetar la espera indicada por el servicio y espaciar consultas con un máximo de intentos. Ante falta de permiso, rechazo de política o cambio de archivo, detener la entrega. Si se desconoce si un envío ocurrió, consultar el estado antes de repetirlo.
- [ ] Comparar resultados propios a igual tiempo desde la publicación y dentro de cada plataforma. Registrar vistas, retención, tiempo visto, compartidos y comentarios solo cuando estén disponibles. En [YouTube una vista pública puede registrarse al iniciarse la reproducción](https://developers.google.com/youtube/data/reference/rest/v3/videos). No equivale a terminar la historia.

El informe final de una tanda distingue **publicado**, **privado**, **pendiente de moderación**, **pendiente del creador**, **fallido**, **omitido** y **resultado incierto**. Solo la confirmación observada permite cerrar una entrega.
