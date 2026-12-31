# Corregir un video desde Telegram

[Inicio](../README.md) · [Bot y dos roles](bot.md) · [Motor de Roblox IA](../agentes/roblox-ia/reals/edicion.py) · [Pruebas](../reals/README.md)

## Qué podés pedir en cada diseño

En tu chat privado tocá **↩️ Responder** debajo del MP4. Escribí `/ayuda` si querés ver las opciones de ese diseño. Telegram abre una pregunta vinculada al video. Escribí ahí el cambio. También podés usar la opción **Responder** de Telegram directamente sobre el video. Si falta un dato, contestá a la pregunta en ese mismo hilo. El botón solo abre el diálogo. Cuando el pedido queda claro, el asistente inicia la corrección.

| Video | Ejemplo que reconoce el bot | Qué cambia |
|---|---|---|
| [El tercer golpe V2 y V3](../agentes/historias-ia/guias/retoques.md) | Cambiá los guantes de Nico a verde. | El cuero de los guantes de Nico. La V3 mantiene *Family Affair (Radio Edit)* y la V2 su propia música. |
| [La última curva V1](../agentes/historias-ia/guias/retoques.md) | De 00:35 a 00:40 pintá el casco de Lía verde. | El casco durante esos cinco segundos. La bicicleta mantiene su pintura. |
| [El último farol V2 y V3](../agentes/minecraft-ia/guias/retoques.md) | Cambiá la luz del farol a violeta. | La luz del objeto en sus apariciones. La V3 conserva la música un 20 % más baja que la V2. |
| [¿Dónde quedó mi dibujo? V2](../agentes/anime-tech-ia/guias/retoques.md) | Entre 00:14 y 00:17, poné el pelo de Nia de color rosa y los auriculares verdes. | Dos materiales en la misma revisión. |
| [El tren de la lluvia V1](../agentes/ascii-ia/guias/retoques.md) | Poné la lluvia de código intensa. | Densidad de los caracteres que caen. |
| [Flor de señal V1](../agentes/ascii-ia/guias/retoques.md) | Del segundo 4 al 10 dejá la flor en tonos menta y ocultá la consola. | Tinta ASCII y franja inferior durante seis segundos. |
| [Los cuatro pilotos y las cinco piezas largas](referencias.md) | Bajá un poco la música en todo el video. | Reduce el fondo en 3 dB y conserva la grabación. |

**Para sumar ajustes, respondé a la versión nueva.** Si querés partir de una versión anterior, respondé a esa. Cada tarjeta conserva su decisión, incluso después de aprobar o denegar. El invitado solo recibe la nueva copia de opinión cuando Telegram confirma el video del titular.

### Tiempo, pistas y subtítulos

- «En 00:37» selecciona el plano que contiene ese segundo. «De 00:37 a 00:42» termina justo antes de 00:42. «En el cuadro de 00:37» elige un solo fotograma. Los números de cuadro empiezan en cero.
- Para cámara y luz, las órdenes con porcentajes explícitos se pueden resolver en el equipo. Probá «En 00:10 acercá la cámara un 8 %» o «De 00:08 a 00:12 bajá la luz un 15 %». Se puede acercar hasta un 50 %, alejar hasta un 25 % y variar la luz hasta un 50 %. Si alejás la imagen, se extienden los bordes con fondo desenfocado.
- En todas las versiones de estas cuatro series se admiten encuadre, luz y volumen de la música. Pedí «bajá un poco» para −3 dB, «bajá mucho» para −9 dB, «subí» para +4 dB y «restaurá el volumen original de la música» para volver al nivel de partida. Los ajustes de pista se calculan con respecto al montaje original.
- En las versiones con locución también podés ajustar la voz y los efectos por separado, silenciar la música o los efectos, cambiar una frase o el tono y modificar la posición, el tamaño, el color de la palabra destacada o la visibilidad de los subtítulos. Los tres pilotos narrados conservan sus diseños iniciales. Los accesorios de las animaciones largas pertenecen a sus respectivos catálogos.
- Las dos aperturas ASCII son instrumentales. Admiten cambios de tinta y consola. El tren admite también lluvia y pez. No hay una voz que reemplazar ni se puede silenciar la única pista.
- Los cambios de materiales afectan las apariciones dentro del tramo elegido. Si un accesorio queda fuera del encuadre durante ese tramo, elegí otro momento. Un cambio de guion conserva el personaje, su voz y la duración de la escena. Los nuevos audios pueden consumir créditos.

