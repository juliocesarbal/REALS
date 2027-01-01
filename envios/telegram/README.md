# Envíos privados por Telegram

[Arquitectura](../../ARQUITECTURA.md) · [Configuración, permisos y recuperación](../../guias/bot.md) · [Pruebas locales](../../reals/README.md)

Todos los agentes usan este único módulo. Un motor termina sus controles, guarda su versión local y llama a `finalizar`. El bot comprueba la versión y envía la revisión al titular. Cuando Telegram confirma la recepción y hay un invitado configurado, el bot copia el mismo video al segundo chat con un saludo y un menú de opinión propios.

## Devoluciones para series

La [activación de Postiz](../postiz/README.md) añade a las tarjetas nuevas de Minecraft IA las cuentas y los tres textos públicos. Una aprobación del titular guarda las tres solicitudes junto con la decisión. El receptor usa un solo hilo de trabajo para la carga y refleja el resultado por red en la tarjeta. Las opiniones, notas y decisiones de tarjetas sin esa ficha conservan su alcance privado.

El titular puede responder directamente al MP4 con `/nota` y una observación editorial de hasta 1.500 caracteres. El [receptor](notas.py) valida el mensaje, la identidad y la revisión, guarda la nota en SQLite y la separa de los pedidos de edición. La nota no modifica botones, no dispara una nueva versión ni cambia el estado. Funciona con `atender` y con `atender --asistente`. El invitado conserva su menú independiente.

El [productor de Minecraft IA](../../agentes/minecraft-ia/guias/lotes.md) lee las decisiones y la última nota de cada revisión reciente. La reserva de esa línea cuenta hasta tres tarjetas pendientes, en espera o con subida sin confirmar del mismo titular y bot. El límite se aplica también a los envíos manuales identificados de la línea. Las otras temáticas conservan su circuito.

La interfaz compartida ofrece `revisiones(agente)`, `nota_editorial(sha)`, `sello_destino()` y `consulta_entrega(sha, master)`. La última operación identifica la copia efectiva incluso si se registró otro móvil del mismo máster. El sello vincula la identidad privada de la base SQLite, el bot y los chats. Se conserva al rotar la clave del mismo bot. `finalizar` lo comprueba antes del envío y durante la reserva. Una copia fiel de la base comparte su identidad y requiere conciliar acuses si está desactualizada. El [procedimiento del VPS](../../agentes/minecraft-ia/ops/README.md) explica cómo conservar la base y las credenciales fuera de Git.

## Probar sin enviar

