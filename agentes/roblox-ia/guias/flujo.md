# Flujo de Roblox IA

[Guía narrativa](guia-serie.md) · [Índice técnico](README.md) · [Piloto elegido](../produccion/la-ultima-letra/README.md) · [Flujo común](../../../guias/flujo.md)

1. **Elegir la premisa.** Comparar las [fichas](../fichas/README.md) por red e idioma. Atribuir cada desenlace a la versión donde se comprobó.
2. **Escribir y diseñar.** Preparar guion, reglas, personajes propios y pistas visibles en [producción](../produccion/README.md). Mantener el formato vertical y la legibilidad de los rótulos.
3. **Fijar las voces.** Registrar tomas y marcas de tiempo. Ordenar la cámara y las acciones alrededor de las pausas del diálogo.
4. **Montar la escena.** El [adaptador](../reals/motor.py) trabaja sobre una copia aislada del [kit local](../recursos/README.md). Conservar la exportación limpia.
5. **Mezclar y verificar.** Adaptar la intensidad del fondo al nuevo guion. Revisar el video vertical completo y la inteligibilidad de la voz sin perder las señales sonoras.
6. **Revisar en privado.** Una nueva versión solicitada se conserva en [resultados](../resultados/README.md). Cuando sea la mezcla final autorizada, añadir `--finalizar "Nombre del episodio · V2"` a `python -m reals.mezcla`. Tras superar los controles se envía por el [módulo común](../../../envios/telegram/README.md). Omitir esa opción en los borradores. Para la base limpia, `python -m reals.entrega preparar` trabaja en local y `cerrar` solicita la entrega. La publicación está aplazada.

Si el máster supera los 50 MB, mezclar primero en local sin `--finalizar`. Preparar una copia de envío por debajo de ese límite y validar su duración, resolución, audio y huella. El [episodio de dos minutos](../produccion/hablar-con-un-humano/README.md) incluye una exportación de dos pasadas. La copia se revisa desde la raíz con `python -B -m envios.telegram finalizar` y la opción `--simular` antes de autorizar el envío de esa misma huella.

## Corregir una entrega por Telegram

El [asistente común](../../../guias/correcciones.md) entrega el plan comprobado a [edicion.py](../reals/edicion.py). [Interpretación](../reals/interpretacion/) conserva las tomas vigentes y obtiene las nuevas con el MCP de ElevenLabs de Codex. [Reencuadre](../reals/reencuadre/) aplica los ajustes sobre una copia temporal de la escena 3D. [Exportación](../reals/revision/exportacion.py) controla las pistas y guarda `voz-efectos.mp4`, `revision.mp4`, `telegram.mp4` y `control/exportacion.json` en una carpeta de versión nueva. El asistente cierra la revisión con la huella de `telegram.mp4`.

Los ejemplos del motor se ejecutan desde `agentes/roblox-ia/`. Las órdenes del bot se documentan desde la raíz del repositorio. La [lista de pendientes](../PENDIENTES.md) distingue lo realizado de las pruebas futuras.
