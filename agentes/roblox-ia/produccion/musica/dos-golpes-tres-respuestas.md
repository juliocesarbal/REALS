# Dos golpes, tres respuestas

**V2 · prueba de sonido de «La última letra» · sin seleccionar para la serie**  
[Escuchar toma original](../../resultados/musica/Dos-golpes-tres-respuestas.mp3) · [Ver montaje V2](../../resultados/La-ultima-letra-musica.mp4) · [Datos y curva de volumen](dos-golpes-tres-respuestas.json) · [Catálogo musical](README.md)

Es una grabación generada por texto. Ninguno de los dos audios de TikTok se utilizó como entrada. Esta toma no identifica ni reproduce de forma verificada el fondo que pidió Julio.

## Registro de la toma

| Dato | Valor |
|---|---|
| Creación | 2026-12-31 02:57:58 UTC |
| Servicio | ElevenCreative por MCP · ElevenLabs Music v2.5 · `eleven_music_v2_5` |
| Generación | `GeB7vNtxRMCntr6r3ynz` · [Lienzo del episodio](https://elevenlabs.io/app/flows/nEl3dkMIl0nPu7ESedVU) |
| Ajustes | `instrumental=true` y `lyrics_type=instrumental` · 59,633 s solicitados |
| Archivo recibido | 59,640 s · MP3 estéreo · 48 kHz · 192 kb/s nominales · 1.449.682 bytes |
| Estimación previa | 745,4125 créditos |
| Registro al terminar | 447,2475 créditos · 8,94495 centavos de USD según el proveedor |
| Promoción | El conector indicó 50 % ya incluido en los precios de música. Comprobar el cargo final en la cuenta antes de contabilizarlo. |

SHA-256 del MP3 `1d7517fbc2eac69a7c7b7468da8b913d8c22963f985eca40f57ac6b44f440d3c`.  
SHA-256 de la película `c5ab53a50db3b9431c177860c0735e6b1155e8af1f1ba923af954cfd690578d0`.

## Qué se escucha y qué se editó

El piano repite una figura corta en la apertura. Alrededor del segundo 20 entra un patrón rítmico de cuerdas. La toma sigue sonando entre los segundos 37 y 41 a pesar de la pausa solicitada. La pausa de la película se hizo al mezclar. Cerca del segundo 50 queda el piano y el último ataque se extingue antes de terminar el plano.

Entre dos mezclas de esta grabación, la segunda levantó ligeramente los pasajes de piano para que se oyeran mejor bajo las voces. Conserva el silencio de la contraseña y baja las cuerdas bajo la pregunta de Lía. La evaluación de escucha no permite certificar el tempo, la tonalidad ni los instrumentos exactos pedidos al modelo.

## Puntos de mezcla

| Tramo | Tratamiento |
|---|---|
| 0–35,5 s | Ambiente tras el narrador, con reducción de hasta 2,5 dB cuando habla. |
| 35,5–37,31 s | Retirada progresiva antes de tocar la mesa. |
| 37,31–40,975 s | Silencio completo del fondo. Permanecen voz y golpes en 37,55 · 37,90 · 40,14 · 40,40 · 40,66 s. |
| 40,975–47,55 s | Vuelve la música al recordar la contraseña y a Lía. |
| 47,55–48,91 s | Menos acompañamiento bajo la voz de Lía. |
| 48,91–59,633 s | Se abre espacio a la última frase y a la cola de efectos. |

El fondo tratado midió **−27,4 LUFS**. El MP4 final marcó **−15,2 LUFS integrados** y **−1,8 dBTP**. Se compararon las huellas del flujo H.264 antes y después. Los 1.789 fotogramas se conservaron. Las cifras de la mezcla se midieron después de la codificación AAC.

## Instrucción original enviada al modelo

> Original intimate cinematic chamber underscore, 96 BPM, an instantly intriguing two-note felt piano call answered by three soft celesta tones, nimble pizzicato viola and a rounded low pulse in a minor key, playful but slightly uncanny. From 18 seconds thin the plucks into suspended strings and soft pulsing cello, gathering quiet tension until 35 seconds, then dissolve into near silence from 37 to 41 seconds. At 42 seconds let the motif bloom into a tender luminous major harmony with warm legato strings, release to one delicate piano cadence by 57 seconds with two seconds of natural room decay, clean spacious stereo and lots of space for dialogue, strictly instrumental, no voices, drums, sound effects or trailer hits.

## Procedencia y uso

El [anexo de ElevenLabs](https://elevenlabs.io/music-terms) vincula el uso al plan y al destino. Falta documentar el plan efectivo de la cuenta al generar la toma. Ver [licencia y límites](../../guias/licencia-eleven-music.md) y [análisis de los audios solicitados](../../investigacion/cuentas/creditos-musica.md). No se atribuye exclusividad ni ausencia garantizada de reclamaciones.

Para repetir esta mezcla local sobre un nombre nuevo, usar `python -m reals.mezcla --ficha produccion/musica/dos-golpes-tres-respuestas.json --salida resultados/comprobacion-V2.mp4`. El programa compara las huellas antes de comenzar y no consume créditos.
