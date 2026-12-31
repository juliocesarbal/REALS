# El tren de la lluvia · Apertura de anime en ASCII

[ASCII IA](../README.md) · [Guion y planos](../produccion/el-tren-de-la-lluvia/guion.md) · [Motor de la apertura](../reals/apertura/motor.py) · [Controles compartidos](../../../guias/flujo.md)

La apertura dura **120 segundos** a 30 cuadros por segundo. En la parte superior, 144 columnas por 110 filas de caracteres forman una imagen de 720 × 990 píxeles. La consola inferior ocupa 720 × 290. El montaje completo sale en vertical a 720 × 1280. El piloto [Flor de señal](../produccion/flor-de-senal/guion.md) conserva su propio motor de veinte segundos.

## Montaje

1. Prepará un WAV autorizado de 120 segundos en `resultados/el-tren-de-la-lluvia/v01/musica.wav`. Conservá el original en `recursos/privados/`. Para cambiar el corte de música, prepará otra versión con su propia pista.
2. El [analizador](../reals/apertura/consola.py) mide la entrada de energía en cada frecuencia. Busca la periodicidad de esos ataques en ventanas de veinte segundos solapadas cada diez. Estima un tempo para la pieza y calcula graves, medios, agudos, energía, acento y fase de pulso por cuadro. Los movimientos responden a los niveles reales aun cuando el pulso sea menos marcado.
3. El motor convierte cada toma en [caracteres](../reals/apertura/tinta.py) y superpone 64 columnas de código que caen a distintas velocidades. Las gotas laterales tienen más contraste para dejar libre la acción central. La intensidad de cada plano se combina con los agudos y los ataques del audio.
4. La consola lee la función `cuadro` del [motor](../reals/apertura/motor.py). Muestra seis líneas por vez y avanza cada dos pulsos. El pez dorado marca la pestaña. Abajo se ven las tres bandas de sonido, el conteo de glifos de la imagen y el tiempo transcurrido.
5. La salida `imagen.mp4` contiene solo video. Usá el mismo WAV de análisis para la mezcla de la versión. Si cambiás la pista, repetí el cálculo y el render para conservar la sincronía.

## Reproducción en el equipo de edición

Desde la raíz de REALS, entrá al agente. Usá las [dependencias de la línea](../requirements.txt) y la fuente Consolas o DejaVu Sans Mono en redonda y negrita. Las pruebas de consola funcionan sin música. Las muestras y la película requieren el WAV de la versión.

```powershell
Set-Location -LiteralPath agentes/ascii-ia
python -B -m unittest discover -s tests -p "test_terminal.py"
python -B -m reals.apertura.motor --version v01 --muestra
python -B -m reals.apertura.motor --version v01 --procesos 2
```

Las hojas `planos-*.jpg` permiten repasar los cortes antes de generar los 3600 cuadros. La opción `--procesos` admite de uno a cuatro hilos de trabajo. Cuando ya exista una copia de imagen en la carpeta, usá el siguiente número libre en ambos comandos.

## Audio de montaje de la V1

El WAV estéreo de trabajo tiene 5 760 000 muestras por canal a 48 kHz y 16 bits. FFmpeg midió −13,6 LUFS integrados, 8,1 LU de rango y −3,5 dBTP. La mezcla enlaza las dos secciones con un fundido cruzado entre 55,94 y 56,06 s. En torno a esa unión se comprobaron la continuidad de las muestras y la ausencia de un hueco de silencio.

La estimación global del analizador para esta copia fue de 120,1 pulsos por minuto. El [montaje](../reals/apertura/montaje.py) define los tiempos nominales de cada plano. El motor busca los acentos de la grabación en una ventana de cinco cuadros a cada lado del corte nominal. La consola y el audio conservan su propio reloj.

Huella SHA-256 del WAV analizado · `fc79e2fdb0c62071d3cc8052fe52438d68576f51d890481adcebdad8aa2f70b4`.

## Revisión

- Compará un primer plano de los personajes, un plano general y una transición con lluvia intensa a 360 × 640. Comprobá que el gesto y la silueta del pez sobrevivan a la reducción.
- Controlá que la consola muestre las líneas completas, el nombre del plano y la progresión del tiempo. Al escuchar, revisá varios ataques de batería junto a los cambios de brillo y al medidor inferior.
- Decodificá la versión con sonido y comprobá que incluya 3600 cuadros y audio durante los dos minutos. Revisá también la copia móvil comprimida. Los caracteres finos se pueden perder con la compresión.
- Registrá la huella y los resultados en [pendientes](../PENDIENTES.md). La [entrega privada](../../../envios/telegram/README.md) se gestiona desde la raíz del proyecto después del control de la versión autorizada.
