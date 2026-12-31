# Ensayo local de aprobación

> El flujo real de revisión del piloto se describe en [Bot privado y opinión independiente](bot.md). Este ensayo está aislado del bot.

**Todo lo que sigue es una simulación.** La tarjeta se imprime en la terminal y las respuestas quedan registradas en SQLite. No se necesita un bot, una clave ni una cuenta. Ningún comando envía el video, publica o deja procesos activos. Los identificadores y la audiencia de este ejemplo son ficticios.

[Cómo se conectará Telegram](telegram.md) · [Condiciones de cada red](redes.md) · [Guion de La última letra](../agentes/roblox-ia/produccion/la-ultima-letra/guion.md) · [Código del ensayo](../reals/aprobacion.py)

## Comprobarlo sin tener el piloto

Desde la raíz de REALS, con Python 3.11 o posterior y su biblioteca estándar, ejecutá las pruebas. Usan bytes ficticios y bases temporales. No leen el video del piloto.

```powershell
python -m unittest discover -s reals/tests -p test_aprobacion.py -v
```

Las [doce pruebas](../reals/tests/test_aprobacion.py) cubren el archivo y la tarjeta, la identidad, el vencimiento, las versiones incompatibles, la repetición de eventos, las cuatro redes y sus rutas. Dos escritores concurrentes intentan decidir sobre la misma solicitud. Otra prueba provoca un error al insertar el evento y comprueba que no queden entregas huérfanas.

## Revisar el piloto desde PowerShell

Usá estos comandos **cuando haya terminado el render**. Primero abrí el MP4 y comprobá la voz, la legibilidad de las letras y la respuesta de tres golpes. El programa comprueba los bytes de un archivo MP4 local y no vacío. La verificación del montaje y la calidad audiovisual sigue siendo independiente.

```powershell
$env:PYTHONUTF8 = "1"
$tarjeta = python -m reals.aprobacion crear --episodio la-ultima-letra --archivo agentes/roblox-ia/resultados/La-ultima-letra.mp4 --titulo "La última letra" --texto "Cada mentira me borra una letra del nombre. ¿Quién se va a acordar de mí?" --destinos youtube instagram facebook --audiencia general --aprobador 10101 --chat 10101 | ConvertFrom-Json
$tarjeta.tarjeta.caption
$tarjeta.tarjeta.reply_markup.inline_keyboard | ConvertTo-Json -Depth 8
$tarjeta.documento.archivo_sha256
```

La tarjeta identifica la revisión, enseña el título y texto común, los destinos ficticios y la hora límite en UTC. El primer número de revisión es 1. Volver a ejecutar `crear` para el mismo episodio genera una revisión nueva, incluso si el video no cambia. Cualquier revisión anterior pendiente o aprobada queda reemplazada. Si se pierde la tarjeta, generá una nueva.

- `--minutos` fija la vigencia desde la creación. Su valor inicial es 1.440 minutos, equivalentes a 24 horas.
- Sin `--destinos` se puede ensayar una decisión sin entregas. Con `youtube` y sin `--audiencia` solo aparecen las opciones de pedir cambios y rechazar. Los valores posibles son `general` e `infantil`. La audiencia real del piloto sigue por decidir.
- TikTok aparece como `omitida`. Solo en una prueba aparte se puede añadir una de las dos opciones, `tiktok-borrador` o `tiktok-proveedor`, a la lista de destinos. Este ejercicio no elige un proveedor ni aprueba términos.
- `--bot` vale 9001 por defecto. El chat de prueba toma el ID del aprobador si se omite `--chat`. Usá siempre identificadores inventados y un chat de tipo privado.
- La tarjeta admite como máximo 1.024 unidades UTF-16 en esta simulación. Se detiene el alta antes de truncar el texto. Si el proceso falla, sigue en vigor la revisión anterior.

### Probar una aprobación y un doble clic

