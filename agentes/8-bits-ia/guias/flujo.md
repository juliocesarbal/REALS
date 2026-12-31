# Del guion a la prueba local

**Flujo propuesto.** Los valores de partida se ajustarían tras ver la primera toma.

1. **Guion.** Escribir qué quiere el personaje y qué decisión cambia el desenlace. En el [desglose de planos](../produccion/README.md), reservar un instante para reconocer la pista antes de la reacción.
2. **Diseño.** Explorar variantes con IA a partir de una descripción propia. Elegir una silueta, fijar las proporciones y dibujar las poses en una sola cuadrícula. Probar una paleta de 16 colores con tonos diferenciados para fondo, personaje y pista.
3. **Montaje.** Situar los sprites por su punto de apoyo. Mover la cámara y los objetos en píxeles enteros de la cuadrícula. Ajustar el tiempo de cada pose a la acción y reservar espacio para los subtítulos.
4. **Escala.** Probar un lienzo de 180 × 320 píxeles y ampliarlo 6 veces hasta 1080 × 1920 con vecino más cercano. Cada píxel de origen debe ocupar un bloque uniforme de 6 × 6 en la imagen sin comprimir.
5. **Revisión.** Avanzar fotograma a fotograma en un desplazamiento y buscar bordes borrosos, pies que resbalan o cambios de color. Ver la toma a velocidad normal y sin sonido en un móvil. Comprobar que se identifica la pista y se lee el texto completo sin tapar el gesto.

Anotar los [hallazgos](../investigacion/README.md) antes de retocar la toma. Si se conserva una salida local, usar `resultados/<episodio>/v01/` y una versión nueva para cada corrección. Una prueba local termina sin envíos.

Para la [entrega privada por Telegram](../../../envios/telegram/README.md), el futuro motor llamará a `finalizar(agente, archivo, titulo)` de `envios.telegram` solo al marcar como terminada una revisión autorizada que haya superado todos sus controles. Los borradores nunca generan envíos.

[Volver a 8 bits IA](../README.md)
