# Corregir un video desde Telegram

[Inicio](../README.md) · [Bot y dos roles](bot.md) · [Motor de Roblox IA](../agentes/roblox-ia/reals/edicion.py) · [Pruebas](../reals/README.md)

**Usá Responder sobre el video que recibiste del bot en tu chat privado.** El mensaje del titular autoriza la corrección de esa versión. Si falta un dato, el asistente pregunta en el mismo chat. Respondé directamente a la pregunta. Cuando el encargo está claro, se inicia la edición sin una segunda aprobación.

| Si escribís en la comedia | Qué debería pasar |
|---|---|
| En el minuto 1, segundo 15 no me gusta esa parte. | Pregunta qué querés cambiar y conserva el tiempo. |
| En 01:15 acercá la cámara un 8 % en ese plano. | Aplica el cambio al plano de Sheyla que comprende el segundo 75. |
| Solo en el fotograma 2250, bajá un poco la luz. | Ajusta un solo cuadro. Los índices empiezan en cero. |
| De 01:14 a 01:16 poné a Sheyla sorprendida. | Ajusta la expresión en ese intervalo, con fin exclusivo. |
| En 01:15 que Sheyla hable más tranquila, con las mismas palabras. | Conserva la voz elegida y el guion. Pide una interpretación de esa intervención por MCP si hace falta. |
| Que Sheyla hable más tranquila en todo el episodio. | Aplica el tono a sus intervenciones. Reutiliza las que ya coinciden. |
| En 01:15 que Sheyla diga «Ya casi termino, me quedan unos detalles». | Actualiza la frase, la locución y los subtítulos dentro del tiempo disponible. |

El bot devuelve un MP4 nuevo cuando supera los controles. El titular recibe su tarjeta y, tras el acuse, el invitado configurado recibe la copia para opinar. Solo el titular conversa con el asistente. Las decisiones y opiniones anteriores se conservan. Para acumular cambios, respondé a **la nueva versión**. Si elegís una anterior, el punto de partida vuelve a ser esa revisión.

## Preparación en este equipo

