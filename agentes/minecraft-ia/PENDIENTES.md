# Minecraft IA · El último farol

[Guion](produccion/el-ultimo-farol/guion.md) · [Controles y comandos](guias/flujo.md) · [Recursos](recursos/README.md) · [Resultados](resultados/README.md)

**31 de diciembre de 2026 UTC · Piloto V1.** Julio pidió una aventura de bloques con voces y revisión por Telegram. El equipo propone personajes propios y una historia de rescate. La versión de trabajo se conserva en `resultados/el-ultimo-farol/v01/`.

- [x] Investigación. Conservar tres [fichas de los reels de partida](investigacion/README.md) y [diez comparaciones](investigacion/comparables.md). Los documentos detallan las imágenes y los datos que respaldan las observaciones. Falta una comparación auditiva con los originales.
- [x] Guion y voces. Separar trece intervenciones de narrador y Nara, [cortes de las dos tomas](produccion/el-ultimo-farol/cortes.json) y [marcas de tiempo](produccion/el-ultimo-farol/tiempos.json). La duración prevista es 43,4 s a 30 fps.
- [x] Sonido. Comprobar la pista de [efectos](reals/efectos.py) de 2.083.200 muestras por canal a 48 kHz y 16 bits. Se verificó su reproducción determinista, escucha en mono, pico de −4 dBFS y ambiente de −36,9 dBFS RMS. La huella de `efectos.wav` comienza por `65e3c6fb0a7c`.
- [x] Revisar el gesto de Nara, los dos zorros, los tres bloques y el recorrido del farol hasta la devolución. Se subieron los subtítulos en dos tramos para despejar la vista de la cría.
- [x] Verificar [20 momentos del montaje](resultados/el-ultimo-farol/v01/revision.jpg), escuchar la mezcla con ambas voces, decodificar los 1.302 cuadros y simular la entrega. H.264 de 43,4 s, AAC estéreo a 48 kHz, 20.653.385 bytes. SHA-256 `4f986391b0a34b434565af2d6f15d5e0ce6bec62a9b487e425d01655e64060db`.
- [x] Telegram confirmó el video privado del titular y la copia para opinar el 31 de diciembre de 2026. Se conservó la misma tarjeta durante la subida de la huella `4f986391b0a3`.
- [ ] Consultar por separado la decisión del titular y la opinión del invitado. Mantener intacta la V1 ante cualquier cambio.

Esta lista describe el estado de trabajo. Las tareas pendientes requieren un encargo. La revisión privada no inicia publicaciones ni programación nocturna.
