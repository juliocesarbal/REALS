# Roblox IA · Dos episodios entregados e investigación en pausa

## Fondo musical para nuevas revisiones · 31 de diciembre de 2026

- [x] Mantener *Numbers* como fondo predeterminado y aplicar el [80 % de la amplitud anterior](produccion/musica/README.md) solo a la música. Se conservan las pausas narrativas, la voz y los efectos.
- [x] Aceptar `--pista` con los MP3 privados del agente, verificar huellas y registrar la procedencia en el informe local. Cada edición parte del original. Se comprobaron dos ediciones consecutivas y los controles de rutas y reemplazos.
- [x] Pasaron las 29 pruebas de mezcla, 13 de exportación y 6 de correcciones del motor desde la raíz y desde la carpeta del agente. En copias temporales de 120 s, *Numbers* quedó a −29,8 LUFS y los ocho MP3 suficientemente largos quedaron entre −30,4 y −29,7 LUFS. *Tokyo Drift X Gypsy Woman* se detuvo por duración insuficiente y pasó en el piloto de 59,63 s. Con *Numbers*, el piloto quedó a −29,6 LUFS de fondo.
- [x] Comparar el flujo de imagen y las huellas de las versiones históricas. Las pruebas no enviaron archivos, no modificaron las tarjetas ni reanudaron la investigación.

**31 de diciembre de 2026 · Menú de correcciones.** Telegram confirmó [↩️ Responder](../../guias/correcciones.md) sobre los mensajes originales de *Hablar con un humano* V1 y *La última letra* V4. Se mantienen las tarjetas anteriores, sus estados y la opinión independiente. No se reenviaron archivos ni se reabrió la investigación.

[Estado general](../../PENDIENTES.md) · [Guía del repositorio](../../guias/repositorio.md)

**Cierre solicitado por Julio · 31 de diciembre de 2026 UTC.** Los tres equipos que estaban investigando se detuvieron. Este documento conserva sus consignas y el punto de reanudación. No quedan subagentes trabajando ni tareas de investigación programadas. El receptor local del bot permanece disponible para las decisiones de los dos chats.

## Historia nueva

Julio aprobó el [guion de Hablar con un humano](produccion/hablar-con-un-humano/guion.md) con el cierre «El que ya no responde es Julio». La [V1 terminada](produccion/hablar-con-un-humano/README.md) dura dos minutos. Los siete vendedores se reúnen frente al escritorio de Julio y la manicura de Sheyla se revela al minuto 1:20.

- [x] Guardar 31 intervenciones con cinco voces, animar las diez escenas y comprobar las tres exportaciones. La [mezcla de Numbers](produccion/musica/hablar-con-un-humano-v1.md) conserva la pista de imagen del máster.
- [x] Telegram confirmó los dos envíos privados de la V1 el 31 de diciembre de 2026 a las 05:26 UTC. El archivo enviado empieza por la huella `78ecc171e662`. Evitar duplicados.
- [x] Comprobar que la V1 conserva sus registros de decisión y opinión al entregar la V2. Consultar `python -B -m envios.telegram estado` desde la raíz para conocer el estado vigente. Los botones solo afectan la revisión.

## Correcciones por Telegram · implementación local

