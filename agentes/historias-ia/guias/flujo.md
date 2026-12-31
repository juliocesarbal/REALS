# De la pista visual al corte de revisión

## Formato vigente de dos minutos

Para boxeo, ciclismo, caminatas y nevados, abrí con una [pregunta y una señal visible](deportes.md#cómo-abrir-la-próxima-historia). Consultá las [historias de montaña](../investigacion/montana-relatos.md) y el [ejemplo con tarjetas de los jueces](relato-deportivo.md). Usá la [biblioteca de Julio](../../../guias/musica.md) para el fondo. El mezclador ya aplica el nivel del 80 %.

Consultá la [guía de montaje](deportes.md) y el [catálogo para corregir desde Telegram](retoques.md). Los episodios nuevos usan grabaciones musicales existentes de procedencia comprobada. La locución de ElevenLabs marca los cortes de imagen y los subtítulos. Guardá las pistas separadas y la versión sin música. [Compará las ediciones](../../../guias/revision.html#el-tercer-golpe) antes de cerrar la revisión.

## Método del piloto corto

[Historias IA](../README.md) · [Método compartido](../../../guias/flujo.md) · [Guion del piloto](../produccion/el-tercer-golpe/guion.md)

1. **Elegí la pregunta del relato.** Compará las [referencias](../investigacion/README.md) con las [piezas adicionales](../investigacion/comparables.md). Anotá qué se pudo observar de cada una y qué queda como hipótesis de montaje.
2. **Diseñá un gesto reconocible.** En este caso, Nico adelanta el hombro antes de lanzar dos golpes. La tercera vez, el hombro se adelanta y el guante queda atrás. Darío reacciona como si la mano fuese a llegar.
3. **Fijá la narración.** Conservá el [texto](../produccion/el-tercer-golpe/texto.json) en orden, la toma de voz y sus marcas por frase y palabra. Si varía la duración, repetí la alineación antes del render. Usá la misma versión de [las marcas](../reals/marcas.py) para imagen y sonido.
4. **Renderizá sin publicar.** Guardá por separado imagen limpia, voz y efectos. El sonido de los guantes tiene que coincidir con la animación. El roce del tercer amague deja espacio al narrador.
5. **Controlá el corte.** Miralo una vez sin audio para comprobar el gesto y los subtítulos. Escuchalo después para revisar la pronunciación de los nombres, las pausas, la campana y la reacción de la tribuna. Comprobá la continuidad de las posiciones, los guantes y el color de las esquinas. Frená el cierre si cambia quién conecta la derecha o si al tercer amague se oye un impacto.
6. **Registrá la versión.** Actualizá [pendientes](../PENDIENTES.md) y comprobá el MP4 de revisión antes de solicitar una entrega.

## Reproducir el piloto en el equipo de trabajo

Las órdenes siguientes parten de la raíz de REALS en PowerShell. Se requieren [las dependencias locales](../requirements.txt), las [fuentes y tomas originales](../recursos/README.md), el [cronometraje](../produccion/el-tercer-golpe/tiempos.json) y los [cortes de voz](../produccion/el-tercer-golpe/cortes.json). Para repetir el proceso desde cero, restaurá los medios privados en una copia de trabajo que todavía no tenga estos resultados.

```powershell
python -B -m reals.montaje historias-ia el-tercer-golpe v01 --voz
Push-Location -LiteralPath agentes/historias-ia
python -B -m reals.motor --muestras
python -B -m reals.motor
python -B -m reals.efectos
Pop-Location
python -B -m reals.montaje historias-ia el-tercer-golpe v01
```

[El motor de imagen](../reals/motor.py) usa Pillow y FFmpeg. Con `--muestras` produce veinte controles de cámara antes de exportar la animación. [El motor sonoro](../reals/efectos.py) usa NumPy y SciPy. Con las entradas ya restauradas, estos pasos trabajan en local. La síntesis de una nueva locución se gestiona aparte y puede consumir créditos.

El módulo de efectos protege los WAV existentes. Para una corrección, ejecutá `python -B -m reals.motor --directorio resultados/el-tercer-golpe/v02` y `python -B -m reals.efectos --version v02` desde la carpeta del agente. Usá también `v02` en ambos pasos de montaje desde la raíz. Si conservás las tomas, compará las huellas de voz y subtítulos con la revisión anterior.

## Comprobación previa de la entrega

Desde la raíz, verificá la [copia final](../resultados/README.md) sin enviar mensajes. El ejemplo utiliza la huella calculada sobre el archivo revisado.

```powershell
$archivo = 'agentes/historias-ia/resultados/el-tercer-golpe/v01/revision.mp4'
$huella = (Get-FileHash -LiteralPath $archivo -Algorithm SHA256).Hash.ToLowerInvariant()
python -B -m envios.telegram finalizar historias-ia $archivo --titulo "El tercer golpe · V1" --sha256 $huella --simular
```

Para la revisión privada autorizada, coordinación usa [la interfaz común](../../../envios/telegram/README.md) con la misma huella y sin la opción de simulación una sola vez. Los motores nunca acceden a los destinatarios ni a sus claves. Si un acuse resulta incierto, consultá el [procedimiento del bot](../../../guias/bot.md) antes de reintentar. Los botones de decisión y de opinión pertenecen a dos personas distintas.
