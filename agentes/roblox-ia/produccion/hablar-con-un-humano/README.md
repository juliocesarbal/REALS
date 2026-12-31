# Hablar con un humano

**Julio y Sheyla · V3 · 2:00 · Comedia de oficina · 31 de diciembre de 2026 UTC**

[Ver la revisión privada](../../resultados/hablar-con-un-humano/v03/revision.mp4) · [Abrir la base sin música](../../resultados/hablar-con-un-humano/v03/voz-efectos.mp4) · [Copia de Telegram](../../resultados/hablar-con-un-humano/v03/telegram.mp4) · [Ver 24 fotogramas](../../resultados/hablar-con-un-humano/control-aspecto/final.png)

Julio prometió que el bot de reclamos de Sofía iba a ahorrarles la caminata a los vendedores. Al primero que toca «Hablar con un humano», el mapa le marca el escritorio de Julio. Faltan tres metros.

[Guion aprobado](guion.md) · [Subtítulos SRT](subtitulos.srt) · [Locución](locucion.json) · [Decisiones de música](../musica/hablar-con-un-humano-v1.md)

## V3 · Las salteñas y el pelo de Julio

[Comparar V2 y V3](../../resultados/hablar-con-un-humano/control-aspecto/comparacion-v2-v3.png) · [Revisión original V1](../../resultados/hablar-con-un-humano/v01/revision.mp4) · [Fotogramas de la V1](../../resultados/hablar-con-un-humano/v01/control/oficina.jpg)

Julio lleva el pelo negro desde la primera escena hasta el cierre. Se conserva el brillo de los mechones y se actualiza su avatar en el mapa. La [salteña](../../reals/reencuadre/saltena.js) tiene una nueva malla con repulgue diagonal, masa dorada y pequeñas marcas de horno. La pieza se integra en la mano, en el escritorio, durante el vuelo y en el plano de la caída. Los [ajustes de aspecto](../../reals/reencuadre/aspecto.js) conservan el movimiento de los objetos y la manicura de la V2.

El [control de exportación](../../resultados/hablar-con-un-humano/v03/control/exportacion.json) registra 3.600 cuadros a 30 fps, 120 segundos, un máster de 1080 × 1920 y una copia de 720 × 1280 de 20.955.364 bytes. Las pistas AAC del máster y de la copia móvil coinciden con la V2.

## V2 · La mano de Sheyla

[Ver el máster V2](../../resultados/hablar-con-un-humano/v02/revision.mp4) · [Copia móvil V2](../../resultados/hablar-con-un-humano/v02/telegram.mp4) · [Comparar las uñas de V1 y V2](../../resultados/hablar-con-un-humano/control-manicura/v01-v02-manicura.png)

En la primera toma de la lima, los cuatro esmaltes se ven sobre uñas almendradas. El cambio abarca los cuadros 2402 a 2433 de los 3.600 cuadros a 30 fps. Cuando Sheyla pide «Cuadraditas, porfa», las dos tomas siguientes conservan la forma cuadrada. El diálogo, los subtítulos, la mezcla y la duración son los de la V1.

La [geometría](../../reals/reencuadre/manicura.js) se aplica en una copia de la escena 3D. La copia para Telegram pesa 20.954.850 bytes y conserva el audio AAC del máster de 1080 × 1920. El [control local](../../resultados/hablar-con-un-humano/v02/control/exportacion.json) registra las tres exportaciones y sus huellas.

## Continuidad visual

| Personaje o lugar | Qué conservar |
|---|---|
| Julio, Comercial | Camisa celeste con cuello, corbata roja, credencial, pantalón azul marino y zapatos de vestir. Sin gorra. La salteña queda en la mesa mientras el teléfono vibra. |
| Sheyla, especialista | Cabello castaño medio con reflejos cálidos, aros dorados, saco fucsia y uñas rosas. Durante sus primeras respuestas la cámara encuadra su cara. |
| Ventas de Sofía | Una vendedora lleva la conversación. Seis colegas de distintas alturas, peinados y uniformes la acompañan. Salen en dos filas del ascensor y siguen el movimiento de la silla de Julio. |
| Oficina | Los espacios de Comercial y Ventas comparten tonos azules y verdes, ventanales y credenciales. La llamada de las cajas se hace en Ventas, dentro de la oficina. |
| Manicura | El rosa contrasta con la oficina. Al oír «estoy limando unos detallitos», el público aún desconoce de dónde viene el zumbido. El primer plano de las uñas aparece al minuto 1:20. |

## Dónde revisar los chistes

| Tiempo | Acción |
|---|---|
| 00:00 a 00:08 | La primera vendedora pregunta «¿Vos sos el humano?». El mapa da la respuesta antes de volver quince minutos atrás. |
| 00:20 a 00:37 | El bot reenvía dos reclamos con la propia voz de la vendedora. Después del segundo, Julio se queda sin argumento. |
| 00:59 a 01:09 | Se abren las puertas. Las flechas de los vendedores apuntan a Julio. El contraplano deja ver el escritorio entre sus hombros. |
| 01:20 a 01:31 | La lima explica el ruido de fondo. A la manicurista le toca hacer todavía más cuadradas unas uñas de bloques. |
| 01:33 a 01:50 | El bot pide una foto del problema. Los vendedores apuntan sus cámaras a Julio. Se protege con la carpeta de Comercial antes de la nube de papeles. |
| 01:55 a 02:00 | Tras «¡Ay, qué bueno!» hay casi un segundo de pausa. La vendedora dice «El que ya no responde es Julio». La credencial cae a los 119,49 s. |