- [x] Conectar [el motor de correcciones](reals/edicion.py) con las dos copias entregadas y sus versiones posteriores. Validar los 5.389 cuadros y los 95 planos. La marca 01:15 de la comedia cae en la intervención 18 de Sheyla. La V4 termina antes de esa marca.
- [x] Verificar desde Codex la conexión OAuth del MCP de ElevenLabs y recuperar en memoria una toma anterior de Sheyla. Coinciden la huella del MP3 original y las 33 palabras habladas. Las indicaciones de actuación se excluyen de los subtítulos.
- [x] Activar el [asistente de correcciones](../../guias/correcciones.md) y recuperar la indicación del titular sobre las uñas de Sheyla en 01:20. Codex validó el cambio de [geometría 3D](reals/reencuadre/manicura.js) para los cuadros 2402 a 2433. La muestra conserva la lima, los colores y el movimiento. Las otras dos tomas mantienen la forma cuadrada que se pide después en el guion.
- [x] Comparar los 3.600 cuadros de la [V2](produccion/hablar-con-un-humano/README.md#v2--la-mano-de-sheyla) con la primera revisión. El cambio visible se limita al primer plano, con audio AAC idéntico al de la V1. Telegram confirmó el 31 de diciembre de 2026 a las 16:14 UTC el mensaje del titular y la copia de opinión. La copia móvil de 720 × 1280 ocupa 20.954.850 bytes y su huella empieza por `f569ae1d6fc1`. Se mantiene la V1.
- [x] Reconstruir los dos pedidos fallidos sobre la V2 y comprobar con Codex que se pueden aplicar juntos. La V3 conserva la manicura, cambia [el pelo de Julio](reals/reencuadre/aspecto.js) en toda la comedia y sustituye los cuatro modelos de la [salteña 3D](reals/reencuadre/saltena.js). Se compararon los 3.600 cuadros con la V2 y se inspeccionaron visualmente 24 momentos, incluido el cierre. El máster y la copia móvil se decodificaron sin errores ni saltos en el audio.
- [x] Comprobar la [V3](produccion/hablar-con-un-humano/README.md#v3--las-salteñas-y-el-pelo-de-julio) y sus dos acuses. El 31 de diciembre de 2026 a las 16:39 UTC se confirmó la subida al primer intento y la copia de opinión. Se verificaron el botón Responder, el vínculo con el máster y la huella móvil `2462ec669034` de 20.955.364 bytes.
- [ ] Consultar por separado la decisión y la opinión de cada versión. La entrega confirmada no representa una aprobación.
- [ ] Al recibir una corrección de guion o voz, verificar la síntesis, los subtítulos, la interpretación y la sincronía. La corrección de las uñas reutiliza el audio.

## Entregas confirmadas

- [x] Guardar y verificar el paquete de trabajo original de 228 archivos. [Tutorial analizado](guias/tutorial-667FvENLJYs.md).
- [x] Ordenar 150 puestos, diez por plataforma e idioma. Incorporar 34 fichas adicionales de cuatro cuentas, para un total de [184 fichas únicas](fichas/README.md) a partir de 441 candidatos.
- [x] Crear el episodio, preparar las voces de ElevenLabs y comparar cuatro versiones. Julio eligió la [V4 con Numbers](produccion/musica/numbers-v4.md) como referencia.
- [x] Guardar la base sin música y documentar la [guía de la serie](guias/guia-serie.md).
- [x] Enviar la V4 a Julio y copiarla al chat privado de Cova con su saludo y los tres botones de opinión. Julio confirmó ambas recepciones. La entrega de versiones nuevas conserva los dos roles.
- [x] Verificar 15 pruebas del bot original y 13 de opinión independiente. Probar el visor con las cuatro mezclas. La V4 se abre inicialmente.

## Consignas que quedaron abiertas

| Equipo | Qué llegó a guardar | Por dónde retomar |
|---|---|---|
| Cuentas de referencia | [14 relatos con 59 intervalos](investigacion/observaciones/tts-cuentas.json). Hay desarrollo para los 40 puestos de perfil, con distinta evidencia. | Contrastar 19 TikToks de Gelo y Custer con los Shorts. El equipo comunicó que diez coincidían en cierre y nueve terminaban antes. Ese contraste estaba en preparación y falta conservarlo y revisarlo por ID. Ver [cruce inicial](investigacion/cuentas/cruce.md). |
| Historias por idioma | [13 relatos con 53 intervalos](investigacion/observaciones/tts-relatos.json) y [48 controles de métricas](investigacion/tiktok/medicion.json). | Había 24 TikToks con escena o historia previa y sin cierre explícito. Comprobar cuál es la última acción respaldada por los subtítulos de cada versión. No completar la escena con el final de otro montaje. |
| Casos abiertos | Se identificaron las cuatro fichas principales de TikTok que tienen premisa sin desarrollo comprobado. | Buscar una fuente pública del mismo autor que confirme el relato. Dejar las restricciones documentadas si sigue faltando evidencia. |
| Coordinación | [48 portadas adicionales](investigacion/observaciones/tt-portadas.json). En total, 82 de 84 TikToks tienen datos de color. Se separaron las métricas de control del corte original. | Incorporar las revisiones futuras, preservar enlaces a ediciones paralelas y contrastar las diferencias. Actualizar en conjunto el CSV, el JSON y el visor con los cambios de las fichas. Ejecutar después las pruebas completas. |

### Cuatro casos que requieren fuentes nuevas

- [Inglés · @unemployedsteve](https://www.tiktok.com/@unemployedsteve/video/7710482587533266189) y [portugués · @jeekos](https://www.tiktok.com/@jeekos/video/7724520305716202759) no ofrecían pista pública de subtítulos en la consulta.
- [Portugués · @eudbtiktok](https://www.tiktok.com/@eudbtiktok/video/7723445629829106951) e [indonesio · @ec.studio0](https://www.tiktok.com/@ec.studio0/video/7718036071551864065) tenían restricción regional. No se accedió al contenido bloqueado.

El conjunto principal tiene desarrollo en 46 de 50 TikToks, 50 de 50 Shorts y 50 de 50 Reels de Instagram. La cobertura narrativa no equivale a visionado completo. En Instagram predominan portadas y versiones relacionadas. El detalle de cámara y el cierre nativo siguen sujetos a los límites de cada fuente.

## Otros asuntos para cuando se reanude

- [ ] **Credencial de Telegram** · La clave anterior se compartió en una conversación. Conviene revocarla en BotFather y actualizarla localmente con el [procedimiento de rotación](../../guias/bot.md). No enviar la nueva clave por chat.
- [ ] **Revisión privada** · Conservar por separado el estado del titular y la opinión del invitado. En la última lectura de la V4 ambos botones de decisión seguían sin registrar respuesta. Para consultar cambios, usar `python -m reals.telegram estado`. No repetir envíos confirmados.
- [ ] **Calidad de datos** · Comprobar metadatos y enlaces después de integrar las nuevas observaciones. Priorizar el alcance de la evidencia en Instagram y distinguir afinidad narrativa de una reproducción exacta del estilo.
- [x] **Comprobación de la mudanza** · Los 3.959 archivos del árbol original se contrastaron por huella antes de adaptar rutas. Pasaron las 138 pruebas preexistentes y se reprodujeron las cuatro versiones en el visor con las nuevas rutas.
- [ ] **Sincronización editorial** · El visor abre el catálogo guardado. Antes de la mudanza, 75 registros de la exportación diferían de la última revisión en Markdown. Recompilar el catálogo y sus exportaciones al reanudar el trabajo de contenido. No se ha cambiado la selección.
- [ ] **Servidor** · Confirmar con datos reales los 4 vCPU, 8 GB de RAM y 120 GB supuestos. La prueba local por CPU tardó 303,6 s para dos segundos a 540 × 960. Revisar [alternativas de operación](guias/vps.md) antes de trasladar el render.
- [ ] **Permisos de música** · Comprobar la edición instrumental y los permisos por cuenta y territorio antes de cualquier difusión. El archivo aportado se usó para la revisión privada. [Criterios por aplicación](guias/bibliotecas/README.md).

## Decisiones que no requieren acción ahora

La publicación automática, el funcionamiento nocturno y la conexión al VPS siguen aplazados. Las dos vías de TikTok se conservan como documentación. El encargo de la comedia de oficina dejó en pausa la investigación y cualquier publicación en redes.

[Portada](README.md) · [Índice de guías](guias/README.md) · [Reglas del proyecto](AGENTS.md)
