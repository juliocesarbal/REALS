# Flujo de Salud IA

Este flujo complementa el [flujo común](../../../guias/flujo.md). Se aplicará cuando Julio encargue el trabajo.

1. **Delimitar la pregunta.** Acordar qué debe entender el público al final, para quién se explica y qué queda fuera.
2. **Contrastar la información.** Preparar una [ficha de fuentes](../investigacion/README.md) por afirmación. Si hay discrepancias relevantes, conservarlas y limitar el alcance de la explicación a lo verificable.
3. **Diseñar la explicación.** En el [guion](../produccion/README.md), asociar cada escena a su fuente. Distinguir lo que representa el dibujo de lo que simplifica. Reservar el menú creativo para decisiones de presentación.
4. **Revisar la versión completa.** Una persona con competencia en el tema, independiente de las decisiones creativas, coteja texto, rótulos e imágenes con las fuentes. Comprueba también privacidad y metadatos. Registra en la ficha la versión, fecha, función de quien revisa, observaciones y dictamen. Si hay correcciones, revisa de nuevo la versión corregida.
5. **Solicitar opinión solo por encargo expreso.** Tras la revisión humana favorable, comprobar que la versión carece de datos personales y que no se ha enviado ya. Usar el bot común de dos chats. Julio decide y el segundo destinatario opina. Ante una respuesta incierta, comprobar el estado antes de reintentar.

Para la [entrega privada por Telegram](../../../envios/telegram/README.md), el futuro motor llamará a `finalizar(agente, archivo, titulo)` de `envios.telegram` solo al marcar como terminada una revisión autorizada que haya superado todos sus controles. Los borradores nunca generan envíos.

Una decisión creativa no autoriza publicar ni programar un envío a redes.

[Volver a Salud IA](../README.md)
