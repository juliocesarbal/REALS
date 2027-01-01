# VPS compartido · Puesta en marcha de Minecraft IA

[Flujo editorial](../guias/lotes.md) · [Límites](serie.json) · [Receptor y acuses](../../../guias/bot.md) · [Estado de la línea](../PENDIENTES.md)

El código queda listo para un **piloto supervisado** al subir y clonar el repositorio. Nada se instala por clonar. El primer caso es un reel nuevo de Minecraft IA. Este procedimiento no reenvía *El cielo a sus pies* ni otros trabajos históricos.

## 1. Preparar el clon sin consumir producción

Usá una cuenta de servicios sin privilegios. Los ejemplos suponen Linux, usuario `reals`, proyecto en `/srv/reals` y comandos desde la raíz. Ajustá las rutas. Instalá Python 3.11 o posterior, Node con npm, Chromium con WebGL 2, FFmpeg con libx264, AAC y ASS, fontconfig y DejaVu Sans. Comprobá que los procesos puedan escribir en `resultados/`, `produccion/` y `recursos/privados/` de Minecraft IA.

```sh
cd /srv/reals
umask 077
python3 -m venv .venv
.venv/bin/python -m pip install -r agentes/minecraft-ia/requirements.txt
npm ci --prefix agentes/minecraft-ia --ignore-scripts --no-audit --no-fund
codex --version
codex login status
.venv/bin/python -B agentes/minecraft-ia/orquestar.py --plan
.venv/bin/python -B agentes/minecraft-ia/orquestar.py --simular
.venv/bin/python -B -m unittest discover -s agentes/minecraft-ia/tests -p 'test_serie.py'
.venv/bin/python -B -m unittest discover -s agentes/minecraft-ia/tests -p 'test_circuito_serie.py'
```

La [prueba de circuito](../tests/test_circuito_serie.py) recorre cinco entregas ficticias y verifica en una base temporal los tres cupos, la espera, la aprobación, la denegación y la llegada de una nota al próximo guion. El bot y los medios están simulados.