## Voces y edición

Se generaron doce tomas con ElevenLabs v4. Se eligieron seis para cinco voces. Julio tiene dos bloques de diálogo. El registro de las generaciones suma **1.737 créditos**. Las dos repeticiones del bot reutilizan la interpretación de la vendedora con un filtro de teléfono.

| Papel | Voz | Tomas elegidas |
|---|---|---|
| Julio | Mateo Aragon | `julio-1` y `julio2-2` |
| Sheyla | Sofi | `sheila-1` |
| Vendedora | Natalia | `vendedora-1` |
| Manicurista | Guadalupe | `unas-1` |
| Bot | Danna | `bot-1` |

Se conserva la grafía original de los nombres de archivo y de las solicitudes de voz. La pantalla, el guion y los subtítulos dicen **Sheyla**. Las 31 intervenciones tienen 229 palabras. El SRT las reparte en 63 bloques. La versión integrada usa frases más cortas y resalta la palabra en curso.

## Archivos y control

H.264 en vertical, 1080 × 1920, 30 fotogramas por segundo y AAC estéreo a 48 kHz. Se decodificaron los 3.600 fotogramas de cada exportación. Las dos copias locales de alta calidad conservan exactamente la misma pista de video. La copia de Telegram mantiene el audio de la revisión sin volver a codificarlo.

| Archivo local | Tamaño | Destino |
|---|---:|---|
| `voz-efectos.mp4` | 111.661.740 bytes | Voces y efectos a −15,7 LUFS, disponible para otra mezcla. |
| `revision.mp4` | 111.785.281 bytes | Revisión privada con el instrumental aportado por Julio a −16,3 LUFS de mezcla total. |
| `telegram.mp4` | 47.251.120 bytes | Copia de envío codificada en dos pasadas, con la misma resolución. |

[Controles y huellas SHA-256](../../resultados/hablar-con-un-humano/v01/control/exportacion.json) · [Parámetros de sonido](../musica/hablar-con-un-humano-v1.json) · [Guía del bot privado](../../../../guias/bot.md)

El 31 de diciembre de 2026 a las 05:26 UTC Telegram confirmó la entrega de la V1 al titular con sus tres botones y la copia al invitado con opinión independiente. La huella de envío empieza por `78ecc171e662`. El historial del bot conserva la decisión y la opinión vigentes.

## Reproducción local

Los medios están excluidos de Git. Ejecutar desde `agentes/roblox-ia/` con las [dependencias de Python](../../requirements.txt), Node, Chromium o Chrome y el [kit de producción](../../recursos/README.md) preparado mediante `python -B -m reals.motor preparar`. Restaurar las seis tomas elegidas en `resultados/hablar-con-un-humano/v01/voces/` y el MP3 aportado en `resultados/musica/` antes de reconstruir el episodio.

La escena se reparte entre [elenco y gestos](../motor/4-historias/hablar-con-un-humano/elenco.js), [espacios](../motor/4-historias/hablar-con-un-humano/lugares.js), [objetos](../motor/4-historias/hablar-con-un-humano/taller.js), [teléfonos](../motor/4-historias/hablar-con-un-humano/pantalla.js), [cámara y tiempos](../motor/4-historias/hablar-con-un-humano/tomas.js), [rótulos](../motor/4-historias/hablar-con-un-humano/subtitulos.js) y [desenlace](../motor/4-historias/hablar-con-un-humano/desenlace.js).

Para verificar las exportaciones actuales en el equipo de producción, ejecutar `python -B produccion/hablar-con-un-humano/exportar.py control`. Para reconstruir la V1 en una copia de trabajo sin MP4 previos, el orden es el siguiente.

```powershell
python -B produccion/hablar-con-un-humano/audio.py
node produccion/hablar-con-un-humano/render.mjs --alto 960 --fotos 1.4,61.5,67.3,83.5,103.5,119.8 --lote control
node produccion/hablar-con-un-humano/render.mjs --alto 1920 --lote master
python -B produccion/hablar-con-un-humano/exportar.py base
```

Comparar las huellas del WAV y del MP4 limpio con la ficha de mezcla antes de continuar. Un cambio de equipo o codificador puede modificar el archivo. Si cambia, reservar una versión y una ficha nuevas, revisar los controles y conservar esta edición.

```powershell
python -B -m reals.mezcla --ficha produccion/musica/hablar-con-un-humano-v1.json
python -B produccion/hablar-con-un-humano/exportar.py copia
python -B produccion/hablar-con-un-humano/exportar.py control
```

Estos pasos son locales. La entrega es independiente y usa únicamente la copia que pasó los controles. La decisión sobre el guion y las respuestas de Telegram se registran por separado. La publicación en redes sigue aplazada.

[Producción](../README.md) · [Guía editorial](../../guias/guia-serie.md) · [Estado del agente](../../PENDIENTES.md)