En Windows, [iniciar.cmd](iniciar.cmd) localiza la raíz de REALS aunque la terminal esté en otra carpeta. Desde PowerShell usá `& "ruta completa al archivo iniciar.cmd" --simular` para probar el asistente sin conexión. Si el receptor está apagado, abrí el archivo con doble clic para iniciarlo. [Guía de inicio](../../guias/correcciones.md#activar-el-receptor-local).

Desde la raíz de REALS, con el piloto disponible en el equipo, ejecutá esta simulación.

```powershell
python -m envios.telegram finalizar roblox-ia agentes/roblox-ia/resultados/La-ultima-letra-V4-Numbers.mp4 --titulo "La última letra · V4" --simular
```

Devuelve dimensiones, segundos redondeados y huella SHA-256. Indica si hace falta comprimir. Esta ruta de prueba termina antes de crear copias, leer las credenciales, abrir SQLite o contactar a Telegram. La V4 ya se entregó en su momento.

## Copia móvil y recuperación

Con el acuse del titular, [finales.py](finales.py) actualiza `resultados/<episodio>/`. Cuando el máster y la copia móvil registran música original, guarda solo `final.mp4` con música. Para otras fuentes conserva `final.mp4` para TikTok y `final_musica.mp4` para las demás plataformas. Selecciona la misma versión `vNN/` y comprueba las huellas antes de reemplazar las copias locales. Prioriza la última aprobación y, si no la hay, la última entrega pendiente o en espera. [Criterios y ubicación del registro local](../../guias/flujo.md#revisión-privada).

La [compresión común](../../reals/compresion.py) conserva el máster. Para preparar una copia local de un MP4 en los resultados del agente usá `python -B -m envios.telegram comprimir AGENTE ARCHIVO`. Produce `<nombre>-720p.mp4` si hace falta reducir la imagen o el peso. Evita sobrescribir archivos y no envía nada.

`finalizar` aplica la misma reducción cuando se le entrega un máster grande. El MP4 móvil usa H.264, audio AAC, índice al principio, hasta 720 × 1280 en vertical y hasta 22 MB. Se verifican los cuadros, las dimensiones, el audio y la duración. Si la pista original es AAC se copian sus paquetes y se comprueba su huella. El registro asocia el máster y la copia transmitida para evitar duplicados.

El bot reserva una tarjeta privada, guarda su identificador y coloca el video sobre ella. Después de una interrupción comprueba primero si la tarjeta ya tiene video. Solo vuelve a cargar los bytes si Telegram confirma que queda texto. El receptor con `--asistente` puede recuperar la misma tarjeta incluso después de reiniciar. Si se pierde el acuse de la reserva o de la copia al invitado, seguí el [procedimiento de verificación](../../guias/bot.md#enviar-una-revisión-solicitada).

## Responder con una corrección

El titular puede responder al MP4 para ajustar una escena, el guion o la interpretación. Al responder con `/ayuda` recibe los controles y un ejemplo de su versión, sin invocar modelos ni dejar un pedido en cola. En el modo `atender --asistente`, las dudas se resuelven en el chat antes de pasar el pedido a Codex. Las tomas nuevas usan el MCP de ElevenLabs conectado a Codex. La [guía de correcciones](../../guias/correcciones.md) explica cómo configurar y activar el receptor único, qué versiones admite y cómo evitar repeticiones.

El [alcance](alcance.py) sale de los mensajes del titular. «Todo el video» abarca la duración de la revisión respondida. Para cambios de aspecto, el agente publica su catálogo y Codex devuelve los objetos y valores solicitados. Una contradicción se resuelve en la misma conversación. La simulación incluye las salteñas y el pelo de Julio, tanto por separado como en un solo pedido.

Las recuperaciones de pedidos anteriores a una ampliación del motor son locales. `entregar_revisada` revalida una aclaración pendiente. `entregar_conjunto` requiere que el editor identifique los errores recientes, aporte los textos revisados y compruebe una única versión con los cambios de aspecto coincidentes. Se verifican la misma revisión, los dos destinos y la ausencia de otra entrega. El receptor no reprocesa errores cerrados por iniciativa propia.

```powershell
python -B -m envios.telegram atender --asistente --simular
```

### Botón Responder en el mismo video

Las revisiones con una huella registrada y sus correcciones incluyen **↩️ Responder** debajo de las decisiones del titular. Al cerrar la decisión queda el botón para pedir otra versión. El invitado conserva únicamente los botones de opinión.

Para añadir el botón sobre un original confirmado, comprobá primero la huella de la copia entregada. Este comando de prueba valida sus bytes en el equipo.

```powershell
python -B -m envios.telegram habilitar-respuesta HUELLA_COMPLETA --simular
```

Con autorización y tras revisar el estado local, el mismo comando sin `--simular` usa [editMessageReplyMarkup](https://core.telegram.org/bots/api#editmessagereplymarkup) sobre el mensaje del titular. Comprueba bot, chat, tarjeta y acuse. Se mantienen pie, video, estado y opinión. El modo real también admite revisiones derivadas mediante su registro privado. Ante un resultado incierto, verificá el mensaje antes de repetir. [Las simulaciones de los ejemplos](simulacion.py) usan las versiones registradas de las cuatro series y los dos originales de Roblox sin abrir la base de entregas.

### Copia adicional solicitada

Cuando el titular pide otra copia de un video ya recibido, `python -B -m envios.telegram reenviar HUELLA_COMPLETA` permite enviarle una tarjeta de corrección privada con **↩️ Responder**. Usá la huella del MP4 de Telegram de la revisión confirmada. Para comprobar una versión original registrada sin enviar nada, añadí `--simular`. El botón requiere un receptor actualizado con `atender --asistente`.

[responder.py](responder.py) vincula la copia y la pregunta con la revisión original. Conserva su decisión y su menú. No vuelve a mandar el video al invitado. Se admite una tarjeta por revisión y destinatario. Si falta el acuse, verificá el chat antes de volver a intentarlo.

## Integrar un agente

La siguiente función de ejemplo se ejecutaría desde la raíz del proyecto. El motor le pasa la ruta de una versión revisada y la huella que obtuvo al terminarla. Una llamada real a `finalizar` inicia el envío privado. Para verificar la integración sin contacto externo se puede pasar `simular=True`.

```python
from envios.telegram import finalizar

def cerrar_revision(agente, archivo, episodio, version, huella):
    return finalizar(
        agente, archivo, f"{episodio} · {version}",
        sha_esperado=huella,
    )
```

- `agente` identifica la carpeta bajo `agentes/`, por ejemplo `8-bits-ia`.
- `archivo` es una ruta absoluta o relativa al directorio de ejecución. El MP4 debe estar dentro de `agentes/<agente>/resultados/`, sin enlaces a otros destinos. El máster puede superar 50 MB. La comprobación del contenedor complementa la revisión de contenido del agente.
- `titulo` identifica episodio y versión. El primer renglón también lo recibe el invitado. El título completo con el prefijo del agente admite hasta 200 caracteres. No incluir datos privados.
- `sha_esperado` vincula el archivo al control técnico del agente. El envío vuelve a verificar la misma huella antes de transmitir.
- Para procesos que no usan Python, invocar `python -m envios.telegram finalizar AGENTE ARCHIVO --titulo "Episodio · V2" --sha256 HUELLA`. Reservar esta orden para el paso final de la producción. Guardar o copiar un MP4 en una carpeta, por sí solo, no lo envía.

## Implementación y operación

| Archivo | Qué controla |
|---|---|
| [despacho.py](despacho.py) | Entrada común, comprobación del archivo, simulación y consulta previa para evitar duplicados. |
| [telegram.py](telegram.py) | Conexión, titular, botones, reserva del envío y registro local. |
| [subida.py](subida.py) | Transferencia sobre una sola tarjeta, verificación de acuses, pausas y recuperación. |
| [responder.py](responder.py) | Botón privado, copia solicitada y asociación de la respuesta con la versión. |
| [cambios.py](cambios.py) | Respuestas del titular, vínculo con la revisión, cola, cancelación y recuperación. |
| [modelo.py](modelo.py) y [pedido.py](pedido.py) | Lectura de la configuración de OpenAI, interpretación y validación de referencias. |
| [asistente.py](asistente.py) | Preguntas, trabajo de edición y entrega después de los controles. |
| [credencial.py](credencial.py) | Permite validar el `.env` general de la PC y exportar manualmente solo los tres datos del titular fuera del proyecto. |
| [simulacion.py](simulacion.py) | Ejemplos de cambios sin credenciales ni acceso a servicios. |
| [opinion.py](opinion.py) | Copia privada al invitado, saludo y opinión independiente. |
| [clave_telegram.py](clave_telegram.py) | Acceso a la configuración local. Los valores quedan fuera de la carpeta. |
| [__main__.py](__main__.py) | Entrada de consola para todo el proyecto. |

`python -m envios.telegram estado` consulta el historial local. `python -m envios.telegram atender` atiende las pulsaciones de ambos chats. Basta un receptor por bot, aunque varios agentes entreguen videos. Los comandos anteriores `python -m reals.telegram` siguen funcionando.

La revisión del titular y la opinión se guardan por separado. Una misma huella entregada al mismo titular y bot conserva su decisión. Si falta un acuse, consultá la [guía del bot](../../guias/bot.md) antes de repetir. Si únicamente se rechazó la copia, se puede recuperar esa copia por separado. Ningún botón publica en redes.
