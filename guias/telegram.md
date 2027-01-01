# Aprobar una versión desde Telegram

> Consultá el [bot de revisión privada y opinión independiente](bot.md) y la [activación de Postiz para las tres redes de Minecraft IA](../envios/postiz/README.md). Esta página conserva la propuesta anterior para una futura ampliación a otros destinos.

**Diseño para la etapa de publicación · 31 de diciembre de 2026 UTC.** Los nombres de estados son una propuesta de integración. Esta guía no registra un bot, envía mensajes ni pone servicios en marcha. Todo ejemplo usa datos ficticios. La aprobación de una versión tiene alcance finito y cada red conserva su propio resultado. Los requisitos técnicos de cada destino están en [Publicación por red](redes.md).

## La experiencia del aprobador

Primero se mueve el video a una carpeta privada e inmutable por versión. Se comprueba que el archivo se decodifica completo, que contiene voz y que los subtítulos se leen a tamaño móvil. Después se genera una ficha con el video, los textos definitivos por red y las decisiones que se autorizarían. La vista previa puede pesar menos para Telegram, pero representa el mismo montaje de principio a fin.

> **La última letra · v03 · ejemplo de revisión**
>
> La última letra de mi nombre se está borrando. ¿Quién se va a acordar de mí?
>
> - **Contenido** · Ficción animada en español. Voces sintéticas. Sin música.
> - **YouTube** · Canal de ejemplo · público · falta resolver audiencia infantil
> - **Instagram** · Cuenta de ejemplo · Reel · también en el feed
> - **Facebook** · Página de ejemplo · Reel público
> - **TikTok** · Omitido hasta elegir vía
> - **Estado** · Falta decidir la audiencia. Aprobación deshabilitada.
> - **Acciones** · Ver detalles · Pedir cambios · Rechazar

Después de cerrar la audiencia y las demás decisiones, mostrale al revisor la ficha completa actualizada, la huella corta para identificar la versión y el vencimiento en su zona horaria. Un botón informativo no debe disparar una entrega. Cuando el paquete esté listo, usá un botón explícito, por ejemplo **Aprobar v03 para 3 redes**. Si TikTok entra como borrador, usá **Publicar en 3 redes y enviar borrador a TikTok**. El texto exacto depende de lo que incluya la versión. Una cuarta salida mediante proveedor puede requerir otra confirmación dentro de ese servicio.

**Sin interacción, la pieza queda pendiente y después vence.** Si se pide un cambio, se anota la razón y se crea una revisión nueva. Rechazar termina la propuesta. Una aprobación jamás activa publicaciones de otros episodios.

## Qué se aprueba

La decisión se liga a un documento de versión. Guardá sus bytes definitivos y su SHA-256. Si el programa lo reconstruye desde JSON, fijá una serialización determinista y probala entre sistemas. Las claves temporales, rutas de máquina y fechas de renovación de tokens quedan fuera del documento.

| Parte | Datos incluidos en la decisión |
|---|---|
| Identidad | Serie, episodio, revisión, huella del máster, duración y proporción |
| Archivos | Huellas de cada variante de entrega, de la copia de revisión y de la portada si la red admite seleccionarla |
| Destino | Plataforma, ID estable de la cuenta y su nombre visible, medio de entrega, visibilidad y fecha de envío si corresponde |
| Texto | Título, descripción, hashtags, menciones y portada exactos para cada destino |
| Declaraciones | Uso de IA, audiencia, promoción comercial, permisos de interacción y evidencia de derechos sobre el audio y los recursos |
| Condiciones | Aprobador habilitado, vencimiento UTC, versión de las reglas de validación y restricciones específicas de la red |

Cambiar la miniatura, cuenta, visibilidad, voz, archivo, texto o conjunto de redes crea una nueva revisión. Antes de cada transferencia se comprueba la huella de los bytes a enviar. Para evitar reemplazos accidentales, el emisor lee la misma copia privada que validó. La vista previa y los archivos de entrega se crean antes de solicitar aprobación. La huella identifica el contenido y el registro de decisión identifica a quien autorizó. Este patrón sigue la [guía de autorización de transacciones de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html).

## Flujo de una solicitud

```mermaid
flowchart TD
    A[Versión renderizada] --> B{¿Archivo y decisiones completos?}
    B -- Falta algo --> C[Corrección editorial]
    C --> A
    B -- Sí --> D[Guardar huellas y solicitud con vencimiento]
    D --> E[Enviar vista previa al chat privado autorizado]
    E --> F{¿Qué ocurrió?}
    F -- Sin respuesta al vencer --> G[Vencida]
    F -- Usuario ajeno o botón antiguo --> H[Acusar recibo sin autorizar]
    H --> F
    F -- Rechazo --> I[Rechazada]
    F -- Cambios --> C
    F -- Aprobación válida --> J[Registrar decisión y entregas en una transacción]
    J --> K{¿Versión vigente e íntegra?}
    K -- Sí --> L[Procesar cada destino autorizado]
    K -- No --> M[Detener lo pendiente]
    L --> N[Conciliar resultados por cuenta y red]
```