```powershell
$evento = $tarjeta.ejemplos.aprobar | ConvertTo-Json -Depth 8 -Compress
$evento | python -m reals.aprobacion responder
$evento | python -m reals.aprobacion responder
python -m reals.aprobacion estado la-ultima-letra
```

La primera pulsación válida guarda una sola decisión y una fila de entrega por destino elegido. La segunda devuelve `duplicado=true` y mantiene las mismas tres filas. El estado independiente de YouTube, Instagram y Facebook será `simulada_pendiente`. TikTok quedará `omitida`. El contador `publicaciones_reales` siempre vale cero.

### Probar cambios o rechazo

En otra revisión pendiente usá **una** de estas dos opciones. Si ya hubo una decisión, la otra acción tendrá `resultado_original=sin_efecto`.

```powershell
$tarjeta.ejemplos.cambios | ConvertTo-Json -Depth 8 -Compress | python -m reals.aprobacion responder --motivo "Revisar la mano al tercer golpe"
$tarjeta.ejemplos.rechazar | ConvertTo-Json -Depth 8 -Compress | python -m reals.aprobacion responder --motivo "Descartar este montaje"
```

Para consultar una revisión concreta, ejecutá `python -m reals.aprobacion estado la-ultima-letra --revision 1`. El campo `decision` conserva la primera acción aceptada con usuario ficticio, hora Unix y motivo. La vigencia actual de esa decisión se ve en `estado`, incluso si se reenvía el evento original.

| Estado de la revisión | Efecto local |
|---|---|
| `pendiente` | Aún se puede responder. Las redes elegidas figuran `sin_entrega`. |
| `aprobada` | Se crearon entregas simuladas. No hay procesos que las publiquen. |
| `cambios_solicitados` o `rechazada` | Ninguna entrega. Para otra decisión hace falta una revisión nueva. |
| `reemplazada` | Hay una revisión posterior. Los botones anteriores no producen decisiones nuevas. |
| `vencida` | Se alcanzó el instante límite. Las entregas simuladas que existieran quedan `detenida`. |
| `alterada` | El archivo falta, dejó de ser legible o cambió. Las entregas se detienen. Restaurar los bytes originales no reactiva una revisión ya invalidada. |

## Qué protege el ensayo

El documento une episodio, revisión, texto, SHA-256 del archivo, destinos, audiencia de prueba, aprobador, bot, chat, mensaje, fechas y huellas de los botones. Se guarda con claves ordenadas en JSON UTF-8 junto con su SHA-256. El campo `sha256` identifica ese documento completo. Solo se guarda la huella de cada referencia aleatoria de botón. La pulsación nunca decide a qué red se enviaría el video.

El receptor verifica que coincidan el bot, la persona, el chat privado y el mensaje. Una transacción `BEGIN IMMEDIATE` serializa las decisiones. Un índice admite una sola respuesta aceptada por revisión. El par bot y actualización, y el par bot y consulta, identifican los reintentos. Reutilizar uno con otro contenido produce un error. Los eventos mal formados o sin identidad válida se rechazan antes del registro. La caducidad se comprueba al consultar o responder. No depende de una tarea periódica.

**Límite de confianza.** Una persona con acceso local puede inventar una pulsación o modificar el programa y la base. Las huellas detectan cambios de contenido y no autentican al dueño. El JSON de ejemplo no debe exponerse como endpoint público ni utilizarse como permiso de publicación. En una integración real deben completarse el transporte autenticado, la lista de usuarios permitidos, la copia inmutable, las cuentas y declaraciones por red y las comprobaciones posteriores de [la guía de Telegram](telegram.md).

La ubicación por defecto es `.local/aprobacion.sqlite3` y queda fuera de Git. Git y la sincronización de OneDrive son independientes. Para aislar la prueba en un directorio privado local, añadí `--base "RUTA_LOCAL/ensayo.sqlite3"` antes del subcomando `crear`, `responder` o `estado` en todas las llamadas. Para el VPS, mantené la base en un disco persistente de acceso restringido.
