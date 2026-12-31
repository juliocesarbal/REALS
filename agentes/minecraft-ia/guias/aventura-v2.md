# El último farol · Cómo producimos la aventura de dos minutos

[Agente](../README.md) · [Guion técnico](../produccion/el-ultimo-farol/v02/guion.md) · [Fuentes](../investigacion/README.md) · [Montaje común](../../../reals/montaje.py)

## Cómo sostener el misterio

La primera pregunta es por qué desaparecen faroles cuando llueve. Nara identifica al ladrón enseguida. Lo que tarda en comprender es para quién trabaja. El recorrido permite que el público descubra las pistas con ella.

1. **Mostrar el robo desde la aldea.** La luz cálida se mueve entre la lluvia y la cola blanca. Reservar el primer plano de la estrella para el taller.
2. **Enseñar el oficio.** El martillo, la mecha y los ganchos que traen los vecinos explican por qué Nara reconocería cada farol. La estrella distingue el último.
3. **Conectar las luces del bosque.** Descubrir los faroles de uno en uno antes de revelar el sendero. Evitar que los subtítulos tapen el cambio de dirección.
4. **Seguir la mirada de Nara.** Mostrar el borde del puente antes que la repisa. Bajar el sonido de la tormenta cuando aparece la cría.
5. **Dejar contar los apoyos.** Tres bloques construyen una escalera. El cuarto apoyo es la orilla. Mantener a la vista cómo vuelve el farol al hocico del zorro.
6. **Cerrar desde la puerta.** Repetir la lluvia con menor intensidad y revelar las dos colas bajo la luz. La respuesta al misterio queda en la última imagen.

## Material de entrada

| Material | Uso |
|---|---|
| [Texto](../produccion/el-ultimo-farol/v02/texto.json) y [marcas de la V2](../produccion/el-ultimo-farol/v02/tiempos.json) | 31 intervenciones en dos minutos. Las acciones usan el inicio de las palabras salvo el salto, que se dispara al acabar «¡Saltá!». |
| Voces | Brian CM narra. Antonia interpreta a Nara en las intervenciones 4, 10, 14, 18, 22, 25 y 30. Las marcas de Brian proceden de la transcripción de la toma en español con ElevenLabs. Los [cortes](../produccion/el-ultimo-farol/v02/cortes.json) aplican una velocidad de 1,0679364× a ambas voces para llegar a los dos minutos. |
| Música | El montaje de revisión usa el MP3 de *Numbers*, de TEMPOREX, aportado por Julio. Conservá la fuente sin cambios y la mezcla de voz y efectos por separado. El uso en revisión privada no acredita derechos de publicación. |
| Imagen | [Render de V2](../reals/farol_v2/render.py) con Three.js y WebGL 2. Los modelos y la puesta en escena son propios. |
| Sonido de escena | [Síntesis V2](../reals/sonido_v2.py). Reutiliza los timbres del [motor de efectos](../reals/efectos.py) y calcula las nuevas acciones desde las marcas. La voz y la música se mezclan después. |

Los originales restringidos van en `recursos/privados/el-ultimo-farol/v02/`. Las pistas de trabajo y la película van en `resultados/el-ultimo-farol/v02/`. Conservá el directorio `v01/` y los parámetros de los 43,4 segundos del piloto.

## Reproducir la versión

Desde PowerShell, en la raíz de REALS, usá los comandos siguientes para comprobar el guion y preparar encuadres. Se requieren [las dependencias de Python](../requirements.txt), [Three.js](../package.json) y Chrome o Edge con WebGL 2. La instalación se detalla en el [flujo del agente](flujo.md#reconstruir-el-piloto).

```powershell
Set-Location -LiteralPath agentes/minecraft-ia
python -B -m unittest discover -s tests -p "test_sonido_v2.py"
python -B reals/farol_v2/render.py --prueba 0.1 47.8 119.5 --ancho 360
```

Las muestras se guardan en `resultados/el-ultimo-farol/v02/pruebas/`. Repetí la prueba en los momentos de interés del [guion](../produccion/el-ultimo-farol/v02/guion.md). Si faltan las pistas y la revisión sigue abierta, desde la carpeta del agente ejecutá lo siguiente.

```powershell
python -B reals/farol_v2/render.py
python -B reals/sonido_v2.py
Set-Location -LiteralPath ../..
python -B -m reals.montaje minecraft-ia el-ultimo-farol v02 --voz
python -B -m reals.montaje minecraft-ia el-ultimo-farol v02
```

El render de imagen y los efectos se pueden preparar por separado. Cada uno admite `--reemplazar` antes del cierre si ya existe su pista. Con `revision.mp4` presente, preservá los archivos y prepará las correcciones como versión nueva. El montaje con `--voz` reutiliza tomas locales. Una síntesis nueva con el proveedor podría consumir créditos.

## Qué revisar antes de entregar

- **Continuidad.** Seguí el farol del taller hasta el sendero, del hocico al borde y de la orilla al último plano. Comprobá que el segundo zorro aparezca cuando se ilumina la repisa.
- **Tiempo y espacio.** Esperá 3.600 cuadros a 720 × 1280 y 30 fps. Revisá el arranque de cada frase, el movimiento de la boca de Nara y los cuatro apoyos de la cría. La voz debe terminar antes de que cierre la imagen.
- **Pista de efectos.** El WAV contiene 5.760.000 muestras por canal a 48 kHz, estéreo PCM de 16 bits, con pico de −4 dBFS. Un control común a ambos canales atenúa las roturas más fuertes. La pista de la V2 mide −30,55 dBFS RMS y el fondo de viento y lluvia queda por debajo de −35,8 dBFS RMS. Escuchá el paso del taller al bosque, el silencio relativo al aparecer la cría y los tres arañazos en la puerta. Los dos truenos entran medio segundo después de los destellos.
- **Mezcla.** Hacé una escucha en mono y otra estéreo. La cuenta debe entenderse completa con los tres golpes. El volumen de esta pista sola no garantiza la inteligibilidad del montaje final.
- **Cierre privado.** Registrá los resultados en [pendientes](../PENDIENTES.md). Probá el [flujo de entrega](../../../envios/telegram/README.md) con `--simular` y el archivo de V2. Para una revisión autorizada, conservá la huella del MP4 y verificá ambos acuses por separado. Una respuesta incierta requiere consultar el [estado](../../../guias/bot.md) antes de reintentar.
