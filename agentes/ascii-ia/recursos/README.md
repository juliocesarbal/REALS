# Recursos de ASCII IA

## Grabaciones de la edición de 120 segundos

### El tren de la lluvia · V1

*Plutonian Thrash* · Ragnar Random · [Rock Music for Games, pista 05](https://ragnarrandom.itch.io/rock-music-for-games). El autor publica su grabación con CC0 y declara que se produjo sin IA generativa.

Se retiran 32 segundos con un fundido cruzado de 120 ms. El motor calcula la energía y el pulso sobre el corte resultante. Instrumental sin locución.

Original de trabajo en `privados/el-tren-de-la-lluvia/plutonian.ogg`. SHA-256 `ef87704eb65630cb295270a6bc8e3068cb73bb6e31788289b1693c8bfa7bcf13`. Se conserva también la conversión a MP3 en la carpeta privada y el [corte musical de 120 s](../resultados/el-tren-de-la-lluvia/v01/el-tren-de-la-lluvia.mp3) en resultados.

## Recursos del piloto corto

| Recurso | Origen y uso |
|---|---|
| Diseño visual | Geometría original del [tocadiscos](../reals/vinilo.py) y los [lirios](../reals/lirio.py). El [editor](../reals/editor.py) lee las líneas de la [escena](../reals/flor_de_senal.py). |
| Tipografía | [Caracteres](../reals/caracteres.py) dibujados con Consolas del sistema o DejaVu Sans Mono en redonda y negrita. No se redistribuyen archivos de fuentes. |
| Instrumental | Música original generada con Sound. El WAV de montaje, `resultados/flor-de-senal/v01/musica.wav`, sirve para calcular los movimientos y para la mezcla del video. |
| Referencias externas | [Estudio de las publicaciones](../investigacion/README.md) y [comparables](../investigacion/comparables.md). Se usan como referencia editorial. No se integran sus clips ni sus grabaciones. |

Guardá los originales restringidos en `privados/` y mantené los medios generados fuera de Git. Al restaurar el proyecto, recuperá el WAV local de la misma versión y comprobá su duración y huella antes de regenerar. Un cambio de pista también cambia la animación. La revisión privada no habilita la publicación en otras plataformas.

## Audio de la V1

El WAV de trabajo conserva el instrumental estéreo a 48 kHz y 16 bits, con fundidos de 4 ms al inicio y 110 ms al cierre. Dura 20 s y tiene 960 000 muestras por canal. FFmpeg midió −14,9 LUFS integrados, 3 LU de rango y −3,2 dBTP de pico verdadero. Estas cifras corresponden al WAV previo a codificar en AAC.

| Archivo | SHA-256 |
|---|---|
| Original de Sound en almacenamiento privado | `10a9450ec78655a08e72eccf27c5da42ad2f8ec17fd6ce30c4d14f8fae9a6dcb` |
| WAV de montaje | `ffe5a5ce547a67e57a6d18beff07b167692fb87c46dc9cf23825a5b7ad42d459` |
| MP3 de escucha | `4fb1bf9c580fe1d3f7837b12ac63e0849eead52096fb8701d7ab547389511605` |

[Guion](../produccion/flor-de-senal/guion.md) · [Producción y controles](../guias/flujo.md)
