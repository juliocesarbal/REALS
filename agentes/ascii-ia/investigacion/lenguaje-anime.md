# El tren de la lluvia · Puesta en escena para una apertura en ASCII

[ASCII IA](../README.md) · [Referencias de caracteres](README.md) · [Muestra de animación tipográfica](comparables.md)

**Propuesta de dirección.** Dos jóvenes adultos corren para subir a un tren elevado. Un pez luminoso aparece en el reflejo de un charco y después se lo ve nadar entre los edificios. Cuando la ciudad amanece, el espectador reconoce desde la ventanilla la misma curva de luz que abrió la historia. El pez permite conectar miradas, planos de la ciudad y cambios de color sin tener que explicar el mundo con palabras.

## Qué se estudió

El 31 de diciembre de 2026 revisé las miniaturas de navegación de cuatro aperturas de 90 segundos. En *Noragami* contrasté dos ediciones por temporada, con créditos y sin ellos. Las muestras públicas cubren las secuencias a intervalos aproximados de un segundo. Permiten comparar el orden de los encuadres, las zonas ocupadas por texto y los cambios de color. Un gesto breve o un corte entre dos muestras puede pasar inadvertido. Los tiempos siguientes son orientativos.

No descargué videos ni música. Tampoco escuché las canciones ni medí el tempo. Aquí «ritmo» describe cuánto tiempo persiste una composición y dónde cambia la actividad visible. La sincronía de *El tren de la lluvia* se decide con su propia pista. Las referencias se usan para estudiar decisiones de dirección. Sus imágenes, canciones, personajes y diseños de título quedan fuera de la producción.

### Créditos y versiones de Noragami

