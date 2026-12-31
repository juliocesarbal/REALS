# Del guion a la revisión privada

1. **Preparar el episodio.** Guarda el guion en `produccion/<episodio>/guion.md`. Divide la acción en planos y enlaza cada [ficha](../produccion/README.md) con sus [referencias](../investigacion/README.md).
2. **Prever la continuidad.** Describe la posición de cada personaje, su mirada, el vestuario, los objetos y la luz al terminar un plano y al comenzar el siguiente. Explica cualquier cambio intencional.
3. **Registrar las tomas.** Tras la autorización, guarda cada intento en `resultados/<episodio>/v01/` con un identificador como `P01-T01`. Registra junto a la toma la fecha, la instrucción exacta, los recursos usados, el modelo y su versión, los ajustes y la semilla si existe. Separa el coste estimado del real, indica la moneda o los créditos e incluye los descartes en el total.
4. **Revisar el montaje.** Compara los fotogramas a ambos lados de cada corte. Reproduce la secuencia para detectar parpadeos, deformaciones y saltos de movimiento. Comprueba los textos y la sincronía del audio. Anota qué toma se eligió y por qué.
5. **Cerrar la versión.** Guarda el máster sin música y la copia de revisión con sus respectivas huellas. Si cambia una revisión cerrada, abre la versión siguiente, por ejemplo `v02/`, y registra los cambios. Reutiliza las tomas válidas.
6. **Entregar en privado.** Cuando corresponda, sigue el [flujo común](../../../guias/flujo.md). Julio decide y la segunda persona opina. Verifica la entrega en cada chat antes de reintentar. Ninguna respuesta activa una publicación.

Para la [entrega privada por Telegram](../../../envios/telegram/README.md), el futuro motor llamará a `finalizar(agente, archivo, titulo)` de `envios.telegram` solo al marcar como terminada una revisión autorizada que haya superado todos sus controles. Los borradores nunca generan envíos.