Autenticá [Codex CLI](https://learn.chatgpt.com/docs/auth) como la cuenta que ejecutará el servicio. En un servidor sin navegador usá `codex login --device-auth` si lo ofrece `codex login --help`. Comprobá que [Sol](https://developers.openai.com/api/docs/guides/model-selection) con nivel medio y visión esté disponible, y que el MCP de ElevenLabs esté conectado en esa misma cuenta. El flujo usa la sesión de ChatGPT y el MCP. Los créditos de voz son independientes. No copies sesiones de la PC al repositorio.

### Transferir la música desde la PC

En PowerShell, desde la raíz de REALS en la PC que tiene los MP3, usá el [asistente de copia](subir_musica.py). Reemplazá el destino y la ruta del ejemplo por los de tu conexión SSH. Podés añadir `--simular` para verificar el inventario sin conectar o `--puerto 2222` si usás ese puerto.

```powershell
python -B .\agentes\minecraft-ia\ops\subir_musica.py reals@vps.ejemplo /srv/reals
```

Solo viajan los MP3 directamente dentro de `musica/`, una vez por huella SHA-256. El clon de destino necesita Python 3 y `agentes/minecraft-ia/ops/serie.json`. Puede recibir la música aunque aún no tenga el asistente. La conexión SSH conserva su autenticación habitual. No pongas contraseñas en el comando.

El servidor verifica los archivos y conserva una copia en `musica/` y otra en los recursos privados del agente. Identifica *Numbers* instrumental por su huella y la instala en `agentes/minecraft-ia/recursos/privados/el-ultimo-farol/v02/numbers.mp3`. Las demás pistas se guardan por alias en `recursos/privados/musica/`. Al repetir la copia se vuelven a transferir los datos, se conservan las coincidencias y se detiene la instalación si un archivo existente difiere. El mensaje final indica cuántas pistas se verificaron y cuántos archivos nuevos se instalaron.

### Completar los recursos privados

Trasladá por separado el perfil `agentes/minecraft-ia/recursos/privados/el-ultimo-farol/v02/voces.json`. El alias `numbers-farol` puede sustituirse por una [composición propia registrada o de biblioteca](../recursos/README.md#fondos-de-la-serie). Conservá las rutas relativas dentro de la línea. Para continuar una serie anterior conservá juntos `resultados/lotes/`, los editables `produccion/lote-…/`, los medios de cada versión y las tomas con sus recibos. El historial evita repetir diseños o cobrar otra toma.

```sh
.venv/bin/python -B agentes/minecraft-ia/orquestar.py --comprobar
.venv/bin/python -B agentes/minecraft-ia/orquestar.py --estado
```

`--comprobar` abre un contexto vacío de WebGL 2, comprueba las fichas, el navegador, Three.js, los códecs, la música y el perfil de voz y consulta modelos y conexión MCP. No hace inferencia, genera audio, renderiza ni llama a Telegram. Si falta WebGL 2 o el piloto sobrecarga el servidor, no actives la serie. Conservá el sandbox de Chromium.

## 2. Transferir Telegram de forma controlada

1. Rotá la clave previamente compartida con BotFather siguiendo [la guía de rotación](../../../guias/bot.md#datos-privados-y-rotación). No pegues credenciales en el chat, Git, órdenes, archivos de ejemplo o registros.
2. Detené el receptor anterior antes del traspaso. Hacé una copia coherente de SQLite con el proceso detenido o la API de respaldo. Mové en privado `%USERPROFILE%/.reals/telegram/entregas.sqlite3` a `~/.local/state/reals/telegram/entregas.sqlite3` del usuario del servicio, o su equivalente bajo `XDG_STATE_HOME`. Conservá la base anterior como respaldo. Si aún hay revisiones abiertas, trasladá también los archivos asociados. Los archivos DPAPI de Windows no se trasladan.
3. Configurá [LoadCredential de systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) con la credencial `telegram.json`, archivo privado fuera del clon, leído por el gestor. Contiene `nombre` del bot sin arroba, `chat` del titular y `token`. El objeto opcional `invitado` respeta el [rol de opinión](../../../envios/telegram/README.md) con `chat`, `nombre`, `alias` y `autor`. La configuración previa por tres variables sigue disponible y tiene prioridad. Usá una sola fuente de configuración en ambos procesos.
4. Revisá `python -B -m envios.telegram estado` con el mismo entorno y base. Solo durante el traspaso autorizado, `python -B -m envios.telegram comprobar` comprueba el bot por red. Un solo [receptor de actualizaciones](https://core.telegram.org/bots/api#getupdates) para el bot entre los dos equipos. No mezcles este modo con webhook.

### Exportación manual desde la PC

El archivo general existente es `REALS/.env`. Git lo excluye, aunque OneDrive puede sincronizarlo. El receptor de Windows mantiene DPAPI y el exportador solo lee las tres asignaciones literales de Telegram. Tras rotar el token, actualizá también el valor del archivo local. Evitá enviar el `.env` completo o cargarlo con `source`, porque contiene otros datos.

Desde PowerShell en la raíz, comprobá el formato. Para el traspaso elegí una ruta privada nueva, fuera del repositorio y de OneDrive. La segunda orden de Python escribe un archivo sin cifrar y rechaza sobrescrituras.

```powershell
python -B -m envios.telegram.credencial --comprobar
$destino = Join-Path $HOME ".reals/telegram/telegram.json"
python -B -m envios.telegram.credencial --salida $destino
```

Transferí solo ese JSON por un canal privado al administrador del VPS. Instalalo como `/etc/reals/telegram.json`, fuera del clon, con acceso exclusivo del gestor del servicio. El archivo incluye únicamente al titular. Para mantener la segunda copia de opinión del receptor actual, agregá el objeto `invitado` de forma privada antes de arrancar ambos procesos. La comprobación local valida el formato y no contacta al bot.

## 3. Probar antes de dejarlo en espera

Para que **Aprobar** solicite la publicación directa en Instagram, la página de Facebook y YouTube, ejecutá el [alta única de Postiz](../../../envios/postiz/README.md) con el usuario del servicio. El productor y el receptor deben ver el mismo perfil. Sin esa activación, la revisión sigue siendo privada. Las mismas órdenes de estas unidades sirven para ambas modalidades.

Las siguientes son **plantillas inactivas** para el administrador. Se necesitan dos procesos independientes. El receptor escucha decisiones y `/nota` sin lanzar ediciones por su cuenta. El productor consulta SQLite y duerme cuando no hay cupo. No instalar [el antiguo cron](crontab.example). La entrada [por turno](ejecutar-turno.sh) solo conserva el uso manual de un episodio sin envío.

Base de cada unidad de servicio, duplicada con una sola orden `ExecStart` por archivo. Ajustá `PATH` al directorio que contiene Codex. El servicio y la sesión manual deben resolver el mismo `HOME` y `CODEX_HOME`.

```ini
[Unit]
Description=REALS
After=network-online.target
StartLimitIntervalSec=900
StartLimitBurst=3

[Service]
Type=simple
User=reals
WorkingDirectory=/srv/reals
Environment=PATH=/srv/reals/.venv/bin:/home/reals/.local/bin:/usr/local/bin:/usr/bin:/bin
Environment=PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
LoadCredential=telegram.json:/etc/reals/telegram.json
UMask=0077
Restart=on-failure
RestartSec=90
KillMode=control-group
TimeoutStopSec=120

[Install]
WantedBy=multi-user.target
```

En la sección `[Service]` del **receptor** usá esta línea.

```ini
ExecStart=/srv/reals/.venv/bin/python -B -u -m envios.telegram atender
```

En la del **productor**, empezá por un solo paso y con reinicio desactivado. Son límites iniciales para medir, sujetos a la capacidad libre del VPS.

```ini
Restart=no
Nice=15
CPUQuota=50%
CPUWeight=10
IOWeight=10
MemoryHigh=1400M
MemoryMax=1800M
TasksMax=240
ExecStartPre=/srv/reals/.venv/bin/python -B agentes/minecraft-ia/orquestar.py --comprobar
ExecStart=/srv/reals/.venv/bin/python -B -u agentes/minecraft-ia/orquestar.py --paso --enviar
```

**Ese paso sí puede generar gastos y entregar un video privado.** Medí antes y durante el piloto el tiempo de respuesta de los procesos del instituto, memoria, CPU, almacenamiento, duración de render y uso de los proveedores. Verificá con `systemd-cgtop` y `systemctl show` los límites y el consumo del grupo, incluidos Chromium y FFmpeg. En [systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) `CPUQuota=50%` equivale a media CPU lógica. Si la memoria no alcanza, hay que reservar más margen antes de repetir. No uses la memoria del instituto como margen.

Verificá el reel recibido, el gancho, las manos y las decisiones. Si el piloto es aceptable, en el productor cambiá `--paso` por `--continuo` y conservá solo `Restart=on-failure`. Validá ambas unidades con `systemd-analyze verify` antes de instalarlas. Tras el cambio, recargá systemd y mantené una sola instancia de cada servicio. No combines el servicio con un cron ni un segundo proceso de Codex en espera.

## 4. Operación y recuperación

- **Límites ajustables.** El [perfil](serie.json) propone hasta 6 inicios por día UTC, 9 consultas de modelo y 1.900 caracteres de voz por episodio, 300 s entre episodios y consulta cada 60 s. Los fallos también consumen su reserva. Antes de admitir trabajo en Linux exige 8 GiB de disco libre, 2.048 MiB de memoria disponible y carga media de un minuto de hasta 0,6 por CPU. Son umbrales de admisión. Los límites de proceso se aplican en systemd. Ajustá una copia privada `serie.local.json` con `--perfil` en todas las órdenes de la serie si cambia la capacidad.
- **Pausa.** Crear `agentes/minecraft-ia/resultados/lotes/PAUSA` detiene nuevas admisiones y el envío aún no iniciado al cerrar un render. El receptor sigue atendiendo. Retirá ese archivo para continuar. `--estado` muestra la última consulta guardada, no consulta Telegram.
- **Corte durante un episodio.** El proceso recupera el mismo número y las etapas ya guardadas. Ante un bloqueo, detené el productor y comprobá `serie.json`, `consumo.json`, `revision.md` y los recibos de voz. Ante una solicitud de transcripción sin acuse, verificá su estado en el proveedor antes de repetirla. Una consulta interrumpida entre la respuesta de Codex y su guardado puede consumir otra reserva de las nueve. No borres las reservas. Tras resolver la causa usá un único `--paso --enviar --reanudar` en la unidad de piloto con `Restart=no`, la misma cuenta y controles. Una terminal interactiva no hereda `CREDENTIALS_DIRECTORY` de systemd. Usá también una unidad temporal con el mismo entorno para las comprobaciones del bot del paso 2.
- **Entrega incierta.** Revisá primero la tarjeta y [el procedimiento del bot](../../../guias/bot.md#enviar-una-revisión-solicitada). La recuperación reconoce también la huella del máster. Solo retoma una subida incierta sobre una tarjeta recuperable del mismo destino. Si se perdió el acuse de creación, conciliá la revisión antes de continuar. No cambies de bot ni de base para destrabarla. El sello identifica la base, el bot y ambos destinatarios. Permite rotar el token del mismo bot. La sustitución por una base vacía o el cambio de chat detienen el episodio. Un respaldo antiguo conserva el sello, por eso requiere comparar las tarjetas antes de reiniciar. Si el proceso se interrumpió antes de reservar el envío y la misma base confirma su ausencia, se reutiliza el video listo. Una entrega manual que ocupe el último cupo también conserva el video listo hasta que haya lugar.
- **Dos episodios apartados seguidos.** Se detiene la admisión. Revisá `apartado.json` y el dictamen correspondiente. Una vez corregida la causa, el paso de reanudación admite un nuevo candidato si hay cupo. Una denegación humana no es una falla técnica.
- **Espacio.** Los originales y versiones cerradas nunca se eliminan automáticamente. Archivá resultados verificados y conservá historial, tomas, recibos, decisiones y medios aún en revisión. Hacé respaldo privado antes de cambiar de equipo.
