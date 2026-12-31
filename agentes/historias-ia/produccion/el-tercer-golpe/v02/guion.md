# El tercer golpe · V2

**Nico necesita un punto y acaba de repetir el golpe que nunca funciona.** La pregunta abre la revancha y lleva al público tres meses atrás. En la semifinal, Darío ya sabía leer el hombro de Nico. La entrenadora Vera descubre cómo transformar ese aviso en una trampa.

[Locución](texto.json) · [Tiempos de voz](tiempos.json) · [Marcas de animación](../../../reals/boxeo_v2/marcas.py) · [Flujo de deportes](../../../guias/deportes.md)

## Guion de 120 segundos

La primera columna marca el inicio de la frase. La última identifica los instantes que comparten imagen y sonido. Los tiempos están en segundos y los dos minutos equivalen a 3.600 cuadros.

| Inicio | Voz | Puesta en escena | Marcas |
|---:|---|---|---|
| 0,230 | Faltan diez segundos. Nico necesita un punto. Y acaba de hacer algo que desespera a su entrenadora. | Abrir a diez segundos del final. Reservar el desenlace y mantener la tribuna en primer plano sonoro. | — |
| 7,350 | Tira la misma izquierda que Darío le bloqueó toda la noche. | Aislar el contacto de la izquierda roja contra los guantes azules. | `avance` 8,233 |
| 11,110 | ¿Por qué repetir un golpe que nunca entra? | Sostener la pregunta sin anticipar la derecha. | — |
| 13,910 | Tres meses antes, en la semifinal del torneo de invierno, estos dos ya se habían cruzado. | Retroceder a la semifinal de invierno. Separar ambos combates con un cambio de ambiente. | `semi` 13,910 |
| 19,670 | Nico era el de rojo. Darío, el de azul. Y si mirás el guante, te vas a perder lo que pasó. | Fijar las esquinas y los colores de Nico y Darío. | — |
| 26,390 | Cada vez que Nico quería pegar, levantaba un poquito el hombro izquierdo. | Acercarse al hombro que delata la intención de Nico. | `pista` 29,733 |
| 30,950 | Darío veía ese movimiento, cerraba la guardia y respondía por el medio. | Mostrar la secuencia completa de bloqueo y respuesta. El sonido del primer choque es corto y la contra tiene más cuerpo. | `choque1` 33,233 · `respuesta1` 33,900 |
| 35,670 | Tres veces. A la cuarta, la campana salvó a Nico de otro golpe. | Repetir la combinación hasta tres veces. Cortar con la primera campana. | `choque2` 34,667 · `respuesta2` 35,633 · `choque3` 36,400 · `respuesta3` 37,367 · `campana1` 37,833 |
| 40,518 | Perdió la pelea. Y volvió al gimnasio convencido de que necesitaba ser más rápido. | Bajar las manos y dejar atrás el ruido de la grada. | `derrota` 40,518 |
| 45,910 | Al otro día, antes de que saliera el sol, ya estaba dándole a la bolsa. | Pasar al gimnasio. La bolsa oscila y la cadena repica después de cada impacto. | `gym` 45,910 · `saco1` 46,433 · `saco2` 47,967 · `saco3` 49,500 |
| 50,270 | Vera lo dejó terminar. Después se puso las manoplas y le pidió que tirara una izquierda. | Presentar a Vera con las manoplas. Cambiar al punto de vista del entrenamiento. | `vera` 50,270 |
| 55,830 | La atrapó. Le pidió otra. También la atrapó. | Dos intentos, dos chasquidos breves de cuero. | `manopla1` 56,000 · `manopla2` 58,467 |
| 59,390 | Entonces Vera hizo algo rarísimo. Le dijo que amagase el golpe y frenara el puño. | Alternar la explicación de Vera y la reacción de Nico. | — |
| 65,270 | Nico apenas movió el hombro. La manopla de Vera ya estaba arriba. | Mostrar la manopla de Vera arriba y el puño de Nico atrás. Apenas se oye el movimiento de la ropa. | `amague` 66,667 |
| 69,790 | Por primera vez, los dos se rieron. Ahí estaba la respuesta. | Acercar a ambos para que se vea la sonrisa compartida. | — |
| 74,150 | Durante semanas, Nico practicó dos movimientos que arrancaban igual. Uno terminaba en la manopla. El otro, en el aire. | Contrastar los dos finales del mismo gesto. El primer golpe suena en la manopla y el segundo se detiene. | `practica` 79,500 · `aire` 81,333 |
| 82,137 | Volvamos a la revancha. Último asalto de la final de primavera. | Recuperar las gradas y el color de la final de primavera. | `revancha` 82,137 |
| 85,910 | Primera izquierda. Darío se cubre la cara. | Primer contacto contra la guardia alta. | `jab1` 86,233 |
| 88,710 | Segunda izquierda. Otra vez, los dos guantes arriba. | Segundo contacto. Mantener legible la posición de las dos manos azules. | `jab2` 89,100 |
| 92,310 | Fijate ahora en el espacio que se abre debajo del codo. | Señalar el hueco bajo el codo. | — |
| 95,670 | Tercera vez. El hombro de Nico sube. El guante rojo se queda quieto. | Acercarse al hombro y luego al puño rojo quieto. Retirar el murmullo y dejar un roce. | `finta` 97,667 |
| 100,510 | Darío se tapa la cara igual. Y por debajo de la guardia entra la derecha al cuerpo. | Mostrar la reacción anticipada de Darío y seguir la derecha de Nico hasta el cuerpo. | `guardia` 100,867 · `cuerpo` 104,133 |
| 105,270 | Campana. Veintinueve a veintiocho para Nico. | Segunda campana. La tarjeta de la ficción marca 29–28. | `campana` 105,267 |
| 108,470 | Cuando Vera subió al ring, levantó la manopla. Nico le chocó el hombro. | Vera levanta la manopla. Un toque suave del hombro devuelve el gesto del gimnasio. | `saludo` 111,800 |
| 113,003 | El golpe que cambió la pelea fue el único que Darío vio venir y nunca llegó. | Repetir el amague en el cierre. El último movimiento vuelve a quedarse sin impacto. | `repeticion` 116,233 |

## Control del desenlace

Al reproducir sin audio, el espectador debe distinguir la izquierda que sí sale de la finta. Al escuchar sin mirar, tienen que reconocerse el gimnasio, el regreso al ring y la diferencia entre el toque de despedida y el golpe al cuerpo. Esta versión desarrolla la historia del [piloto](../guion.md) y conserva su archivo original.
