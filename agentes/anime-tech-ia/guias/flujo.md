# De una duda cotidiana a una explicación en píxeles

## Formato vigente de dos minutos

Consultá la [guía de montaje](aula.md) y el [catálogo para corregir desde Telegram](retoques.md). Los episodios nuevos usan grabaciones musicales existentes de procedencia comprobada. La locución de ElevenLabs marca los cortes de imagen y los subtítulos. Guardá las pistas separadas y la versión sin música. [Compará las ediciones](../../../guias/revision.html#donde-quedo-mi-dibujo) antes de cerrar la revisión.

## Método del piloto corto

[Volver al agente](../README.md) · [Etapas compartidas](../../../guias/flujo.md)

## Diseñar el episodio

1. Elegí una sola pregunta. En el piloto, la cara de Michi sigue en el archivo al reabrirlo y faltan los bigotes. Mostrar esa diferencia da un motivo para aprender qué hace la RAM.
2. Separá las [referencias visuales](../investigacion/README.md) de las [fuentes sobre tecnología](../investigacion/comparables.md). Para cada afirmación anotá qué puede cambiar según el equipo o la aplicación. La paginación y el autoguardado cumplen funciones distintas.
3. Escribí una intervención por acción en [texto.json](../produccion/donde-quedo-mi-dibujo/texto.json). En el [guion](../produccion/donde-quedo-mi-dibujo/guion.md) vinculá cada acción con una pose, un objeto principal y una consecuencia audible o visible. Distinguí los momentos de sorpresa, explicación y demostración.
4. Conservá el objeto mientras cambia el escenario. En este episodio, el mismo dibujo aparece en el monitor, en la memoria de trabajo y en el disco. Cuando la pantalla muestre una operación compleja, dejá visible el trayecto entero.
5. Fijá la locución y las marcas de frases y palabras antes de afinar los movimientos. Revisá cómo suena «RAM» y comprobá que cada aparición de los bigotes coincida con la frase correcta. Dibujar y guardar tienen señales sonoras distintas.

## Reproducir el piloto

Usá Python 3.13 con las [dependencias](../requirements.txt) instaladas. Restaurá la [hoja de la presentadora, la locución y la música](../recursos/README.md). Los pasos de producción usan recursos locales. Una nueva lámina o una toma nueva requieren una generación aparte y pueden consumir créditos.

Desde la raíz de REALS, reconstruí la voz con los [cortes de la toma](../produccion/donde-quedo-mi-dibujo/cortes.json). Las marcas de [tiempos.json](../produccion/donde-quedo-mi-dibujo/tiempos.json) coordinan imagen, subtítulos y efectos.

```powershell
python -B -m reals.montaje anime-tech-ia donde-quedo-mi-dibujo v01 --voz
```

Desde `agentes/anime-tech-ia/`, comprobá los cuadros de la [plancha de control](../resultados/donde-quedo-mi-dibujo/v01/control.png) antes de producir la secuencia.

```powershell
python -B -m reals.motor --muestra
python -B -m unittest discover -s tests
python -B -m reals.motor
python -B -m reals.efectos
```

Los dos últimos pasos producen la imagen muda y la pista de efectos de V01. Conservá los originales de una versión ya revisada. Para una segunda versión, agregá `--version 2` tanto a `reals.motor` como a `reals.efectos` y usá `v02` en las órdenes de voz, montaje y simulación.

Desde la raíz de REALS, integrá la voz, el fondo instrumental, los efectos y los subtítulos. La segunda orden comprueba la entrega sin subir el archivo.

```powershell
python -B -m reals.montaje anime-tech-ia donde-quedo-mi-dibujo v01
python -B -m envios.telegram finalizar anime-tech-ia agentes/anime-tech-ia/resultados/donde-quedo-mi-dibujo/v01/revision.mp4 --titulo "¿Dónde quedó mi dibujo? · V01" --simular
```

## Aceptar o devolver el montaje

| Control | Prueba |
|---|---|
| Comprensión sin audio | Pausá en la comparación entre disco y RAM. Es posible señalar dónde está guardada la cara y dónde se están editando los bigotes. La paginación se reconoce como un movimiento temporal de datos. |
| Continuidad | Verificá la misma cara de Michi al reabrir el archivo. En la reparación final, cada trazo nuevo va seguido de un guardado. |
| Legibilidad | Mirá a tamaño de móvil el cuadro de 720 × 1280. Confirmá contornos nítidos, gestos inequívocos y rótulos libres. La banda entre el 74 % y el 85 % de la altura queda reservada para subtítulos. |
| Audio y sincronía | Escuchá con auriculares y luego en mono. La voz se entiende sobre el maullido, el apagado y las dos confirmaciones. El WAV de efectos es estéreo, PCM de 16 bits a 48 kHz, con pico de −4 dBFS y ambiente inferior a −31 dBFS RMS. |
| Revisión local | Comprobá duración, ausencia de cortes, subtítulos completos, voz y dos canales de audio en el MP4. Registrá la huella de la versión controlada y cualquier observación en [pendientes](../PENDIENTES.md). |

Una vez superados los controles, la coordinación puede cerrar una revisión autorizada mediante el [módulo común](../../../envios/telegram/README.md). Ante un acuse incierto, seguí el [procedimiento de comprobación](../../../guias/bot.md) antes de repetir la entrega.
