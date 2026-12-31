# Recursos de Anime Tech IA

## Grabaciones de la edición de 120 segundos

### ¿Dónde quedó mi dibujo? · V2

*Ultra Legend of the Mega Quest Alpha* · Ragnar Random · [Fakebit / Chiptune Music for Games, pista 16](https://ragnarrandom.itch.io/retro-game-music). El autor publica su grabación con CC0 y declara que se produjo sin IA generativa.

El chiptune se atenúa en la explicación de direcciones, caché y pérdida de datos. Subtítulos con cinco colores de voz. Sofi interpreta a Nia, Lucero a Mei, Gaby a Luz, Sandra a Sol y Gabriela a Iris. Las tomas son de ElevenLabs v4. Los perfiles permanecen en el archivo privado de la edición.

Original de trabajo en `privados/donde-quedo-mi-dibujo/v02/ultra.ogg`. SHA-256 `1209367f0084503a639434d5316b95e2900e397394570d15fe324c19f23f8da6`. Se conserva también la conversión a MP3 en la carpeta privada y el [corte musical de 120 s](../resultados/donde-quedo-mi-dibujo/v02/donde-quedo-mi-dibujo.mp3) en resultados.

## Recursos del piloto corto

| Recurso | Origen y comprobación |
|---|---|
| Presentadora | Hoja original realizada con ImageGen para este episodio. Restaurar `privados/arte/presentadora.png`, PNG RGBA de 1536 × 1024. Prefijo SHA-256 `47f17bf3b927`. La indicación de generación se conserva en `privados/arte/indicacion.txt`. |
| Seis gestos | [Animación facial](../reals/personajes.py) recorta poses de 118 × 128 píxeles, con parpadeos y articulación de la boca. Se distinguen alegría, sorpresa, explicación, señalamiento, tristeza y guiño. El pelo turquesa y los auriculares naranja identifican a la misma presentadora. |
| Michi y entorno | [Recursos de dibujo](../reals/pixel.py) y [fondos](../reals/fondos.py) construidos en código para la serie. Comparar el gato naranja de la escena y el dibujo en pantalla. Los bigotes cambian durante la historia. |
| Locución | Sofi, ElevenLabs v4 por MCP. Restaurar `privados/donde-quedo-mi-dibujo/presentadora.mp3` y su archivo JSON desde el respaldo del agente. Prefijo SHA-256 del MP3 `f80599780aff`. Comprobar las doce intervenciones contra [texto.json](../produccion/donde-quedo-mi-dibujo/texto.json) y sus [tiempos](../produccion/donde-quedo-mi-dibujo/tiempos.json) antes de mezclar. |
| Música | Fondo instrumental original de Sound. Restaurar `privados/donde-quedo-mi-dibujo/musica.wav`, 44,1 s en dos canales, 48 kHz y 16 bits. Prefijo SHA-256 `1ea8455b844b`. |
| Efectos | [Síntesis local](../reals/efectos.py) con Python y NumPy. Semilla 741 para las variaciones de aire, trazos y teclas. El sonido del gato se genera mediante armónicos y formantes variables. El archivo se reconstruye a partir de las marcas de frase. |

El estudio usa los reels de referencia para analizar el formato. Los personajes, la voz y los sonidos del montaje se producen por separado. Los originales de trabajo y las tomas permanecen fuera de Git. La revisión privada deja pendiente cualquier decisión de publicación o licencia para otros usos.

[Producción](../produccion/README.md)
