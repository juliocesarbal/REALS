# REALS en un servidor Linux

Esta guía se refiere a Roblox IA. Los ejemplos del motor se ejecutan dentro de `agentes/roblox-ia/` y los de gestión del repositorio desde la raíz de REALS. El paquete original se restaura con la [guía de recursos](../recursos/README.md).

Para trasladar el [asistente de correcciones](../../../guias/correcciones.md) habrá que verificar el inicio de sesión de Codex y volver a conectar el MCP de ElevenLabs mediante OAuth en el usuario que vaya a ejecutar el receptor. La conexión se probó en el equipo local. Nunca copiar archivos de sesión, DPAPI ni enlaces de descarga como parte del repositorio. Evitar que dos equipos consuman las actualizaciones del mismo bot.

## Qué se midió localmente

La nueva base V4 renderizó 1.789 cuadros a 1080 × 1920 en 89,7 s con aceleración gráfica en Windows. La prueba de los dos primeros segundos con SwiftShader y `--cpu` produjo 60 cuadros a 540 × 960 en 303,6 s bajo carga y afectó a otros procesos. Las resoluciones, duraciones y cargas fueron distintas. Estos tiempos alertan sobre el coste del render por software y no predicen el rendimiento del VPS.

Para una primera instalación conviene mantener el render 3D en el ordenador con GPU. El VPS podría asumir catálogo, control de archivos y revisión privada una vez que se pruebe con recursos reales. Para medir el servidor, empezar por un fragmento corto con una sola tarea y comprobar consumo y latencia. No hay traslado ni publicación programados.

**Primera prueba recomendada** — Una sola grabación de dos segundos a 540 × 960, con CPU, dentro de una sesión manual. Si el servidor sigue respondiendo y el resultado tiene imagen y voz, probá después una escena compleja en tamaño final. La capacidad de producir cada noche se calcula a partir del tiempo de esos ensayos.

Tomamos como hipótesis 4 vCPU, 8 GB de RAM y 120 GB de disco. Falta confirmar la máquina, el sistema y las cuotas del proveedor. Se verificó el diagnóstico en la computadora local. No se accedió al servidor, desplegó código ni programó tareas. Esta guía propone Linux nativo con un usuario sin privilegios, sin depender de Docker ni de una GPU.

[Diagnóstico de solo lectura](../ops/diagnostico.py) · [Pruebas](../ops/test_diagnostico.py) · [Adaptador del motor](../reals/motor.py) · [Montaje de voz](../reals/sonido.py) · [Aprobación local](../../../guias/simulador.md)

## 1. Separá el código de los archivos privados