1. Conservá la [configuración privada del bot](bot.md#uso-en-windows) y las copias que ya se entregaron. La base local vincula mensaje, destinatario y huella del archivo. El motor necesita los [recursos locales de Roblox IA](../agentes/roblox-ia/recursos/README.md), las [dependencias](../agentes/roblox-ia/requirements.txt), las voces, la música aportada, Node, el navegador y FFmpeg.
2. En el `.env` de la raíz completá `OPENAI_API_KEY` para interpretar los mensajes con [Responses y salida estructurada](https://developers.openai.com/api/docs/guides/structured-outputs). `OPENAI_MODEL` queda en `gpt-5.4-mini`. La [API se factura aparte de ChatGPT](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform). El archivo está excluido de Git. En una carpeta sincronizada como OneDrive conviene guardar las dos líneas de la [plantilla](../.env.example) en `~/.reals/telegram/.env`. Si existe, ese archivo sustituye al de la raíz. Las variables del proceso tienen prioridad. Nunca pegues claves en Telegram.
3. Usá la [sesión de ChatGPT de Codex CLI](https://learn.chatgpt.com/docs/auth) del usuario local. El receptor permanece abierto y crea un [proceso de Codex](https://learn.chatgpt.com/docs/non-interactive-mode) por pedido. No hace falta dejar un chat de escritorio esperando mensajes.
4. Para guion y voz, conservá conectado el [MCP de ElevenLabs](https://elevenlabs.io/docs/eleven-creative/mcp) en Codex mediante OAuth. Las tomas nuevas pueden gastar créditos del espacio conectado. El asistente usa el complemento de Codex sin pedir una clave adicional de voz. El [adaptador manual de API directa](../agentes/roblox-ia/guias/eleven-api.md) es independiente.

### Comprobar antes de activar

Desde la raíz, esta demostración es local. Usa respuestas de ejemplo y no necesita credenciales, base de entregas, conexión, render ni créditos.

```powershell
python -B -m envios.telegram atender --asistente --simular
```

Estas comprobaciones separadas consultan la sesión local y la disponibilidad del conector. La segunda inicia un [Codex App Server](https://learn.chatgpt.com/docs/app-server) temporal por entrada y salida estándar. Verifica la conexión OAuth y las herramientas de voz sin iniciar una generación.

```powershell
codex login status
python -B -m reals.correcciones.mcp_voz
```

### Activar el receptor local

**Solo puede haber un receptor por bot.** Si ya está funcionando `atender` con los botones, [identificá y cerrá ese receptor](bot.md#uso-en-windows) antes de iniciar el modo con asistente. Este comando sí conecta a Telegram y habilita las correcciones y entregas privadas.

```powershell
python -B -u -m envios.telegram atender --asistente
```

Mantené el equipo encendido y conectado. El modo anterior `atender` sigue disponible para usar únicamente los botones. No hay servicio instalado, publicación ni despliegue en el VPS. Al preparar otra máquina habrá que autenticar allí tanto Codex como el complemento, recuperar por separado los recursos y el historial privados y verificar el render en su hardware.

## Operación y recuperación

- `/estado` muestra hasta cuatro pedidos recientes. Como respuesta a un video muestra los de esa revisión. También se puede consultar `python -B -m envios.telegram estado` en el equipo.
- Respondé `/cancelar` al video, a la pregunta o al aviso del pedido mientras esté pendiente. La edición iniciada no se interrumpe desde el chat. Los botones de esperar o denegar actúan sobre la revisión que ya recibiste.
- Hay un pedido activo por revisión. Una pregunta pendiente vence a las 24 horas. Mandá texto breve, de hasta 1.800 caracteres por mensaje, sin enlaces ni credenciales. Los mensajes reenviados, los grupos y los adjuntos quedan fuera del flujo.
- Si figura `sin confirmar`, `interrumpido` o `revisar copia`, comprobá el historial y el chat correspondiente antes de repetir. En caso de duda con una toma de voz, revisá también el historial de ElevenLabs. Se conservan las reservas incompletas para evitar repetir una generación pagada. Una nueva consulta de estado nunca vuelve a sintetizar la voz.
- Si una frase no cabe en su tiempo o faltan recursos, se detiene la entrega. Usá una frase más breve si corresponde. Conservá la versión anterior y revisá el control local en `resultados/<episodio>/vNN/`. Las tomas confirmadas en `resultados/voces-api/` se reutilizan por huella.

## Alcance comprobado y límites

El [registro local](../reals/correcciones/__init__.py) vincula las copias entregadas de [Hablar con un humano V1](../agentes/roblox-ia/produccion/hablar-con-un-humano/README.md) y [La última letra V4 con Numbers](../agentes/roblox-ia/produccion/musica/numbers-v4.md) con sus motores. También reconoce las revisiones generadas por este flujo. La primera dura 120 s a 30 fps. Su cuadro 2250 corresponde a 01:15 y a la intervención 18. La segunda dura 59,633 s y requiere otra marca de tiempo. Las otras tres temáticas siguen en diseño.

Se pueden ajustar zoom, desplazamiento de cámara, luz, expresiones de personajes disponibles, guion y tono. Se mantienen el reparto, las identidades vocales, la duración, la música y la estructura de escenas. Para volver al encuadre original de una revisión, respondé al video anterior a ese cambio. Los valores visuales neutros conservan los ajustes acumulados.

Antes de solicitar una toma se comprueban la música, los insumos de voz, el kit de la escena, Node, FFmpeg y el navegador. Un cambio puntual puede requerir renderizar y codificar el episodio completo. Las comprobaciones técnicas incluyen cuadros, resolución, audio, sonoridad, duración, tamaño y huella. La valoración artística sigue en manos del titular.

El [diálogo](../envios/telegram/modelo.py) envía a OpenAI el texto del intercambio y una ficha con las intervenciones y sus tiempos, con `store: false`. Los modelos trabajan con esos datos, sin ver el MP4. [Codex](../reals/correcciones/codex.py) devuelve una pregunta o un plan de edición en JSON. El motor valida el plan antes de aplicarlo. Una sesión separada del [conector de voz](../reals/correcciones/mcp_voz.py) solo puede pedir la toma prevista y consultar su estado. El texto de Telegram nunca se ejecuta como comando.

La [bandeja](../envios/telegram/cambios.py) guarda en SQLite, fuera del repositorio, el diálogo pendiente, el estado y la relación entre versiones. Al cerrar un pedido se limpian la conversación y la orden. Se conserva el plan aplicado para reconstruir la revisión y seguir editándola. Protegé la base y sus copias. Solo se comparte con el invitado el video y la tarjeta de opinión.
