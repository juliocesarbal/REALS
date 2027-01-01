# Bot de revisión privada

[Código y entrega automática](../envios/telegram/README.md) · [Arquitectura](../ARQUITECTURA.md)

La entrada común desde la raíz es `python -m envios.telegram`. Se conserva el alias `python -m reals.telegram` para el receptor existente y las instalaciones previas. Los agentes usan `finalizar` cuando su revisión queda lista.

En la [serie de Minecraft IA](../agentes/minecraft-ia/guias/lotes.md) hay tres lugares para revisiones abiertas. **En espera** conserva el lugar. **Aprobar** o **Denegar** lo libera. Las opiniones se registran por separado. Si querés orientar los próximos reels, respondé directamente al MP4 con `/nota Mostrá antes la pista del puente`. La observación se guarda sin modificar la decisión y puede llegar a los agentes editoriales de Codex. No incluyas información privada. Las notas funcionan incluso en el receptor básico y se distinguen de los retoques de una versión.

[@reels_ia_pro_bot](https://t.me/reels_ia_pro_bot) entrega cada nuevo MP4 de revisión a dos chats privados. El titular decide sobre la versión y el invitado tiene un menú de opinión. Los identificadores y el saludo se guardan en la configuración privada del equipo.

**Cuando la tarjeta de Minecraft IA avisa que aprobar publica en tres redes**, el botón del titular solicita la publicación inmediata por [Postiz](../envios/postiz/README.md). Antes de aprobar, revisá las tres cuentas, el audio y los textos indicados. Las tarjetas privadas anteriores conservan su alcance. El [diseño para otros destinos](telegram.md) queda separado.

```mermaid
flowchart LR
  V[MP4 revisado] --> H[Comprobar tamaño y huella SHA-256]
  H --> B[Verificar bot y destinatario]
  B --> T[Enviar una única vez a Telegram]
  T --> P[Pendiente]
  T --> C[Copiar ese mensaje al invitado]
  C --> O[Recoger opinión independiente]
  O --> L[Mostrarla en la tarjeta del titular]
  P --> E[En espera]
  E --> A[Aprobada]
  E --> D[Denegada]
  P --> A
  P --> D
  A --> S[Conservar la decisión en SQLite]
  D --> S
```

| Acción | Resultado |
|---|---|
| ✅ Aprobar | Guarda la aceptación y retira las decisiones. Responder sigue disponible si hay un motor asociado. |
| ⏸ En espera | Conserva los botones. Se puede decidir más tarde. |
| ❌ Denegar | Cierra la versión. Si se prepara una corrección, se revisa el nuevo archivo por separado. |
| ↩️ Responder | Abre una pregunta vinculada al video. Solo el titular puede pedir una edición en el modo con asistente. |

## La copia para Cova

El 31 de diciembre de 2026 UTC, el titular pidió que el segundo destinatario recibiera la V4 con Numbers y los episodios nuevos con un saludo propio. Telegram confirmó la copia de V4 y el titular confirmó que el invitado la recibió. No se reenviaron las tres versiones anteriores. El texto de presentación pregunta por la historia y la música, y avisa que el titular verá la respuesta.

- El receptor del segundo chat puede elegir **👍 Me gustó**, **🛠 Haría cambios** o **👎 No me convenció**. Puede corregir su voto. La marca de selección cambia en su tarjeta. El titular ve la opinión en la suya y conserva los botones de aprobación mientras la decisión siga abierta.
- El bot consulta [getChat](https://core.telegram.org/bots/api#getchat), confirma que el destino es privado y distinto del titular y usa [copyMessage](https://core.telegram.org/bots/api#copymessage) con una descripción nueva y protección de contenido. La tarjeta incluye solo el primer renglón del título de los envíos corrientes. Reservar las notas privadas para líneas posteriores. Nunca escribir secretos en el título.
- El titular recibe una tarjeta protegida. El bot guarda su identificador y coloca el video en ese mismo mensaje mediante [editMessageMedia](https://core.telegram.org/bots/api#editmessagemedia). Solo después del acuse del video pide la [copia para opinar](https://core.telegram.org/bots/api#copymessage). No se vigilan directorios. Preparar una prueba o renderizar un archivo no dispara una entrega.
- Las pulsaciones de opinión y revisión usan claves de tarjeta, tablas y permisos distintos. Un voto negativo no revoca una aprobación. Ver el video, recibirlo o decir que gustó en otra conversación tampoco simula pulsaciones.
- Si el titular recibió un archivo y el segundo envío fue rechazado expresamente, `python -m reals.telegram opinar HUELLA_COMPLETA --detalle "Título y versión"` permite repetir solo esa copia. No usarlo si el envío quedó incierto. Una copia ya confirmada se conserva.

La marca de tiempo del registro está en UTC. Los dos estados finales son definitivos para esa huella. El receptor comprueba remitente, chat privado, bot emisor, ID del mensaje, acción y clave aleatoria de la tarjeta. Se descartan las pulsaciones inválidas. Una misma entrega no se duplica si se intenta enviar otra vez el mismo archivo al mismo destino. La vista previa no otorga una licencia de música ni autoriza una publicación.

## Pedidos de edición

Las cinco líneas operativas admiten correcciones de los originales registrados y de las versiones resultantes. El botón se mantiene al cambiar una decisión o recibir una opinión. Por defecto, `atender` ignora conversaciones y adjuntos. [El modo con asistente](correcciones.md) acepta indicaciones del titular al responder a una revisión o a una aclaración. Las dudas y el progreso quedan en su chat. La nueva versión pasa por el mismo circuito de dos chats, con sus propias decisiones. El invitado conserva únicamente su menú de opinión.

## Uso en Windows

Ejecutar desde la raíz de REALS. En una nueva máquina, el dueño inicia la conversación con el bot y registra los datos en una terminal privada. El asistente de configuración pide el usuario del bot sin arroba, el chat numérico y el token oculto. Saltar la primera línea si el equipo ya está configurado.

```powershell
python -m reals.clave_telegram
python -m reals.telegram comprobar
python -m reals.telegram estado
```

`estado` lee la base local. `comprobar` verifica el bot, la ausencia de webhook y el destinatario sin enviar un video. Para atender los botones se necesita un único receptor en ejecución y el equipo despierto y conectado.

```powershell
python -u -m reals.telegram atender
```

Para una sesión acotada se admite `--segundos 600`. En una consola visible se detiene con Ctrl+C. En una consola oculta se puede comprobar el proceso del receptor con este comando de PowerShell. El archivo de bloqueo conserva un carácter de control al principio y puede sobrevivir al cierre. Verificá el ejecutable y los argumentos antes de detener un proceso.

```powershell
$archivo = Join-Path $HOME '.reals\telegram\receptor.lock'
$flujo = [IO.File]::Open($archivo, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
try {
    $flujo.Position = 1
    $bytes = [byte[]]::new(24)
    $cantidad = $flujo.Read($bytes, 0, $bytes.Length)
    $receptor = [int]([Text.Encoding]::ASCII.GetString($bytes, 0, $cantidad))
} finally {
    $flujo.Dispose()
}
Get-CimInstance Win32_Process -Filter "ProcessId=$receptor" |
    Select-Object ProcessId, Name, CommandLine
```

Solo si el proceso mostrado ejecuta `-m reals.telegram atender` o `-m envios.telegram atender` para este proyecto y hay que interrumpirlo, usar `Stop-Process -Id $receptor`. Antes de detener un asistente, comprobar que no haya ediciones o entregas en curso. No se instaló un servicio de arranque automático. Una desconexión larga puede perder eventos. Telegram [retiene las actualizaciones pendientes hasta 24 horas](https://core.telegram.org/bots/api#getting-updates).

## Enviar una revisión solicitada

Elegí el título y un archivo local ya controlado. El [compresor](../reals/compresion.py) prepara un MP4 de hasta 22 MB y 720p para el envío. Conserva el máster a su resolución original. La V4 con Numbers ya se entregó. El ejemplo comprueba el archivo sin enviarlo y luego permite consultar el historial local. Para cerrar una versión nueva usá la [interfaz de entrega](../envios/telegram/README.md).

```powershell
python -m envios.telegram finalizar roblox-ia agentes/roblox-ia/resultados/La-ultima-letra-V4-Numbers.mp4 --titulo "La última letra · V4" --simular
python -m envios.telegram estado
```

**Si la subida se corta**, consultá `estado` y mantené activo el receptor con `--asistente`. Cada ciclo admite hasta cuatro intentos. Si el error es temporal y se conoce la tarjeta, se admiten tres ciclos adicionales después de 1, 5 y 15 minutos, respetando el [tiempo de espera de Telegram](https://core.telegram.org/bots/api#responseparameters). Si el proceso se cerró en mitad de una carga, la reserva queda protegida 15 minutos desde el último intento.

Antes de volver a subir el archivo, el bot comprueba que [pueda editar el texto](https://core.telegram.org/bots/api#editmessagetext) del mensaje reservado. Si la tarjeta ya contiene video, [actualiza el pie](https://core.telegram.org/bots/api#editmessagecaption) y verifica los datos del medio recibido. El bot no crea una segunda tarjeta para recuperar la subida. Si se perdió el identificador inicial, cambiaron los destinatarios o falta el acuse de una copia al invitado, comprobá el chat antes de repetir. Nunca cambies la huella ni el nombre para forzar un envío. Un fallo al actualizar los botones conserva la decisión en SQLite.

## Datos privados y rotación

- En Windows, `%USERPROFILE%\.reals\telegram\bot.dpapi` contiene los datos protegidos con la cuenta local. `opinion.dpapi` conserva el perfil invitado asociado al mismo titular y bot. `entregas.sqlite3` registra decisiones, votos, destinatarios y títulos. Mantener todo el directorio fuera de Git y de los archivos de entrega.
- Al haberse compartido la clave en una conversación, conviene revocarla en [BotFather](https://t.me/BotFather) con `/revoke`, obtener una nueva para el mismo bot y guardarla directamente en la terminal local. [Guía oficial de tokens](https://core.telegram.org/bots/tutorial#obtain-your-bot-token).
- Parar el receptor anterior. Ejecutar `python -m reals.clave_telegram --rotar`, después `python -m reals.telegram comprobar` y volver a ejecutar `python -u -m reals.telegram atender`. No pegar la clave nueva en conversaciones, comandos, capturas, archivos versionados ni registros. Al usar el [exportador manual](../agentes/minecraft-ia/ops/README.md#exportación-manual-desde-la-pc), actualizar también la copia privada en el `.env` general, que Git ignora y OneDrive puede sincronizar. El exportador permite trasladar solo los datos del titular.
- En Linux se admite la [credencial del servicio](../agentes/minecraft-ia/ops/README.md) bajo `CREDENTIALS_DIRECTORY/telegram.json` o un almacén privado que inyecte juntas `REALS_TELEGRAM_BOT`, `REALS_TELEGRAM_CHAT` y `REALS_TELEGRAM_TOKEN`. Esas tres variables también tienen prioridad en Windows. Para el segundo chat por entorno se admite `REALS_TELEGRAM_OPINION` con los campos JSON `chat`, `nombre`, `alias` y `autor`. No copiar los archivos protegidos de Windows al VPS.
- Para trasladar el receptor, parar la primera instancia, transferir la base de revisiones de forma privada, inyectar el secreto local del segundo equipo y verificar que solo quede una instancia. No se realizó ese traslado.

Las pruebas [del titular](../reals/tests/test_telegram.py) y [del invitado](../reals/tests/test_opinion.py) usan una API simulada y bases temporales. El [módulo de envíos](../envios/telegram/README.md) reúne [despacho.py](../envios/telegram/despacho.py), [telegram.py](../envios/telegram/telegram.py), [opinion.py](../envios/telegram/opinion.py) y [clave_telegram.py](../envios/telegram/clave_telegram.py).