| Qué | Cómo llega | Dónde se guarda en Linux |
|---|---|---|
| Archivos propios, investigación, manifiesto y escenas | Revisión elegida del futuro repositorio Git privado | `~/reals/versiones/<commit>/` |
| `mi-canal.zip` de Cimientos IA | Copia original por vía privada o el archivo adjunto a la [entrega 1.1](https://github.com/cimientosiaoficial/mi-canal/releases/tag/v1.1) | `~/reals/recursos/mi-canal.zip` |
| Tomas de ElevenLabs del capítulo | Paquete de 15 archivos por SFTP autenticado, separado de Git | `~/reals/recursos/la-ultima-letra/` |
| Motor preparado y material de trabajo | Los crea cada revisión con el ZIP y sus dependencias | `recursos/privados/mi-canal/` y `.local/` dentro de la revisión |
| Archivos terminados, subtítulos y hojas de revisión | Los genera el equipo de render | `resultados/` dentro de la revisión |

El [autor del motor](https://github.com/cimientosiaoficial/mi-canal) autoriza crear videos monetizados y pide conservar la autoría de su carpeta. El ZIP, los medios, los secretos y las bases locales quedan excluidos por [las reglas de Git](../../../.gitignore). Antes de publicar el repositorio privado revisá `git status --short`, `git diff --cached --stat` y `git ls-files -- recursos/privados/ .local/ .env`. Este último debería quedar vacío. [Git distingue los archivos ignorados de los que ya están registrados](https://git-scm.com/docs/git-check-ignore). Revisá también lo que se incluyó en los commits anteriores si ya hay historial.

La [ficha de locución](../produccion/la-ultima-letra/locucion.json) selecciona `prueba19-2`, `nudo-2`, `pista-2`, `lia2-1` y `final-1`. De cada una se necesitan los sufijos `.mp3`, `.json` y `.words.json`. Un MP3 mezclado por sí solo carece de los tiempos de las palabras de cada toma. El texto de la ficha tampoco permite reconstruir exactamente la interpretación que ya se pagó.

Desde PowerShell en `agentes/roblox-ia/` se puede comprobar el conjunto antes de trasladarlo. El bucle imprime un inventario de integridad compatible con `sha256sum`. Si se usa para una transferencia, guardá esa salida como `SHA256SUMS` en ASCII, aparte de los audios.

```powershell
python -B ops/diagnostico.py --zip "$env:USERPROFILE\Downloads\mi-canal.zip" --tomas resultados/voces
$ficha = Get-Content -Raw -Encoding UTF8 produccion/la-ultima-letra/locucion.json | ConvertFrom-Json
foreach ($parte in $ficha.PSObject.Properties) {
    foreach ($ext in '.mp3', '.json', '.words.json') {
        $nombre = $parte.Value.archivo + $ext
        $suma = Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path 'resultados/voces' $nombre)
        '{0}  {1}' -f $suma.Hash.ToLowerInvariant(), $nombre
    }
}
```

La reproducción local de esas tomas funciona sin credenciales de ElevenLabs, Telegram ni redes. Conservá una copia privada del ZIP, de las cinco tomas con sus tiempos y del resultado final, independiente del Git y del VPS.

## 2. Comprobá el equipo y el acceso

- Usá una cuenta dedicada sin privilegios administrativos para todo el proceso. Python 3.11 o superior, Git, Node LTS 22.12.0 o posterior y npm deben estar en el PATH de esa cuenta. El paquete bloquea `puppeteer-core` en 26.3.0. Comprobá los [requisitos del controlador](https://pptr.dev/guides/system-requirements) y las [versiones LTS de Node](https://nodejs.org/en/download).
- En Debian estable hay paquetes de [Chromium](https://packages.debian.org/stable/chromium), [su entorno de aislamiento](https://packages.debian.org/stable/chromium-sandbox) y [FFmpeg](https://packages.debian.org/stable/ffmpeg). Si faltan, corresponde instalarlos con la administración del servidor antes de seguir. Se puede elegir otro binario compatible mediante `REALS_BROWSER` o `REALS_FFMPEG`, con rutas absolutas a programas de confianza. La presencia del archivo no confirma la compatibilidad real, que se comprueba con el render.
- Para el Git privado proponemos una [clave de despliegue de solo lectura](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) limitada a ese repositorio. En el primer acceso contrastá la [huella del servidor SSH de GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) por un canal de confianza. No pongas tokens en las URL.
- El servidor HTTP del motor usa el bucle local. Mantenerlo sin exposición pública evita compartir las escenas y el audio de trabajo. Durante la grabación usa `127.0.0.1:8795`. Las capturas y revisiones eligen un puerto local libre.

Una vez que exista el repositorio autorizado, estos comandos de Bash sirven para la primera copia. Reemplazá `ORGANIZACION/REPOSITORIO` por su ubicación real. Ejecutá los bloques por separado, en la misma terminal, y detenete si falla un paso.

```bash
umask 077
BASE="$HOME/reals"
mkdir -p "$BASE/versiones" "$BASE/recursos/la-ultima-letra"
git clone --no-checkout git@github.com:ORGANIZACION/REPOSITORIO.git "$BASE/git"
git -C "$BASE/git" log -1 --format='%H %s' origin/main
```

Revisá el identificador completo y contrastalo con la versión aprobada en la computadora de origen. Usá ese identificador en la siguiente orden. [Git worktree](https://git-scm.com/docs/git-worktree) permite mantener una carpeta por versión y regresar al estado anterior sin sobrescribir una producción.

```bash
REV=REEMPLAZAR_POR_EL_HASH_COMPLETO_APROBADO
git -C "$BASE/git" worktree add --detach "$BASE/versiones/$REV" "$REV"
cd "$BASE/versiones/$REV/agentes/roblox-ia"
git rev-parse HEAD
python3 --version
node --version
npm --version
df -h . /tmp /dev/shm
free -h
```

## 3. Verificá las entradas y prepará el motor

Con los archivos privados ya en su sitio, se puede ejecutar `(cd "$BASE/recursos/la-ultima-letra" && sha256sum --check SHA256SUMS)` si se guardó el inventario. Verificá las sumas contra la copia de origen antes de utilizar el paquete.

```bash
ZIP="$BASE/recursos/mi-canal.zip"
TOMAS="$BASE/recursos/la-ultima-letra"
python3 -B ops/diagnostico.py --zip "$ZIP" --tomas "$TOMAS"
python3 -B -m unittest discover -s ops -p 'test_*.py'
```

`[FALTA]` produce un código de salida 1. `[AVISO]` indica una recomendación o una herramienta opcional. Sin los dos argumentos se comprueba solo el entorno. El diagnóstico inspecciona los [codificadores y filtros de FFmpeg](https://ffmpeg.org/ffmpeg.html), el ejecutable del navegador, la versión de Node y los archivos indicados. En Linux estima CPU y memoria con la afinidad visible, `MemAvailable` y las cuotas de [cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html). Es una fotografía del momento. La verificación de voces comprueba presencia, identificadores y estructura de las marcas. El inventario SHA-256 aporta la comparación de bytes.

El archivo `mi-canal.zip` debe coincidir con `c9693b83e8bd607f3c8b187d46c282bcd77a7baaf2b4b5a065c05501cdd8d3f9`. Descargá el adjunto de la entrega, porque el ZIP de código fuente de GitHub tiene otro contenido. El comando `verificar --zip` extrae la base si aún falta y contrasta sus archivos con [el manifiesto](../investigacion/base-original.json).

```bash
python3 -m reals.motor verificar --zip "$ZIP"
python3 -m reals.motor preparar
python3 -m reals.sonido --tomas "$TOMAS"
```

La preparación requiere acceso saliente al registro de npm para los paquetes que falten. Ejecuta [`npm ci`](https://docs.npmjs.com/cli/v11/commands/npm-ci/) con el archivo de bloqueo y scripts de instalación desactivados. Prepará una sola vez cada revisión, en ausencia de un render en curso. El montaje de voz reconstruye la narración, los tiempos, el SRT y los dos efectos de nudillos. Si faltan las voces, todavía podés probar `01-elevador` con el audio del paquete original, omitiendo el paso de sonido.

## 4. Medí primero un fragmento

La opción `--cpu` solicita [ANGLE con SwiftShader](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md) para representar WebGL con CPU. Usá solo escenas propias o revisadas. Si aparece `No usable sandbox`, verificá usuario, paquete Chromium y políticas de la distribución según la [guía de Puppeteer](https://pptr.dev/troubleshooting). Conservá el aislamiento del navegador.

```bash
HISTORIA=la-ultima-letra
python3 -m reals.motor foto --cpu --historia "$HISTORIA" --alto 960 --t 0.8,25.2,40.2,56.5
time python3 -m reals.motor grabar --cpu --historia "$HISTORIA" --alto 960 --de 0 --a 2 --salida resultados/muestra-01.mp4
time python3 -m reals.motor grabar --cpu --historia "$HISTORIA" --alto 1920 --de 35 --a 45 --salida resultados/golpes-01.mp4
```

Escuchá los dos golpes y los tres de respuesta en el segundo recorte. Mirá que el indicador sea legible, la mano toque la mesa y la silla se mueva. Un video recortado tiene una duración diferente de la voz completa, así que reservá la revisión integral para el máster.

| Decisión de operación | Umbral propuesto para la primera prueba |
|---|---|
| Paralelismo | Un solo render en la máquina. Evitar compilar otro capítulo en la misma carpeta mientras se genera voz o video. |
| Memoria | Empezar con unos 4 GiB libres para probar. Observar el consumo durante el fragmento. Si el margen cae a 1 GiB o hay intercambio sostenido, frenar y revisar recursos antes del máster. |
| Disco | Reservar 12 GiB libres en el volumen del proyecto. Revisar también el temporal, `/dev/shm` y el destino de las copias. |
| Tiempo | Dividir los segundos reales del segundo recorte entre diez y multiplicar por 59,63 para una primera estimación del piloto. Repetir con otras escenas si el margen es estrecho. |

Son recomendaciones iniciales para este VPS supuesto. El límite actual del [adaptador](../reals/motor.py) es de dos horas por ejecución del motor y treinta minutos por llamada de protocolo del navegador. Si un fragmento ya extrapola más allá de esos límites, empezá por medir a menor altura para elegir entre otro equipo y una revisión de la estrategia de render. La medición en Windows con GPU carece de valor predictivo para este servidor.

## 5. Revisá el máster y conservá la versión

```bash
VIDEO=resultados/La-ultima-letra.mp4
time python3 -m reals.motor grabar --cpu --historia "$HISTORIA" --alto 1920 --salida "$VIDEO"
python3 -m reals.motor revisar --cpu --historia "$HISTORIA" --video "$VIDEO"
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,sample_rate,channels:format=duration,size -of json "$VIDEO"
sha256sum "$VIDEO"
```

Los comandos presuponen un nombre de salida libre. Si el archivo existe, elegí una nueva versión. [`ffprobe`](https://ffmpeg.org/ffprobe.html) permite comprobar H.264 a 1080 × 1920, 30 fps, AAC estéreo a 48 kHz y duración próxima a 59,63 s. Si falta esa utilidad, `ffmpeg -hide_banner -i "$VIDEO" -f null -` decodifica las pistas y muestra sus datos. Abrí `resultados/la-ultima-letra/revisar/la-ultima-letra.md` y las hojas numeradas. Registrá el commit, tiempo de render, versiones, recuento de avisos y SHA-256 del MP4. Si cambian los bytes del archivo, la [aprobación](../../../guias/telegram.md) corresponde a una nueva versión.

Para una actualización, usá `git -C "$BASE/git" fetch origin main`, comprobá el nuevo identificador y repetí la preparación en otra carpeta. Si falla, regresá al directorio anterior y verificá allí `git rev-parse HEAD` y la suma del MP4 conservado. Cada versión guarda sus propios archivos de trabajo. Conservá la base de decisiones y los originales privados junto con sus copias de seguridad. Retirá únicamente materiales temporales identificados después de validar las copias.

**Fin del procedimiento manual.** Las credenciales, la programación nocturna y los envíos a redes quedan fuera de este ensayo. Las [rutas por plataforma](../../../guias/redes.md) y la [simulación sin conexión](../../../guias/simulador.md) se pueden estudiar por separado.
