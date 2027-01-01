# Minecraft IA · Historial de producciones

[Pendientes actuales](PENDIENTES.md) · [Serie vigente](guias/lotes.md)

Este registro conserva decisiones, entregas y pruebas de versiones cerradas. La serie actual entrega únicamente el reel y sigue la [selección de música por procedencia](guias/lotes.md#música-y-archivos-finales).

## El cielo a sus pies · Año Nuevo 2027 · V1 · 1 de enero de 2027

- [x] Desarrollar una historia propia a partir del [estudio de escala, gesto y reflejos](investigacion/ano-nuevo-2027.md). Conservar el misterio de la primera imagen y su respuesta en el último plano.
- [x] Preparar el [guion de 120 segundos](produccion/el-cielo-a-sus-pies/v01/guion.md), las tres voces, la música instrumental original, los efectos y 52 planos de cámara. Comprobar la luna, el agarre de las manoplas, el aterrizaje de Lía y la salida del agua.
- [x] Verificar las tres copias de 120 segundos y 3.600 cuadros. El [máster](resultados/el-cielo-a-sus-pies/v01/revision.mp4) y la [copia móvil](resultados/el-cielo-a-sus-pies/v01/telegram.mp4) comparten la pista AAC de −14,9 LUFS y −0,9 dBTP. La [versión sin música](resultados/el-cielo-a-sus-pies/v01/sin-musica.mp4) conserva la imagen del máster y coincide con la codificación de `base.wav`. Sin cuadros negros ni repetidos en el barrido de luminancia.
- [x] Revisar el [montaje](resultados/el-cielo-a-sus-pies/v01/control/continuidad.jpg), el saludo y el diálogo en mono y estéreo. Pasaron 36 pruebas del agente. Simulación local correcta con 20.459.497 bytes y SHA-256 `33f0391babd9a7c6105c4cac2a82d064564aad8506ab02897f0cfc03695613ef`. Sin envío.
- [x] Preparar una [portada vertical](resultados/el-cielo-a-sus-pies/v01/portada-2027.jpg) de 1080 × 1920 que mantenga los rostros y el año dentro del recorte cuadrado centrado.
- [x] Verificar el [saludo de diez segundos](resultados/el-cielo-a-sus-pies/v01/historia-2027.mp4). Son [tres planos nuevos](resultados/el-cielo-a-sus-pies/v01/control/continuidad-historia.jpg), 300 cuadros a 1080 × 1920 y audio estéreo de 48 kHz. La mezcla marca −15,5 LUFS y −3,4 dBTP.
- [ ] Revisión editorial de Julio. Las copias de trabajo quedan en V1 hasta que se solicite una entrega.

## El último farol · Copias por plataforma · 1 de enero de 2027

- [x] Dejar [final.mp4](resultados/el-ultimo-farol/final.mp4) para TikTok con voces y efectos, y [final_musica.mp4](resultados/el-ultimo-farol/final_musica.mp4) con la mezcla completa para las otras tres plataformas, junto a las carpetas de versiones.
- [x] Verificar los mismos 3.600 cuadros en los dos videos de 120 s. El AAC de TikTok coincide con la codificación de `v03/base.wav`. La mezcla completa conserva *Numbers* al 80 % del nivel de la V2.
- [x] Activar la selección conjunta para las entregas y aprobaciones siguientes. Probar el cambio de versión, la migración de la copia anterior, la recuperación ante fallos y la protección de ediciones manuales. Pasaron 252 pruebas comunes y 33 del agente.

## El último farol · V3 · 31 de diciembre de 2026

- [x] Preparar la [V3](resultados/el-ultimo-farol/v03/revision.mp4) desde la V2 entregada con *Numbers* mediante `--solo-fondo --pista original`. El fondo mide el 80 % de la amplitud anterior (−1,94 dB) en los 120 intervalos de un segundo antes del compresor. Mezcla final de −14,3 LUFS y −2,2 dBTP.
- [x] Verificar los 3.600 cuadros de cada copia, los subtítulos, las voces, los efectos y el MP4 sin música contra la V2. Revisar el rescate y escuchar la advertencia de Nara en estéreo y la cuenta de los bloques en mono.
- [x] Simular el envío del [MP4 móvil](resultados/el-ultimo-farol/v03/telegram.mp4) de 20.464.259 bytes. Misma pista AAC que el máster de 79.372.452 bytes.
- Máster · SHA-256 `c4d8f4113a3c3ab1bae8f6e3eacd3812959f091e08be6b4f662e9146ddf9a2fd`.
- Telegram · SHA-256 `5ee5790d820ce09474cb9a553d3c6d7b2686a1ad1375b80e97403968540e285e`.
- [x] Verificar que la copia con música sea idéntica al [máster de la V3](resultados/el-ultimo-farol/v03/revision.mp4) al entregar. Se conservan todas las versiones en sus carpetas.
- [x] Telegram confirmó la revisión del titular con cuatro botones y la copia de opinión, en un solo intento de subida. Las correcciones de V3 mantienen el fondo reducido y el guion de V2.
- [x] Comprobar la [selección del MP4 final](../../guias/flujo.md#revisión-privada), los diez recursos del visor y el receptor local único. Pasaron 247 pruebas comunes y 33 de Minecraft IA.
- [ ] Registrar por separado la decisión del titular y la opinión del invitado.

## Aventuras por turnos · propuesta retirada

- [x] Importar las [184 fichas de Roblox](investigacion/roblox/fichas/README.md), sus fuentes y las exportaciones del catálogo.
- [x] Preparar los tres turnos del ensayo anterior, el [prompt editable](produccion/lotes/prompt.md) y el [cron de ejemplo](ops/crontab.example). GPT‑6.2 Sol redactaba las ideas y GPT‑6 Luna revisaba los fotogramas. La [serie actual](guias/lotes.md) sustituyó esta propuesta.
- [x] Comprobar las dos conexiones y la recuperación de tomas largas con ElevenLabs. El registro de cada toma protege contra peticiones duplicadas.
- [x] Verificar localmente los 3.600 cuadros y la exportación móvil de *El cristal en el hueco*. La copia con nivel corregido mide −16,1 LUFS y −2,5 dBTP. Un ensayo adicional de compresión móvil en un pase produjo 21.167.510 bytes en 47,7 s y pasó el control de formato.
- [x] Exportar [El cristal en el hueco · V5](resultados/lote-2026-12-31-piloto-01/v05/telegram.mp4) y [Una campana para salir juntas · V2](resultados/lote-2026-12-31-piloto-02/v02/telegram.mp4). Ambos duran 120 s y usan las tomas de Brian CM ya generadas. Los picos finales son −4,8 y −3,7 dBTP. Pasaron 33 pruebas de la línea.
- [x] Revisar ambas copias y [guardar las observaciones para el turno siguiente](resultados/lotes/2026-12-31-piloto/revision.md). Queda por aclarar el traspaso del cristal y el desplazamiento con la campana. La primera revisión conjunta usó 7.924 tokens de entrada y 253 de salida.
- [x] Archivar la propuesta de cron de tres tandas. La prioridad actual es un solo reel en producción.

## Biblioteca de música · 31 de diciembre de 2026

- [x] Verificar el [MP4 local](resultados/el-ultimo-farol/control/prueba-musica/previa.mp4) de 3.600 cuadros. En el [visor](../../guias/revision.html#el-ultimo-farol), el botón «Prueba local» carga el instrumental. La frase de Nara empieza a los 71,05 s.
- [x] Verificar las nueve grabaciones de la [biblioteca privada](../../guias/musica.md). Se probó *Still D.R.E. (Instrumental)* como opción para la siguiente edición. La selección vigente vuelve a ser *Numbers*. La V2 entregada mantiene *Numbers*. El diálogo en el puente se distingue en la prueba de mezcla. Las pruebas se hicieron localmente sin enviar otra revisión.

## Edición desde el chat del titular · 31 de diciembre de 2026

- [x] Vincular las dos versiones de *El último farol* con su [catálogo de retoques](guias/retoques.md) y sus tiempos originales.
- [x] Simular el botón, el ejemplo del mensaje y dos correcciones consecutivas. Las revisiones conservan su propia decisión y la opinión sigue en el segundo chat.
- [x] Telegram confirmó **↩️ Responder** en los dos mensajes originales del titular. Se verificaron las huellas y los acuses sin generar copias. [Uso y límites](../../guias/correcciones.md).
- [x] Comprobar `/ayuda` por versión y los pedidos de cámara, luz y volumen. Las pruebas de corrección usaron un entorno local aislado y reutilizaron las grabaciones disponibles.
- [x] *El último farol* · Cuadro 975. Comparar la luz del farol y su reflejo en la escena [antes](resultados/el-ultimo-farol/v02/control/ejemplo-responder/antes.jpg) y [después](resultados/el-ultimo-farol/v02/control/ejemplo-responder/despues.jpg). La edición local conservó los 3.600 cuadros y la pista AAC exacta. La prueba no se envió.

## [El último farol](produccion/el-ultimo-farol/v02/guion.md) · V2 · 120 s

31 de diciembre de 2026 · Revisión privada con música.

- [x] Analizar seis reels de FinyWAR, los [cambios de plano](investigacion/finywar-planos.md) y los [créditos de 39 Shorts](investigacion/finywar-musica.md). Conservar la V1.
- [x] Revisar los dos zorros, la estrella, los saltos y la continuidad de los objetos. Escuchar los siete cambios de diálogo de Nara con el narrador. Música de la revisión privada, *Numbers*, en la copia instrumental aportada. Sin atribuir la pista a los seis reels de Instagram. Audio final a −14,0 LUFS y −2,2 dBTP.
- [x] Decodificar también la copia local sin música con voces, efectos y subtítulos.
- [x] Verificar el máster y la copia móvil de 3.600 cuadros cada uno. Audio AAC idéntico entre ambas copias. Simulación local completada.
- Máster de 79.369.565 bytes · SHA-256 `3b643cf28622d1d02080d24531605dd06479e13b778b45ef12672bfd54517048`.
- Telegram de 20.461.372 bytes · SHA-256 `6723005d1ed1a38ddda50127fa026613332e98ba3832d3eb68ca40788a72ed9c`.
- [x] Telegram confirmó el video y la copia de opinión para `6723005d1ed1` el 31 de diciembre de 2026. Conservar ambas tarjetas.
- [ ] Registrar por separado la decisión del titular y la opinión de la segunda persona.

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
