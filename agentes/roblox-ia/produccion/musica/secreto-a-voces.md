# Secreto a voces

**V3 · prueba de sonido de «La última letra» · sin seleccionar para la serie**  
[Escuchar toma original](../../resultados/musica/Secreto-a-voces.mp3) · [Ver montaje V3](../../resultados/La-ultima-letra-serie.mp4) · [Datos y curva de volumen](secreto-a-voces.json) · [Catálogo musical](README.md)

Es una grabación generada por texto. Ninguno de los dos audios de TikTok se utilizó como entrada. Esta toma no identifica ni reproduce de forma verificada el fondo que pidió Julio.

## Registro de la toma

| Dato | Valor |
|---|---|
| Creación | 2026-12-31 03:04:43 UTC |
| Servicio | ElevenCreative por MCP · ElevenLabs Music v2.5 · `eleven_music_v2_5` |
| Generación | `7Ll9ORtveffFR78PehRY` · [Lienzo del episodio](https://elevenlabs.io/app/flows/nEl3dkMIl0nPu7ESedVU) |
| Ajustes | `instrumental=true` y `lyrics_type=instrumental` · 64 s solicitados |
| Archivo recibido | 63,960 s · MP3 estéreo · 48 kHz · 192 kb/s nominales · 1.553.362 bytes |
| Estimación previa | 800 créditos |
| Registro al terminar | 480 créditos · 9,6 centavos de USD según el proveedor |
| Promoción | El conector indicó 50 % ya incluido en los precios de música. Comprobar el cargo final en la cuenta antes de contabilizarlo. |

SHA-256 del MP3 `2df5a17c14d963ef3698b38efe8dff174f5aadbe098fd9ca6e2b8a3c1731f40d`.  
SHA-256 de la película `e0c107e42fb4b357700fe7766641f39cc15849486e0ab726a03d39561b7d1808`.

## Qué se escucha y qué se editó

Se oye un pulso grave con ataques breves de madera afinada y una segunda voz instrumental más aguda. La textura cambia alrededor de los segundos 21 y 43. La medida de los ataques es compatible con 90 pulsos por minuto. Se corta el último tramo del original para entrar en la duración del episodio. Los cinco golpes y los últimos susurros mandan en la mezcla.

### Ensayo de repetición

El [corte WAV](../../resultados/musica/Secreto-a-voces-bucle.wav) tiene 2.047.406 muestras por canal a 48 kHz, equivalentes a 42,654292 s y 16 compases a unos 90,026 BPM. El primer pulso del corte empieza en la muestra 128.000 del MP3 decodificado. Un fundido de 11.856 muestras une el final con el tramo anterior al inicio. La diferencia máxima entre muestras consecutivas en la unión es 0,000662 a escala completa, igual a la transición natural de la toma. Se comprobó por escucha en una prueba de 98,586 s. La conversión a PCM de 24 bits conserva los cortes al repetirlos, sin recuperar información perdida en la compresión.

SHA-256 del WAV `968068e533b2c4b9819335b56114aabcee8d974af41c432988a7bc6c8c54cd0f`. El comando `python -m reals.bucle` requiere una salida nueva. El montaje V3 usa el MP3 completo como fuente, sin repetir ningún compás.

## Puntos de mezcla

| Tramo | Tratamiento |
|---|---|
| 0–35,5 s | Ambiente tras el narrador, con reducción de hasta 2,5 dB cuando habla. |
| 35,5–37,31 s | Retirada progresiva antes de tocar la mesa. |
| 37,31–40,975 s | Silencio completo del fondo. Permanecen voz y golpes en 37,55 · 37,90 · 40,14 · 40,40 · 40,66 s. |
| 40,975–47,55 s | Vuelve la música al recordar la contraseña y a Lía. |
| 47,55–48,91 s | Menos acompañamiento bajo la voz de Lía. |
| 48,91–59,633 s | Se abre espacio a la última frase y a la cola de efectos. |

El fondo tratado midió **−27,9 LUFS**. El MP4 final marcó **−15,4 LUFS integrados** y **−1,7 dBTP**. Se compararon las huellas del flujo H.264 antes y después. Los 1.789 fotogramas se conservaron. Las cifras de la mezcla se midieron después de la codificación AAC.

## Instrucción original enviada al modelo

> Catchy original quirky mystery instrumental for brisk short-form storytelling, 90 BPM in 4/4, close dry marimba plucks bouncing against a muted pizzicato bass, featherlight brushed ticks and an airy glassy keyboard answer over a warm soft synth bed. Start straight on the hook, sly and curious with a slightly eerie edge, a very even pulse and plenty of space in the center for rapid dialogue, no singing, speech, drops, heavy drums or cinematic crescendos. Play 24 bars in three related eight-bar phrases, a subtle darker variation in the middle, then return to the first texture and roll straight back to beat one for a seamless loop with no fade or final flourish.

## Procedencia y uso

El [anexo de ElevenLabs](https://elevenlabs.io/music-terms) vincula el uso al plan y al destino. Falta documentar el plan efectivo de la cuenta al generar la toma. Ver [licencia y límites](../../guias/licencia-eleven-music.md) y [análisis de los audios solicitados](../../investigacion/cuentas/creditos-musica.md). No se atribuye exclusividad ni ausencia garantizada de reclamaciones.

Para repetir esta mezcla local sobre un nombre nuevo, usar `python -m reals.mezcla --ficha produccion/musica/secreto-a-voces.json --salida resultados/comprobacion-V3.mp4`. El programa compara las huellas antes de comenzar y no consume créditos.
