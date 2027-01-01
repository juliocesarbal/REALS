# Recursos de Minecraft IA

## Fondos de la serie

En `ops/serie.json`, `pista` elige un recurso privado. La pista inicial es `numbers-farol`, la misma copia aportada de *Numbers* de TEMPOREX que se empleó en Farol V3. La opción `original-cielo` usa la composición existente de Sound. Ver [las salidas por origen](../guias/lotes.md#música-y-archivos-finales).

Para seleccionar música original ya generada en ElevenLabs, guardá el WAV o MP3 local de al menos 120 s en `privados/musica/` bajo un alias como `elevenlabs-bruma.wav`. Registrá al lado `elevenlabs-bruma.json` y usá `elevenlabs-bruma` como pista. Desde PowerShell, en la raíz, obtené la huella con `(Get-FileHash -Algorithm SHA256 -LiteralPath agentes/minecraft-ia/recursos/privados/musica/elevenlabs-bruma.wav).Hash.ToLowerInvariant()`. En Linux podés usar `sha256sum`. Sustituí el último campo del ejemplo por esa huella de 64 caracteres.

```json
{
  "proveedor": "elevenlabs",
  "origen": "generada",
  "archivo": "elevenlabs-bruma.wav",
  "sha256": "huella-del-archivo-local"
}
```

La ficha es una declaración de procedencia de quien generó la música. La huella permite comprobar que se conserva el mismo archivo. El flujo no solicita nuevas canciones. Si la ficha falta, apunta a otra ruta o coincide con una pista conocida del catálogo anterior, el proceso se detiene. Las voces, los efectos y la música quedan separados para ajustes internos.

## Grabaciones de la edición de 120 segundos

### El cielo a sus pies · Año Nuevo 2027 · V1

Los originales se conservan en `privados/el-cielo-a-sus-pies/v01/`. El [guion](../produccion/el-cielo-a-sus-pies/v01/guion.md) y los [cortes](../produccion/el-cielo-a-sus-pies/v01/cortes.json) permiten reconstruir las 31 intervenciones.

- Brian CM narra en `narrador.mp3`, Antonia interpreta a Lía en `lia.mp3` y Abuelo Ramón al guardián en `guardian.mp3`. Voces de ElevenLabs v4. Las marcas de narración se prepararon con Scribe y se ajustaron al montaje.
- Sound generó el instrumental original de 120 segundos, conservado como `musica.wav`. El [motor de efectos](../reals/cielo/sonido.py) sintetiza los pasos, la gota, el hielo, la corriente, las campanadas y los estallidos.
- Los [modelos y la plaza](../reals/cielo/escena.mjs) son propios. El [retrato y los planos del saludo](../reals/cielo/portada.mjs) reutilizan las figuras, el vestuario y las luces de la historia. La mezcla del saludo sale de los últimos diez segundos del episodio.

### El último farol · V2

*Numbers* · TEMPOREX · aporte de Julio · [Aporte para el piloto de Roblox](../../roblox-ia/produccion/la-ultima-letra/README.md). Copia instrumental aportada por Julio para el montaje privado. El [estudio de FinyWAR](../investigacion/finywar-musica.md) distingue el crédito de YouTube de las versiones sin identificar en Instagram. Conservar la copia sin música para elegir el audio al publicar.

El comienzo reserva espacio para la primera frase. Se atenúan lluvia y acompañamiento. Los dos zorros comparten el plano del regreso. Brian CM narra y Antonia interpreta a Nara. Las tomas son de ElevenLabs v4. Los perfiles permanecen en el archivo privado de la edición.

Original de trabajo en `privados/el-ultimo-farol/v02/numbers.mp3`. SHA-256 `1b2755a0eab5a993cd72b4c6b9d317586fcc1c9b136100af72587f6a67e17861`. Se conserva también la conversión a MP3 en la carpeta privada y el [corte musical de 120 s](../resultados/el-ultimo-farol/v02/el-ultimo-farol.mp3) en resultados.

## Recursos del piloto corto

[Producción](../produccion/README.md) · [Reproducción y controles](../guias/flujo.md)

| Recurso | Origen y comprobación |
|---|---|
| Valle y puente | Construcción propia con [mundo.mjs](../reals/mundo.mjs) y [puente.mjs](../reals/puente.mjs). Verificá los dos extremos del puente, las tablas y la repisa inferior. |
| Nara y los dos zorros | Geometría y articulaciones originales en [personajes.mjs](../reals/personajes.mjs). Compará la escala, el color de las colas y el asa del farol. |
| Voz | ElevenLabs v4 mediante MCP, Brian CM para narrador y Antonia para Nara. Se grabaron [trece frases](../produccion/el-ultimo-farol/texto.json) en dos tomas. En `privados/el-ultimo-farol/` se conservan `narrador.mp3` y `nara.mp3` con sus JSON. [Los cortes](../produccion/el-ultimo-farol/cortes.json) permiten reconstruir `voz.wav` sin volver a sintetizar. Comprobá su duración y los inicios contra `tiempos.json`. |
| Efectos | [Síntesis propia](../reals/efectos.py) con NumPy, semilla 7461. Cada ejecución calcula viento, madera, cristal y llamadas de los zorros a partir de la misma cronología. La pista queda separada de la voz. |
| Música | Base instrumental original generada con Sound para este episodio. Restaurá `privados/el-ultimo-farol/musica.wav` y verificá que cubra los 43,4 segundos del montaje. |
| Render | [Three.js 0.187.0](../package.json) instalado localmente, Chrome o Edge con WebGL 2, Python, [Pillow, NumPy e imageio-ffmpeg](../requirements.txt). Respetá las licencias de cada dependencia al redistribuir herramientas. |

Los reels y las previsualizaciones del [estudio](../investigacion/README.md) orientan el encuadre y el relato. Los modelos, sonidos y músicas de esas publicaciones quedan fuera del montaje. Conservá las fuentes restringidas en `privados/` y los archivos generados en [resultados](../resultados/README.md). La autorización para revisión privada solo cubre ese uso.
