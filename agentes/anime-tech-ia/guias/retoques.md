# Ajustes de aspecto del aula 3D

[Volver a Anime Tech](../README.md) · [Reparto](../produccion/reparto.md) · [Motor de retoques](../reals/retoques.py) · [Flujo de correcciones](../../../guias/correcciones.md)

Al responder a la tarjeta privada de **¿Dónde quedó mi dibujo? V2**, indicá qué personaje, qué parte y en qué momento. Podés usar frases como «Entre 00:14 y 00:17, poné el pelo de Nia de color rosa y los auriculares verdes», «En el plano de 00:44, cambiá la ropa de Luz a violeta» o «En el cuadro de 00:21, devolvé el pelo original a Mei». La indicación «original» recupera el color inicial de la pieza en ese intervalo y respeta los cambios de las otras piezas.

## Catálogo del aula

| Personaje | Pelo | Color principal del atuendo | Iris | Auriculares |
|---|---|---|---|---|
| Nia | `nia.pelo` | `nia.ropa` | `nia.ojos` | `nia.auriculares` |
| Luz | `luz.pelo` | `luz.ropa` | `luz.ojos` | — |
| Mei | `mei.pelo` | `mei.ropa` | `mei.ojos` | — |
| Sol | `sol.pelo` | `sol.ropa` | `sol.ojos` | — |
| Iris | `iris.pelo` | `iris.ropa` | `iris.ojos` | — |

El catálogo interno usa `original`, `negro`, `blanco`, `gris`, `rojo`, `naranja`, `amarillo`, `verde`, `turquesa`, `azul`, `celeste`, `violeta`, `rosa`, `marron` y `rubio`. En el chat podés escribir los colores normalmente, con sus tildes.

El pelo conserva las sombras y los brillos propios de los mechones. La ropa cambia su color principal, incluido el calzado a juego. Los ribetes y la prenda interior conservan su diseño. Los ojos cambian de color cuando el iris está visible. Una modificación en un plano sin ese personaje no tiene efecto visible. El catálogo 3D se aplica a la V2 de 120 segundos. En la V1 de 44,1 segundos el motor identifica los cortes de la animación por píxeles y deja vacío el catálogo de piezas 3D.

## Prueba local

Desde `agentes/anime-tech-ia/`, ejecutá `python -B -m unittest discover -s tests -p test_retoques.py`. Para comprobar las mallas, usá las [dependencias del aula](aula.md). Las pruebas no generan envíos ni usan credenciales.

La versión V1 tiene 13 planos y la V2 tiene 44. Cada marca indica en milisegundos el comienzo del primer cuadro del plano, redondeado hacia abajo. En un intervalo se incluyen los cuadros cuyo inicio coincida con la primera marca o quede después y antes del final. Una ventana de un milisegundo identifica únicamente el cuadro que contiene ese instante. Cuando coinciden dos cambios de una misma pieza en un cuadro, se aplica el último pedido. Los tiempos restantes mantienen las decisiones previas.

El adaptador entrega una pista de imagen H.264 sin sonido en una carpeta de revisión nueva. Los controles técnicos, el montaje de audio y subtítulos y la comprobación de acuses pertenecen al flujo compartido. Para comparar visualmente los cambios, usá una muestra con un cuadro anterior, uno dentro del cambio y otro posterior.
