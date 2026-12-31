# La última letra · V4 con Numbers

[Ver la mezcla privada](../../resultados/La-ultima-letra-V4-Numbers.mp4) · [Oír el MP3 aportado](../../resultados/musica/Numbers-aporte.mp3) · [Ver la base sin fondo musical](../../resultados/La-ultima-letra-V4.mp4) · [Curva de volumen](numbers-v4.json)

**Referencia elegida para la serie.** El 31 de diciembre de 2026 Julio confirmó que le encantó el resultado y pidió conservarlo como guía. Se usó la grabación adjunta de *Numbers* de TEMPOREX, identificada por Julio con la [introducción instrumental en bucle publicada por an](https://www.youtube.com/watch?v=ecvbCDTcAco). Todo el fondo procede del archivo aportado. No se generó música nueva y no se consumieron créditos adicionales. Las voces de Nico y Lía son las [tomas de ElevenLabs](../la-ultima-letra/locucion.json) elegidas para la primera edición.

El original mide 7.385.338 bytes y dura unos 184,63 s. Es un MP3 estéreo de 44,1 kHz y 320 kb/s, con sonoridad de −16,3 LUFS y pico verdadero de −4,9 dBTP. Se conservaron el archivo original y una copia de trabajo idéntica. El montaje usa los primeros 59,633 s a velocidad y tono originales. La propia grabación ya repite la introducción.

## Lo que se escucha en cada tramo

| Segundo | Imagen o diálogo | Tratamiento del fondo |
|---|---|---|
| 0–6,4 | Nico enuncia la regla y adelanta el último borrado | El motivo entra desde la primera frase y retrocede al explicar qué ocurre si miente. |
| 6,4–23,3 | La memoria, la broma del agua y la pregunta de la maestra | El nivel se recupera entre frases. Baja al preguntar por el pan y vuelve a subir cuando desaparece la C. |
| 23,3–35,6 | Pupitre, dibujo y pérdida de la I | El pulso sigue debajo de la pista visual. Se retira cuando a Nico solo le queda la N. |
| 35,6–40,975 | La contraseña en la mesa | El fondo se desvanece hasta quedar en silencio de 37,310 a 40,975 s. Los dos golpes suenan a 37,55 y 37,90 s. Las respuestas caen a 40,14, 40,40 y 40,66 s. La frase de Nico sigue audible en medio. |
| 40,975–47,55 | Reconocimiento de Lía | La entrada acompaña el reinicio natural de la frase musical y la exclamación de Nico. |
| 47,55–59,633 | Pregunta de Lía y confesión | El volumen cede bajo la voz de Lía y la respuesta íntima. El fundido termina en 59,54 s para que cierre el efecto final. |

Se redujeron graves por debajo de 54 Hz y se abrió espacio a la voz en 230 Hz y 2,2 kHz. Sobre la curva manual se atenúa la música hasta otros 2,5 dB en presencia de diálogo. La forma del fundido evita saltos por cambios de nivel. La mezcla se terminó a 48 kHz, estéreo AAC con objetivo de 256 kb/s, limitación de picos y arranque rápido del MP4.

## Control de la entrega del 31 de diciembre de 2026 UTC

| Medición | Resultado |
|---|---|
| Imagen | H.264 High, 1080 × 1920, 30 fps, 1.789 cuadros, 59,633 s |
| Voz y efectos de la nueva base | −15,0 LUFS y −1,5 dBTP |
| Música bajo el diálogo | −27,7 LUFS y −14,6 dBTP |
| Mezcla final | −15,3 LUFS, rango de 3,4 LU y pico de −1,8 dBTP |
| Verificación | Decodificación completa, imagen idéntica a la base V4, escucha completa y cinco golpes diferenciados |
| Archivo | 43.550.563 bytes · `c176d94e8822823883e837a7ac2399fd8733eff217240e8a40bb3f408c2ca92a` |
| Destino | Telegram privado. El bot confirmó la entrega al titular y la copia para el invitado. Julio confirmó la recepción de Cova. El [menú independiente](../../../../guias/bot.md) recoge su opinión. |

Las huellas del MP3 y de la base se guardan en la [ficha técnica](numbers-v4.json). El [informe de mezcla](../../resultados/La-ultima-letra-V4-Numbers.mezcla.json) contiene las medidas originales. Para preparar una nueva versión con el [fondo al 80 %](README.md) desde la carpeta del agente, restaurá ambos archivos y usá una salida libre. La V4 histórica queda intacta.

```powershell
python -m reals.mezcla --ficha produccion/musica/numbers-v4.json --salida resultados/La-ultima-letra-V4-revision.mp4
```

## Antes de usar el fondo en otro episodio

La referencia musical queda registrada como preferencia para revisión privada. Ajustar cada curva a las frases y silencios del nuevo guion. No trasladar automáticamente los tiempos de los cinco golpes. Conservar un máster limpio. Si la publicación depende de la [biblioteca de una plataforma](../../guias/bibliotecas/README.md), cargar el máster sin fondo y comprobar la edición admitida, la cuenta, el territorio, la duración y el tipo de uso. Si se pretende distribuir el MP4 ya musicalizado, revisar antes los [derechos de la grabación y de la composición](../../investigacion/cuentas/numbers-fuentes.md). El aporte del archivo para edición no acredita esos permisos.
