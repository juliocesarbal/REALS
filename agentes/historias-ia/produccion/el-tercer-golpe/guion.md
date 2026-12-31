# El tercer golpe

**Ficción deportiva · V1 · 41,6 s · 1.248 cuadros a 30 fps**

Nico, guantes rojos, necesita un punto. Darío, guantes azules, reconoce cada ataque. La narración estira los diez segundos finales del combate para mostrar el momento en que esa ventaja se vuelve en contra de Darío.

[Texto de locución](texto.json) · [Tiempos por palabra](tiempos.json) · [Cortes de voz](cortes.json) · [Marcas de animación y efectos](../../reals/marcas.py)

## Escaleta y locución

Los tiempos señalan el comienzo de cada frase. La primera imagen abre con un adelanto del bloqueo. Ese adelanto y la repetición del final pertenecen al mismo intercambio.

| Segundo | Voz del narrador | Imagen y sonido |
|---:|---|---|
| 0,080 | ¿Cómo se gana una pelea con un golpe que nunca tiraste? | Abrir con guantes en contacto y un destello. Retroceder la cámara sobre el primer bloqueo. |
| 3,840 | A Nico le quedaban diez segundos. Y Darío ya le había bloqueado todo. | Reloj detenido en 00:10. Alternar primeros planos y presentar los nombres con el color de su esquina. |
| 8,907 | Pero mirá el hombro de Nico. | Acercarse al hombro delantero y destacarlo. |
| 10,560 | Lo adelanta, tira la izquierda, y Darío se tapa la cara. | Primer intento. La izquierda encuentra la guardia a los 11,933 s. Golpe breve de cuero. |
| 14,560 | Otra vez. Mismo hombro, mismo golpe. Mismo bloqueo. | Segundo intento. Repetir el comienzo del gesto. Mostrar ambos boxeadores y el bloqueo a los 16,867 s. |
| 18,960 | Desde la tribuna le gritaban que cambiara de mano. | Abrir a las gradas. Suben las palmas y el murmullo. |
| 21,840 | Y ahí llegó la trampa. | Recortar la mirada de Nico en una viñeta. |
| 23,600 | Nico movió el hombro por tercera vez. Pero el guante se quedó quieto. | Tercer intento. A los 24,367 s se oye un roce de ropa. Destacar el hombro y después la mano quieta. |
| 28,400 | Darío ya había levantado los dos brazos. | Cortar a la guardia alta de Darío y señalar el hueco que dejó debajo. |
| 31,027 | Y por ese hueco entró la derecha al cuerpo. | Bajar la postura de Nico y seguir la derecha. Impacto grave a los 32,467 s. |
| 33,760 | Sonó la campana. Nico ganó por un punto. | Campana a los 34,233 s. Mostrar la tarjeta ficticia 29–28 y volver a Nico. |
| 37,200 | Eso es una finta. Darío bloqueó el golpe que se imaginó. | Repetir el amague a los 39,000 s. Pasar la señal del hombro de Nico a la guardia de Darío. Dejar respirar la imagen hasta 41,600 s. |

## Control de sonido

La pista independiente de efectos de la V1 tiene 1.996.800 muestras por canal a 48 kHz, pico de −4,00 dBFS y ambiente de −41,79 dBFS RMS. Los dos bloqueos, la derecha y la campana alcanzan su pico en los primeros 7 ms de su cuadro. En el amague y su repetición se oye el roce sin choque de guantes. La huella SHA-256 de `efectos.wav` comienza con `acdbd5e37cb8`.

En el montaje completo, revisá que la música deje oír la voz y la diferencia entre amague y contacto. El momento decisivo se tiene que entender también con el sonido apagado.

[Cómo reproducir](../../guias/flujo.md) · [Resultados locales](../../resultados/README.md) · [Estado de revisión](../../PENDIENTES.md)