### Roblox IA

| Si escribís en la comedia | Qué debería pasar |
|---|---|
| En el minuto 1, segundo 15 no me gusta esa parte. | Pregunta qué querés cambiar y conserva el tiempo. |
| En 01:15 acercá la cámara un 8 % en ese plano. | Aplica el cambio al plano de Sheyla que comprende el segundo 75. |
| En el minuto 1.20 hacé almendradas las uñas de Sheyla. | Ajusta las cuatro uñas durante el primer plano de la mano con la lima. Conserva los dos planos siguientes y el diálogo. |
| Mejorá las salteñas en todos los frames donde aparezcan. | Usa el modelo con masa dorada y repulgue en la mano, en la mesa, en el aire y en la caída. |
| Cambiale el pelo a Julio por negro. | Aplica el color en todas sus apariciones, incluido el mapa y el cierre. |
| En todo el video, mejorá las salteñas y poné el pelo de Julio negro. | Prepara una sola versión con los dos cambios y mantiene las correcciones previas. |
| De 00:10 a 00:13 restaurá el pelo original de Julio. | Vuelve al color de la primera versión en ese tramo. Conserva los demás cambios. |
| Solo en el fotograma 2250, bajá un poco la luz. | Ajusta un solo cuadro. Los índices empiezan en cero. |
| De 01:14 a 01:16 poné a Sheyla sorprendida. | Ajusta la expresión en ese intervalo, con fin exclusivo. |
| En 01:15 que Sheyla hable más tranquila, con las mismas palabras. | Conserva la voz elegida y el guion. Pide una interpretación de esa intervención por MCP si hace falta. |
| Que Sheyla hable más tranquila en todo el episodio. | Aplica el tono a sus intervenciones. Reutiliza las que ya coinciden. |
| En 01:15 que Sheyla diga «Ya casi termino, me quedan unos detalles». | Actualiza la frase, la locución y los subtítulos dentro del tiempo disponible. |

**Para un cambio general alcanza con decir «todo el video» o «todos los frames».** También vale como respuesta a una aclaración sobre el tiempo. Las referencias del asistente no sustituyen las marcas que escribiste. Si pedís cambiar el aspecto de un objeto o el pelo de un personaje sin acotar el tiempo, el asistente entiende todas sus apariciones. Si le pedís «solo en esa escena» sin indicar cuál, conserva el pedido y pregunta por el intervalo. Si ya está aplicado en todo el tramo, te avisa antes de volver a producirlo.

## Preparación en este equipo

