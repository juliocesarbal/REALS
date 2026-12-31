# Estado general

**Organización local · 31 de diciembre de 2026 UTC.** La base común y cuatro carpetas de agentes están preparadas. La V4 de Roblox IA se conserva íntegra y las otras tres líneas tienen guías de diseño. No se han puesto en producción motores para ellas.

| Línea | Próxima decisión cuando se retome |
|---|---|
| [Roblox IA](agentes/roblox-ia/PENDIENTES.md) | Retomar por separado las fuentes abiertas y el contraste de ediciones. Conservar el historial de la V4. |
| [8 bits IA](agentes/8-bits-ia/PENDIENTES.md) | Elegir una dirección visual y evaluar la primera prueba de sprites. |
| [Salud IA](agentes/salud-ia/PENDIENTES.md) | Definir el tema y el procedimiento de verificación de afirmaciones y de privacidad. |
| [Video generativo IA](agentes/generativo-ia/PENDIENTES.md) | Elegir el tipo de pieza y evaluar la continuidad y el coste de una muestra. |

## Común al equipo

La [arquitectura](ARQUITECTURA.md) y la [entrega compartida por Telegram](envios/telegram/README.md) están integradas. Al desarrollar cada motor nuevo habrá que conectar su propio control final a `finalizar`. Roblox IA ya usa esa interfaz.

- **Repositorio.** Julio hará manualmente la primera publicación privada. La [guía de colaboración](guias/repositorio.md) explica la separación de carpetas, cómo añadir una línea y qué comprobar antes de publicar.
- **Bot.** Mantener separadas aprobación y opinión. Queda recomendada la [rotación del token compartido previamente](guias/bot.md#datos-privados-y-rotación) mediante la terminal local, sin introducirlo en los archivos del proyecto.
- **Operación futura.** La publicación automática y el VPS siguen en pausa. La [guía preliminar del servidor para Roblox](agentes/roblox-ia/guias/vps.md) parte de hardware supuesto.

No hay tareas de contenido programadas. [Volver al índice](README.md).
