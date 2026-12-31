# Inventario de El último farol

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