1. Conservá la [configuración privada del bot](bot.md#uso-en-windows) y las copias que ya se entregaron. La base local vincula mensaje, destinatario y huella del archivo. Para las cuatro líneas nuevas se necesitan los recursos y las dependencias de [su propia guía](flujo.md#qué-varía-según-el-agente), los originales de imagen y audio y los montajes editables. Para Roblox se necesitan los [recursos locales de Roblox IA](../agentes/roblox-ia/recursos/README.md), las [dependencias](../agentes/roblox-ia/requirements.txt), las voces, la música aportada, Node, el navegador y FFmpeg.
2. En el `.env` de la raíz completá `OPENAI_API_KEY` para interpretar los mensajes con [Responses y salida estructurada](https://developers.openai.com/api/docs/guides/structured-outputs). `OPENAI_MODEL` queda en `gpt-5.4-mini`. La [API se factura aparte de ChatGPT](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform). El archivo está excluido de Git. En una carpeta sincronizada como OneDrive conviene guardar las dos líneas de la [plantilla](../.env.example) en `~/.reals/telegram/.env`. Si existe, ese archivo sustituye al de la raíz. Las variables del proceso tienen prioridad. Nunca pegues claves en Telegram.
3. Usá la [sesión de ChatGPT de Codex CLI](https://learn.chatgpt.com/docs/auth) del usuario local. El receptor permanece abierto. Los pedidos literales del catálogo de las cuatro series se resuelven localmente. Los que requieren planificación abren un [proceso de Codex](https://learn.chatgpt.com/docs/non-interactive-mode). No hace falta dejar un chat de escritorio esperando mensajes.
4. Para guion y voz, conservá conectado el [MCP de ElevenLabs](https://elevenlabs.io/docs/eleven-creative/mcp) en Codex mediante OAuth. Las tomas nuevas pueden gastar créditos del espacio conectado. El asistente usa el complemento de Codex sin pedir una clave adicional de voz. El [adaptador manual de API directa](../agentes/roblox-ia/guias/eleven-api.md) es independiente.

### Comprobar antes de activar

Ejecutá los comandos de Python desde la raíz `REALS`, donde están `envios` y `agentes`. Si estás en `Proyectos`, entrá con `Set-Location .\REALS`. Si estás en `Escritorio`, usá `Set-Location .\Proyectos\REALS`. El comando `Set-Location ..` sirve para volver a la raíz solo si estás un nivel por debajo, por ejemplo en `REALS\reals`. Esta demostración usa respuestas de ejemplo y no necesita credenciales, base de entregas, conexión, render ni créditos.

```powershell
python -B -m envios.telegram atender --asistente --simular
```

Estas comprobaciones separadas consultan la sesión local y la disponibilidad del conector. La segunda inicia un [Codex App Server](https://learn.chatgpt.com/docs/app-server) temporal por entrada y salida estándar. Verifica la conexión OAuth y las herramientas de voz sin iniciar una generación.

```powershell
codex login status
python -B -m reals.correcciones.mcp_voz
```

### Activar el receptor local

**Solo puede haber un receptor por bot.** Si ya funciona con `--asistente`, dejalo activo. Si funciona únicamente con los botones y querés habilitar las correcciones, [identificá y cerrá ese receptor](bot.md#uso-en-windows) antes de iniciar el modo con asistente.

En Windows, si el receptor está apagado, podés abrir [iniciar.cmd](../envios/telegram/iniciar.cmd) en `REALS\envios\telegram` con doble clic. Localiza la raíz del proyecto por su propia ubicación y vuelve a la carpeta anterior al salir. Dejá la ventana abierta mientras lo uses. Para probarlo sin conexión, ejecutá `.\envios\telegram\iniciar.cmd --simular` desde la raíz.

También podés iniciar el receptor con Python desde la raíz. El siguiente comando conecta a Telegram y habilita las correcciones y entregas privadas.

```powershell
python -B -u -m envios.telegram atender --asistente
```

Mantené el equipo encendido y conectado. El modo anterior `atender` sigue disponible para usar únicamente los botones. No hay servicio instalado, publicación ni despliegue en el VPS. Al preparar otra máquina habrá que autenticar allí tanto Codex como el complemento, recuperar por separado los recursos y el historial privados y verificar el render en su hardware.

## Operación y recuperación

- Respondé `/ayuda` al video o a su pregunta para ver los controles de esa edición y un ejemplo. La consulta es local, no abre un pedido ni genera voz.
- `/estado` muestra hasta cuatro pedidos recientes. Como respuesta a un video muestra los de esa revisión. También se puede consultar `python -B -m envios.telegram estado` en el equipo.
- Respondé `/cancelar` al video, a la pregunta o al aviso del pedido mientras esté pendiente. La edición iniciada no se interrumpe desde el chat. Los botones de esperar o denegar actúan sobre la revisión que ya recibiste.
- Hay un pedido activo por revisión. Una pregunta pendiente vence a las 24 horas. Mandá texto breve, de hasta 1.800 caracteres por mensaje, sin enlaces ni credenciales. Los mensajes reenviados, los grupos y los adjuntos quedan fuera del flujo.
- Si figura `en recuperación`, dejá el receptor activo. Va a comprobar el mensaje reservado antes de reintentar. La copia de 720p y el máster se conservan. El reintento usa la misma revisión y evita repetir la edición o la locución.
- Si figura `sin confirmar`, `interrumpido` o `revisar copia`, comprobá el historial y el chat correspondiente antes de repetir. En caso de duda con una toma de voz, revisá también el historial de ElevenLabs. Se conservan las reservas incompletas para evitar repetir una generación pagada. Una nueva consulta de estado nunca vuelve a sintetizar la voz.
- Si una frase no cabe en su tiempo o faltan recursos, se detiene la entrega. Usá una frase más breve si corresponde. Conservá la versión anterior y revisá el control local en `resultados/<episodio>/vNN/`. Las tomas confirmadas en `resultados/voces-api/` se reutilizan por huella.

## Alcance comprobado y límites

El [registro local](../reals/correcciones/__init__.py) vincula doce originales y las correcciones sucesivas de cinco motores. El 31 de diciembre de 2026 Telegram confirmó el botón en los doce mensajes originales del titular. Las cuatro series nuevas conservan sus tiempos, pistas y materiales de partida, incluso al ramificar una revisión antigua. El [editor local de series](../reals/correcciones/editar_serie.py) comprueba la copia de origen y reconstruye cada combinación en una carpeta nueva. Una pieza creada fuera del flujo necesita una inscripción explícita de su huella y edición de origen antes de aceptar pedidos.

En Roblox IA están registrados [Hablar con un humano V1](../agentes/roblox-ia/produccion/hablar-con-un-humano/README.md) y [La última letra V4 con Numbers](../agentes/roblox-ia/produccion/musica/numbers-v4.md). La primera dura 120 s a 30 fps. Su cuadro 2250 corresponde a 01:15 y a la intervención 18. La segunda dura 59,633 s y requiere otra marca de tiempo.

En Roblox se pueden ajustar zoom, desplazamiento de cámara, luz, expresiones de personajes disponibles, guion y tono. Se mantienen el reparto, las identidades vocales, la duración, la música y la estructura de escenas. Para volver al encuadre original de una revisión, respondé al video anterior a ese cambio. Los valores visuales neutros conservan los ajustes acumulados.

En la comedia también está disponible la [forma almendrada de las uñas](../agentes/roblox-ia/reals/reencuadre/manicura.js). `Minuto 1.20` y `01:20` indican 80 segundos. El primer plano de la lima va de 01:20,055 a 01:21,115 y ocupa los cuadros 2402 a 2433. Una indicación sobre las uñas en ese segundo se aplica a toda esa toma. Si pedís exclusivamente el cuadro 2400, todavía se ve la cara del plano anterior y el bot pide precisar el cuadro. El motor solo admite la forma y la toma descritas.

En [Hablar con un humano](../agentes/roblox-ia/produccion/hablar-con-un-humano/README.md#v3--las-salteñas-y-el-pelo-de-julio) se puede elegir entre la salteña original y la horneada. El [catálogo de aspecto](../agentes/roblox-ia/reals/reencuadre/__init__.py) admite el pelo original de cada uno de los diez personajes y doce colores. Podés elegir negro, castaño, castaño oscuro, rubio, pelirrojo, rojo, blanco, gris, azul, verde, violeta o rosa. Los nuevos objetos y materiales requieren integración en la escena 3D. El catálogo de la comedia no se aplica al episodio del aula.

Antes de solicitar una toma se comprueban los recursos de la revisión. En Roblox se verifican también el kit de escena, Node, FFmpeg y el navegador. Un cambio puntual puede requerir renderizar y codificar el episodio completo. Las comprobaciones técnicas incluyen cuadros, resolución, audio, sonoridad, duración, tamaño y huella. La valoración artística sigue en manos del titular.

El [diálogo](../envios/telegram/modelo.py) reconoce localmente las indicaciones inequívocas de manicura, [aspecto de Roblox](../envios/telegram/alcance.py) y [materiales, mezcla y subtítulos de las series](../envios/telegram/pedido_series.py). Para el resto envía a OpenAI el texto del intercambio y una ficha con las intervenciones y sus tiempos, con `store: false`. Los modelos trabajan con esos datos, sin ver el MP4. [Codex](../reals/correcciones/codex.py) devuelve una pregunta o un plan de edición en JSON. El motor comprueba el intervalo, cada elemento y su valor antes de aplicar el plan. Una sesión separada del [conector de voz](../reals/correcciones/mcp_voz.py) solo puede pedir la toma prevista y consultar su estado. El texto de Telegram nunca se ejecuta como comando.

La [bandeja](../envios/telegram/cambios.py) guarda en SQLite, fuera del repositorio, el diálogo pendiente, el estado y la relación entre versiones. Al cerrar un pedido se limpian la conversación y la orden. Se conserva el plan aplicado para reconstruir la revisión y seguir editándola. Protegé la base y sus copias. Solo se comparte con el invitado el video y la tarjeta de opinión.
