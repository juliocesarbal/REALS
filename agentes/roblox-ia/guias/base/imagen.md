# Imagen y continuidad en formato vertical

**Comprueba la regla con el teléfono en silencio.** En el piloto se debe poder señalar qué letra desapareció, qué mitad del pan sobra y desde qué lado llega la llamada. Si una pista solo se entiende al ampliar la imagen, cambia el encuadre antes de animar el resto.

## Fijar el reparto y el lugar

1. Dibuja varias siluetas a la misma altura. Compara de frente, de perfil y con los brazos levantados, primero en negro y después con color. Reduce a tamaño de miniatura. Elige las dos que se reconocen incluso al tapar el torso.
2. Conserva una ficha por personaje. [Nico](../../produccion/motor/3-personaje/nico.json) tiene doble visera turquesa y una N. [Lía](../../produccion/motor/3-personaje/lia.json) se reconoce por sus rizos y dos hojas sobre la cabeza. Las pecas relacionan a los hermanos. Prueba juntos los rostros que exige el [guion](guion.md), en especial el paso de la sorpresa a la vergüenza.
3. Traza el eje de la escena desde el punto de vista del público. En el salón, Nico está a la izquierda y la silla coral a la derecha. La servilleta de cada lado identifica la merienda. La [hoja de utilería](../../produccion/arte-utileria.md) detalla cómo mover la tapa, el dibujo, la silla y el pan.
4. Compara dos imágenes del mismo instante. Revisa el tamaño de la cabeza, el contraste de la pista y la distancia de cámara. Modifica una variable por intento. Si la tapa oculta la hoja, prueba una vista lateral elevada antes de cambiar la luz.

## Fotografías de control del piloto

Con el [motor](../../reals/motor.py) preparado y la [voz editada](voz.md) disponible en la copia de trabajo, ejecuta desde la carpeta del agente. La lista de segundos usa punto decimal y comas sin espacios. El borrador mide 540 × 960.

```powershell
python -m reals.motor foto --historia la-ultima-letra --alto 960 --t 1.52,1.82,20.2,28,29.5,37.61,37.96,40.2,40.46,40.72,46.8,55
```

Revisa los JPG de `resultados/la-ultima-letra/foto/` en orden. Conserva la primera tanda si necesitas compararla con otra. Usa `--salida` con una carpeta distinta para cada versión.

| Segundo aproximado | Qué mirar | Si falla |
|---|---|---|
| 1,52 y 1,82 | En el mismo encuadre se pasa de NICO a NIC con el hueco a la derecha. | Revisa las cuatro posiciones del [marcador](../../produccion/motor/2-mundo/motor/marcador.js) y el destello sobre el tablero. |
| 20,2 | Se distinguen dos mitades de pan y dos servilletas. | Sube la cámara y comprueba que el subtítulo deja ver los bordes. |
| 28 y 29,5 | Primero se puede contar a la familia. Después se reconoce a la niña. | Mantén el dibujo frontal y quieto. Acerca el detalle después de mostrar la hoja completa. |
| 37,61 y 37,96 | Dos impactos del lado de la silla, a la derecha del pupitre. | Retira la merienda de ese plano y revisa los anillos ámbar. |
| 40,20 · 40,46 · 40,72 | Tres impactos a la izquierda. | Avanza cuadro a cuadro para comprobar la bajada y retirada de la mano. Las fotos muestran el efecto justo después de cada contacto. |
| 46,8 y 55 | Lía lleva el pan. Después los dos se miran. | Comprueba la posición de la muñeca, la altura de los ojos y el espacio entre los brazos. |

En esta adaptación, el centro del contador parte del 12 % de la altura y el subtítulo de las [tomas del piloto](../../produccion/motor/4-historias/la-ultima-letra/tomas.js) del 73,7 %. Simula botones y texto del destino encima de una captura. Revisa por separado la primera palabra larga, la última letra y el borde de la gorra.

## Prueba para «Dos copias»

Usa un marco fijo dentro del plano vertical para representar el visor de la cámara escolar. Muestra fuera de ese marco las bases de las dos torres. En la primera palmada, sigue un bloque coral desde la derecha hasta la izquierda. Conserva el color al llegar. Si la cámara sigue a Nico hacia arriba, se pierde la referencia que explica por qué Lía queda fuera de la foto. Deja la cámara quieta hasta que regrese el bloque.

## Antes del video completo

- [ ] En gris se distinguen ambos protagonistas y el objeto que cambia.
- [ ] La mano llega a su destino, la boca queda libre al hablar y ningún accesorio desaparece en el corte.
- [ ] Una reproducción sin sonido permite contar dos golpes y tres de respuesta. Con sonido, los impactos coinciden con el gesto.
- [ ] Guarda una nota con plano, segundo, síntoma, ajuste y resultado. Si dos cambios de pose fallan, vuelve a la última versión útil y prueba el contraplano.
- [ ] Edita los originales de [producción](../../produccion/motor). El adaptador reconstruye la copia en `.local/motor/`. Revisa un fragmento en movimiento con la [prueba de duración](duracion.md).