Las fichas de BONES para [*Noragami* (2014)](https://www.bones.co.jp/work/noragami/) y [*Noragami Aragoto* (2015)](https://www.bones.co.jp/work/aragoto/) acreditan a Adachitoka como autoría original, a Kōtarō Tamura en dirección, a Toshihiro Kawamoto en diseño de personajes, a Kazuo Nagai en dirección artística, a Kumiko Sakamoto en montaje y a Taku Iwasaki en música de la serie. La [filmografía de Tamura en 演出@wiki](https://w.atwiki.jp/enshutsu/pages/416.html), fuente secundaria, le atribuye también el guion gráfico y la dirección de ambas aperturas. El [especial oficial del décimo aniversario](https://noragami-anime.net/10th_anniv/) identifica los temas y enlaza las ediciones limpias.

| Temporada | Tema de apertura y artista | Vistas previas contrastadas |
|---|---|---|
| 1 | *Goya wa Machiawase*, de Hello Sleepwalkers | [avex pictures, sin créditos](https://www.youtube.com/watch?v=36rkVIr_hsA) · [Crunchyroll, con créditos](https://www.youtube.com/watch?v=gWCnKoEgfP0) |
| 2 | *Kyōran Hey Kids!!*, de THE ORAL CIGARETTES | [avex pictures, sin créditos](https://www.youtube.com/watch?v=WTZRgj6Afes) · [Crunchyroll, con créditos](https://www.youtube.com/watch?v=3oFTHxkOzjE) |

### Cómo se organiza cada apertura

| Función | Primera temporada | Aragoto |
|---|---|---|
| Entrada y título | 0–10 s. Detalles urbanos, cables y objetos vistos desde abajo. Azul y blanco. El título aparece sobre un espacio que progresivamente se vacía. | 0–19 s. Un interior oscuro da paso a una ciudad baja sobre fondo claro. El título ocupa la mayor parte del cielo durante varios segundos. |
| Presentación | 11–39 s. Un plano abierto sitúa a las figuras. Después alternan retratos, fondos grises con acentos de color y grandes edificios. | 20–46 s. Fachadas inclinadas, figuras recortadas contra el cielo y grupos en poses sucesivas. Los fondos pierden detalle cuando importa la relación entre personas. |
| Cambio de intensidad | 40–61 s. Los encuadres pasan de rostros aislados a cuerpos completos y señales urbanas. El entorno vuelve a ocupar gran parte de la imagen. | 47–60 s. El naranja desplaza al azul. Las diagonales del entorno y el cambio de escala entre acción y reacción aceleran la lectura. |
| Contraste y resolución | 62–76 s. Naranja y rojo intensifican la acción. Unos primeros planos y el cambio de expresión interrumpen la sucesión. Desde los 77 s reaparecen espacios claros y motivos urbanos del comienzo. | 61–73 s. Se abre una pausa de tonos pálidos, siluetas y perfiles. Entre 74 y 82 s vuelve el conflicto en rosa intenso. El cierre recupera el azul y concentra la atención en una mirada. |

**Dónde entran los nombres.** En la edición rotulada de la primera temporada, hacia 14–20 s, los bloques de texto cambian de lado según la posición del retrato. En torno a 77–79 s el crédito de dirección cabe en el hueco entre dos figuras. En *Aragoto*, hacia 22–29 s, la ciudad inclinada deja espacio claro junto a los personajes. Durante el tramo de acción de 74–82 s se despeja la imagen. Para el corto propio conviene resolver la posición del título desde el dibujo inicial, dejar libre la carrera y acreditar únicamente contribuciones reales.

### Dos formas distintas de sostener la atención

En [*Jujutsu Kaisen*, segunda temporada, primera apertura](https://www.youtube.com/watch?v=gcgKUcJKxIs), de TOHO animation, las muestras de 10–19 s pasan de un título sobre azul a exteriores luminosos y escaleras. Alrededor de 50–60 s predominan encuadres inclinados y cambios de escala. En [la segunda apertura](https://www.youtube.com/watch?v=5yb2N3pnztU) domina el rojo oscuro durante casi toda la secuencia. Entre 30 y 44 s, la escala de las siluetas y la intensidad de la luz cambian dentro de esa misma gama. La primera separa tramos por color y la segunda logra contraste dentro de una paleta estrecha.

El director Yūki Kamiya explica en [su entrevista con Audio-Technica](https://www.audio-technica.co.jp/always-listening/articles/kamiya-yuki-interview/) que buscó ambientes distintos para los dos arcos y trabajó a partir de lo que sugería cada canción. Para la ciudad lluviosa propongo mantener una gama nocturna durante el recorrido y reservar el cambio cálido para cuando los viajeros ya estén adentro. Durante la carrera, la velocidad se puede mostrar con tamaño, dirección y profundidad.

## Propuesta para el montaje original

El [motor de la apertura](../reals/apertura/motor.py) reserva 120 segundos, equivalentes a 3.600 cuadros a 30 fps. Frente a los 90 segundos de las referencias, el tiempo adicional permite mostrar por separado el descubrimiento del pez, la reacción de cada viajero y el gesto que confirma que lograron subir juntos. Los porcentajes orientan el guion gráfico y se ajustan según la pista propia. Los planos definitivos se documentan en producción.

| Tramo | Encuadre y acción | Decisión para caracteres y sonido |
|---|---|---|
| 0–12 % | Detalle de un charco. Una figura de luz cruza el agua. Una pisada fragmenta el reflejo. | Dibujar el arco luminoso desde el primer cuadro. Hacer coincidir el contacto de la suela con un ataque de la pista propia. |
| 12–28 % | Dos retratos breves. Una persona sigue el rastro con la mirada y la otra se vuelve hacia el viaducto. | Recortar una zona tranquila alrededor de cada ojo. Distinguir ambas siluetas por cabello y abrigo. Mantener la lluvia detrás del rostro. |
| 28–44 % | Contrapicado del viaducto. La forma que vimos en el charco se revela como un pez entre edificios. | Dejar una franja de cielo para el título. El pez cruza primero y el texto aparece cuando queda espacio libre. |
| 44–72 % | Carrera lateral hacia la derecha. El pez guía desde arriba. Un pilar cercano cruza el cuadro y da paso al andén. | Separar el desplazamiento de columnas, personajes y ciudad. Alternar plano entero con detalle de apoyo y despegue. Reservar los acentos breves para salpicaduras o reflejos. |
| 72–86 % | La puerta abierta encuadra a los dos adultos. Un gesto de la mano confirma que alcanzaron el mismo vagón. | Bajar el detalle del fondo y sostener el gesto para que se lea sin sonido. Usar el cierre de las puertas para pasar al interior. |
| 86–100 % | Desde la ventanilla aparece la luz del amanecer. Su forma recupera el óvalo del charco. | Mantener este plano más tiempo que los cortes de carrera. Hacer que la estela del pez se apague antes que la última luz. Si se repite, verificar la alineación de ambos óvalos. |

### Criterios para la animación

- **Profundidad.** Al seguir a los corredores, los pilares cercanos recorren más pantalla que los edificios lejanos. El pez pasa detrás de una torre y delante de otra. Esa interrupción breve permite estimar su distancia. El [análisis de la composición por capas en Animétudes](https://animetudes.com/2020/04/08/on-animetism-or-the-importance-of-sakuga-to-theory/) desarrolla esta relación entre movimiento y profundidad a partir de Thomas Lamarre.
- **Actuación y continuidad.** Mantener la pose del torso mientras cambian los ojos, la respiración y el cabello. Durante la carrera, diferenciar contacto, compresión, impulso y suspensión. La zancada tiene que mover la pelvis y el brazo opuesto. En [*Defining anime*, parte 3](https://animetudes.com/2020/03/13/defining-anime-part-3/), Animétudes aborda la animación parcial y la consistencia de los dibujos entre planos.
- **Legibilidad.** Comprobar los rostros, la cola del pez y las piernas primero como siluetas a 360 × 640. Después, ampliar para distinguir los glifos. Usar signos poco densos en la lluvia y reservar los trazos gruesos para bordes iluminados. El panel del editor, si se usa, necesita una zona propia.
- **Prueba de relato.** Con el sonido silenciado, observar si la mirada lleva al pez, si los corredores tienen un destino visible y si se reconoce que ambos subieron. Con la música propia, comprobar el contacto de la pisada, la aparición del pez y la llegada del amanecer. Si esos hitos se leen, los planos intermedios pueden respirar sin marcar cada pulso.