### Alta futura y confianza

1. El dueño crea el bot con [@BotFather y el comando de alta](https://core.telegram.org/bots/tutorial#obtain-your-bot-token). Guardá el token en un almacén de secretos accesible solo por el proceso del bot. La API incorpora ese secreto en la ruta HTTP, por lo que hay que ocultar URL, cabeceras y cuerpos sensibles en errores y registros. Si se expone, revocalo y rotalo.
2. El aprobador [inicia la conversación privada](https://core.telegram.org/bots#how-are-bots-different-from-users). Confirmá por una vía independiente los identificadores numéricos `user.id` y `chat.id` y configurá ambos en una lista de permitidos. Conservá identificadores completos, por ejemplo como enteros de 64 bits. El primer mensaje recibido nunca asigna el rol. Evitá usar el nombre visible o `@usuario` como identidad. [Tipos User y Chat](https://core.telegram.org/bots/api#user).
3. Comprobá la identidad del bot mediante [getMe](https://core.telegram.org/bots/api#getme). En pruebas, aislá bot, aprobador y almacenamiento de producción. La clave de Telegram solo debe habilitar el bot. Guardá las credenciales de las redes en otro proceso.
4. Para la primera puesta en servicio, usá una solicitud de prueba con **cero destinos externos** y una pantalla que diga *simulación*. Cualquier respuesta se limita a registrar el ejercicio local. En el diseño real se exige una configuración independiente para habilitar cada adaptador.

### Envío y botones

- [sendVideo](https://core.telegram.org/bots/api#sendvideo) de la Bot API alojada por Telegram admite actualmente archivos de hasta 50 MB. Propuesta local para revisiones de un minuto, MP4 540 × 960 o 720 × 1280, AAC y H.264, objetivo inferior a 45 MB. Verificá el tamaño real. Con 60 s a 4 Mb/s de video y 128 kb/s de audio, el contenido comprimido ocupa unos 31 MB antes del contenedor. Conservá la versión de publicación en el VPS. Para una copia más larga, ajustá bitrate o resolución sin cortar la historia.
- Subí la copia como `multipart/form-data`. Pedí `protect_content` si se desea limitar guardado y reenvío. Eso no impide que alguien capture la pantalla. Guardá el par `chat_id` y `message_id` devuelto. La leyenda acepta hasta 1.024 caracteres tras interpretar las entidades. Para textos extensos usá detalles paginados asociados a la misma revisión y evitá recortar información que influye en la decisión. [Campos de envío](https://core.telegram.org/bots/api#sendvideo).
- Usá [InlineKeyboardButton](https://core.telegram.org/bots/api#inlinekeyboardbutton) con `callback_data` de 1 a 64 **bytes**. Para cada acción emití una referencia aleatoria distinta y de un solo uso, por ejemplo 128 bits de un generador seguro representados con 22 caracteres en base64url sin relleno. Guardá su huella y su acción en el servidor. Jamás metas tokens, rutas, URL privadas ni la facultad de elegir otro destino en el dato del botón.
- Si la petición de envío termina sin respuesta, retener el caso como **envío incierto**. Telegram puede haber recibido la solicitud. Invalidá los botones pendientes antes de emitir una tarjeta nueva, identificada como reemplazo. El alta de una revisión nueva revoca la anterior aunque Telegram conserve un mensaje viejo.

### Dos formas excluyentes de recibir actualizaciones

| Ruta | Cuándo conviene | Control de pérdida y duplicados |
|---|---|---|
| [getUpdates con espera larga](https://core.telegram.org/bots/api#getupdates) | Primera etapa del VPS, sin abrir un puerto al exterior para el bot. Un consumidor por bot. | Registrar de forma duradera cada actualización y su resultado antes de adelantar `offset` a la mayor ID del lote procesado más uno. No saltar una actualización aún sin registrar. |
| [Webhook](https://core.telegram.org/bots/api#setwebhook) | Cuando exista un servicio HTTPS administrado. Usar puerto 443, ruta dedicada y secreto distinto del token del bot. | Exigir `X-Telegram-Bot-Api-Secret-Token`, verificarlo antes de interpretar la acción, limitar el cuerpo y confirmar con 2xx tras persistir el evento. Telegram repite entregas ante respuestas fallidas. Consultar [getWebhookInfo](https://core.telegram.org/bots/api#getwebhookinfo) para diagnosticar acumulación o errores. |

Indicá explícitamente `allowed_updates` con `callback_query` y, si se admiten las órdenes de alta o comentarios, `message`. Un cambio de modo requiere revisar la cola, retirar el webhook para volver a espera larga y evitar descartar eventos pendientes. [Telegram conserva las actualizaciones entrantes como máximo 24 horas](https://core.telegram.org/bots/api#getting-updates). **El vencimiento editorial es independiente.** Se propone una ventana configurable de 24 h desde la emisión. Si la caída supera la retención, reconciliá solicitudes abiertas, anulá botones viejos y emití revisiones nuevas solo para las piezas aún necesarias.

## Cómo validar cada pulsación

1. Registrar `bot_id + update_id` con unicidad. Para las pulsaciones guardar también `callback_query.id`. Conservar un resultado para volver a responder sin repetir efectos si Telegram entrega el evento otra vez.
2. Exigir chat privado, `callback_query.from.id` autorizado, `message.chat.id` y `message.message_id` iguales a los asociados con esa solicitud. Rechazar mensajes inaccesibles, botones en modo inline sin contexto verificable, acciones desconocidas y solicitudes de otra cuenta. Los datos del cliente pueden estar desactualizados. [CallbackQuery](https://core.telegram.org/bots/api#callbackquery).
3. Comprobar en el servidor que el botón corresponde a la acción, la propuesta sigue pendiente, la versión es la activa y el reloj UTC del servidor sigue antes del vencimiento. Bloquear cambios concurrentes mientras se registra la decisión.
4. En **una transacción local**, aceptar solo una transición desde pendiente, consumir todos los botones decisorios de esa versión y registrar usuario, fecha, revisión, huella y resultado. Únicamente al aprobar, crear una entrega pendiente por red, cuenta y modalidad habilitadas en la ficha. Dos pulsaciones distintas o simultáneas producen a lo sumo una decisión. Si falla el guardado, se revierte el conjunto y no hay entregas.
5. [Responder al botón](https://core.telegram.org/bots/api#answercallbackquery) enseguida, también en expiración o duplicado, sin esperar publicaciones. [Retirar el teclado](https://core.telegram.org/bots/api#editmessagereplymarkup) y actualizar el resumen. Un error al retirar botones deja la decisión protegida en el servidor. Ante control de frecuencia, respetar [`retry_after`](https://core.telegram.org/bots/api#responseparameters).
6. Una tarea de entrega vuelve a validar vigencia, huellas y destino justo antes de salir. Si la autorización caduca antes de iniciar una entrega, pedir una nueva decisión para lo pendiente. Una carga ya iniciada se consulta por ID y se detiene antes de una confirmación irreversible si venció el permiso. La anulación local de una solicitud no retira material publicado.

## Persistencia y recuperación

Para un único VPS de poco tráfico, un proceso escritor y una base SQLite en disco local permiten guardar las decisiones y la bandeja de salida en la misma transacción. Mantené los archivos del motor en almacenamiento distinto de la base operativa, y la base fuera de la carpeta sincronizada por Git. Guardá referencias privadas a los videos y protegé las copias de seguridad. Probá una restauración con las salidas de red deshabilitadas.

| Registro conceptual | Clave estable | Evidencia mínima |
|---|---|---|
| Versión | Episodio + revisión | Documento aprobado y huellas completas de archivos |
| Solicitud | ID aleatorio | Aprobador, chat, mensaje, acciones vigentes y hora de vencimiento |
| Evento | Bot + actualización | Resultado, instante y decisión vinculada. Sin credenciales ni cuerpo completo de Telegram |
| Entrega | Revisión + red + cuenta + modalidad | Estado, inicio del intento, ID remoto, error reducido, próximo intento permitido y resultado |
| Confirmación | Red + cuenta + ID de publicación | URL comprobada, visibilidad, fecha y último estado observado |

La cola local puede impedir dos altas de la misma entrega, pero entre el VPS y una red cabe un corte justo después de publicar. **Si hay duda sobre el resultado, consultá primero la red.** Guardá el ID de sesión, contenedor o publicación en cada paso. Con un resultado ambiguo y sin ID recuperable, enviá el caso a revisión humana. Al restaurar una copia antigua, conciliá las entregas recientes antes de reactivarlas. Conservá solamente los datos necesarios y ocultá secretos o enlaces firmados en las trazas. [OWASP sobre registros](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

### Pruebas de aceptación antes de habilitar cuentas

| Caso simulado | Resultado esperado |
|---|---|
| Otra persona, grupo o mensaje reenviado | Ningún cambio ni envío |
| Doble clic, eventos repetidos o clic en dos acciones opuestas | La primera decisión válida se conserva una vez |
| Pulsación justo al vencer o al llegar una versión nueva | Se rechaza el botón anterior |
| Cambio de un byte, subtítulo, portada, destinatario o visibilidad | La versión pierde autorización y se revisa de nuevo |
| El proceso cae antes o después de guardar la decisión | Ninguna entrega huérfana y ninguna duplicada |
| Red acepta bytes y corta la conexión | Verificar primero la sesión remota |
| Una red confirma y las otras fallan | Informar resultado parcial y reintentar únicamente las pendientes que sea seguro repetir |
| Bot inactivo más de un día | Pedir una revisión vigente al recuperar el servicio, sin inferir consentimiento |
| TikTok acusa recibo de un borrador | Mostrar *Falta terminar en TikTok* hasta comprobar su publicación |
| Simulación sin cuentas | Cero mensajes reales, transferencias, publicaciones o cargos |

[Continuar con las condiciones de cada red](redes.md)
