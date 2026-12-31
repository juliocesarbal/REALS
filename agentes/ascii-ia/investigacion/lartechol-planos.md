# @lartechol · Cómo contar una historia sobre un tocadiscos

[Perfil de Ercan Keskin](https://www.instagram.com/lartechol/) · [Muestra pública del perfil](https://www.instagram.com/lartechol/embed/) · [Créditos musicales](lartechol-musica.md) · [Referencias de Julio](README.md) · [Aperturas de anime](lenguaje-anime.md)

**El disco se convierte en un escenario en miniatura.** En las siete portadas reaparece el mismo encuadre oblicuo desde arriba. En la pieza del puerto, la orilla gira mientras la habitación conserva su posición. Eso permite ver al viajero de frente y de espaldas sin cambiar de cámara. Incluso con el sonido apagado, se entiende el paso de un objeto cotidiano a un mundo de fantasía.

## Muestra y límites

Consulta del 31 de diciembre de 2026. El perfil público indicaba 107 publicaciones. Su versión incrustada ofrecía seis piezas recientes de 720 × 1280. Sumé el reel que pasó Julio, de otra fecha. Los siete identificadores son distintos. Las duraciones proceden de las fichas públicas de Instagram y las fechas están expresadas en UTC.

Inspeccioné las siete portadas. En seis casos Instagram restringía la reproducción incrustada. En el caso del puerto, que sí la permitía, leí los índices del contenedor y los rangos de imagen de trece cuadros clave a intervalos de 5 segundos. Se procesaron en memoria, sin solicitar las muestras de audio. No se conservaron imágenes, enlaces temporales ni código de terceros. En las demás piezas se describen solamente rasgos visibles en sus portadas. La muestra no permite generalizar la duración de los planos ni la sincronía musical a todo el perfil.

## Siete fichas visuales

| Reel y fecha | Duración | Qué se ve | Editor en la portada |
|---|---:|---|---|
| [Árbol festivo · DhniS43g_PU](https://www.instagram.com/reel/DhniS43g_PU/) · 31 dic. | 36,037 s | Un árbol ocupa el eje del disco. Las guirnaldas describen curvas más anchas hacia la base. La estrella llega cerca del borde superior. La nieve pequeña, la maceta roja y la lámpara azul distinguen tres zonas de color. | `typed_tree.py` · línea 68. Se distinguen cálculos de intensidad y fase. |
| [Puerto · Dhnale5gITu](https://www.instagram.com/reel/Dhnale5gITu/) · 31 dic. | 64,618 s | La costa divide el plato en diagonal. La vela roja y crema sobresale del agua turquesa. Un personaje sentado junto a las rocas establece la escala. El brazo dorado pasa por delante y las sombras del estante caen en diagonal. | `small_harbour.py` · línea 75. El fragmento visible trata el límite entre agua y costa. |
| [Armas y número cuatro · DhlUdiYA9Fr](https://www.instagram.com/reel/DhlUdiYA9Fr/) · 30 dic. | 30,069 s | Dos hojas oscuras de filo claro se elevan sobre una superficie partida en sectores dentados blancos y negros. El número cuatro se recorta en primer término. La aguja turquesa se distingue de la lámpara blanca. | `hollow_four.py` · línea 42. Hay funciones de altura y apertura. |
| [Tormenta · DhjWbpcAio3](https://www.instagram.com/reel/DhjWbpcAio3/) · 30 dic. | 58,862 s | Un rayo baja desde una nube hasta la zona central. Los anillos del agua y el reflejo blanco de la descarga coinciden con la perspectiva de los surcos. La lámpara cálida separa el brazo azul del fondo. | `dont_leave.py` · línea 51. La función siguiente alude a un pulso. |
| [Corazón · DhjAHE3AwsC](https://www.instagram.com/reel/DhjAHE3AwsC/) · 29 dic. | 25,193 s | Un corazón rojo se ramifica en líneas luminosas que ocupan el plato. Los trazos más gruesos conducen hacia el centro. También cambian las flores, la lámpara y el brazo, todos en gamas rojas. | `iron_heart.py` · línea 32. Los nombres de funciones aluden a vida y luz. |
| [Hoguera · DhifDttA8g0](https://www.instagram.com/reel/DhifDttA8g0/) · 29 dic. | 30,836 s | La hoguera central deja ver casi completos los anillos de texto. Las chispas ocupan una pequeña columna vertical. Una calavera sustituye al globo de luz a la derecha y comparte el naranja de las brasas. | `bonfire.py` · línea 60. Hay referencias a una sacudida y su amortiguación. |
| [Cruces luminosas · DhX095MA3f2](https://www.instagram.com/reel/DhX095MA3f2/) · 25 dic. | 40,309 s | Una cruz clara domina el centro, rodeada de otras menores. El reflejo continúa dentro del disco. Las letras se reconocen en los surcos, la pared roja, el brazo y el globo de la derecha. | `red_sea.py` · línea 79. El fragmento cercano se refiere a superficie y relieve. |

Las siete fichas abarcan de 25,193 a 64,618 segundos, con mediana de 36,037 segundos. Cada nombre de archivo y cada número de línea se leyó en pantalla. Ver esos rótulos no permite acreditar qué código produjo las imágenes.

## El puerto, plano a plano dentro del mismo encuadre

En [la vista incrustada del puerto](https://www.instagram.com/reel/Dhnale5gITu/embed/captioned/) la pista visual contiene 1.938 cuadros a 30 fps. Los ángulos de la costa y las posiciones de la aguja se observan respecto de la pantalla. Los índices empiezan en cero.

| Segundo · cuadro | Variación respecto de la habitación | Línea resaltada |
|---|---|---:|
| 0 · 0 | Etiqueta circular roja y crema a la vista. La aguja descansa fuera del disco, a la derecha. La maceta apenas tiene flores. | 4 |
| 5 · 150 | Aguja dentro del plato. Agua delante, costa casi horizontal detrás y una persona sentada. Ya hay flores azules y franjas de luz en el estante. | 16 |
| 10 · 300 | El velero ocupa la izquierda y se ve de costado. La costa desciende hacia la derecha. | 28 |
| 15 · 450 | El casco ofrece un perfil más estrecho. La franja de rocas se vuelve una diagonal pronunciada. | 40 |
| 20 · 600 | El agua queda a la izquierda de una costa casi vertical. La persona se ve de lado, a la derecha. | 52 |
| 25 · 750 | El velero vuelve a ensancharse en la mitad izquierda. La costa va de abajo a la izquierda hacia arriba a la derecha. | 64 |
| 30 · 900 | Vela alta de perfil ancho. Aparecen la espalda de la figura, la roca del asiento y el extremo inferior de su equipaje. | 76 |
| 35 · 1050 | El agua ocupa el fondo. La orilla queda casi horizontal y la persona está delante, de espaldas a cámara. | 88 |
| 40 · 1200 | El casco pasa al lado derecho y la figura queda a la izquierda. El agua se prolonga bajo el brazo del tocadiscos. | 100 |
| 45 · 1350 | La costa vuelve a formar una diagonal descendente. El velero se ve cada vez más de punta. | 112 |
| 50 · 1500 | La orilla casi vertical separa a la figura de la embarcación. El mástil y la vela ocupan una franja muy estrecha. | 124 |
| 55 · 1650 | El casco se abre de nuevo hacia la derecha. La bandera y la aguja comparten esa zona. | 136 |
| 60 · 1800 | Han desaparecido velero, rocas y viajero. Queda una franja curva de agua en el borde inferior derecho. La etiqueta vuelve a estar visible y la aguja sigue sobre el plato. | 148 |

Entre los segundos 5 y 35 la orilla cambia de lado y el viajero pasa del fondo al frente. La maceta, el globo y el borde exterior del aparato se mantienen en su sitio en los trece cuadros. La evidencia es compatible con una maqueta giratoria observada desde un punto estable. Las muestras no descartan cortes breves entre ellas. Los 4,6 segundos posteriores a la última muestra quedan sin comprobar, incluido el posible regreso de la aguja a su soporte.

**La consola también marca el paso del tiempo.** En las trece muestras la línea activa avanza doce renglones cada cinco segundos. Para pasar de la línea 4 a la 148 transcurren 60 s, un promedio de 2,4 renglones por segundo. La banda resaltada permanece cerca de la misma altura y cambia el texto a su alrededor. Hacia los 50 s se vuelven a ver las definiciones del inicio con numeración más alta. En las muestras anteriores, varios argumentos de la escena ya están presentes antes de que aparezcan las funciones asociadas en el editor. No sería riguroso afirmar que cada línea activa ejecuta en directo la transformación visible.

**Pulso indicado en pantalla.** En los cuadros de 0 y 50 s se lee `BEAT = .5` y un comentario que menciona 120. Si el valor se expresa en segundos, equivale a 120 pulsos por minuto. El editor también indica 64 segundos por vuelta. Son referencias del diseño visual. Sin medir el sonido queda abierta la correspondencia entre esas cifras y la pista publicada.

## Qué hace reconocible el formato

1. **Composición estable.** En las siete portadas de 640 × 1136 la consola comienza aproximadamente en la fila 852. El cuarto inferior contiene tres indicadores de color, un nombre de archivo, un estado de reproducción, un valor de 29,9 o 30,0 fps y unas diez líneas. El resto queda disponible para un volumen vertical sobre el disco. El valor del rótulo es un dato gráfico. Solo se midió la frecuencia de la pista del puerto.
2. **Texto orientado según la superficie.** Los signos del surco rodean la etiqueta en elipses. En la estantería forman hileras verticales y en la mesa se extienden horizontalmente. La orientación hace visible la diferencia entre fondo, suelo y disco incluso cuando los tres son oscuros. En varias escenas hay objetos con superficies más continuas que las letras del entorno.
3. **Una silueta con dos escalas.** Desde lejos se reconoce el árbol, la vela o el rayo. Al acercarse se ven palabras cortas relacionadas con el motivo y cambios de densidad. En la tormenta, los pequeños anillos rodean el reflejo más brillante. En la hoguera, las chispas repiten en pequeño la dirección del fuego.
4. **Luz que une la habitación y la escena.** En el puerto, el paso de un disco oscuro a las franjas doradas de la estantería coincide con la aparición de la costa entre las dos primeras muestras. En el resto de portadas la relación verificable es cromática. El brazo y la lámpara retoman o contrastan el color dominante.

## Cómo aplicar lo observado a una pieza propia

Para estudiar el mismo recurso con un motivo original, se puede convertir el plato en el trazado de un tren elevado. Una vía elíptica arrancaría en un surco. Al crecer los edificios, el tren pasaría detrás de una torre y reaparecería delante de la aguja. La luz de las ventanillas alcanzaría la pared. Un pez luminoso nadaría entre edificios. En la retirada de la ciudad, el reflejo de su cola dibujaría de nuevo el surco.

La prueba decisiva sería seguir el tren con el teléfono en silencio. Si se pierde su rumbo, conviene separar el brillo del tren del de los edificios y aclarar las oclusiones. En una segunda revisión, comprobar que el contorno del pez se lee a 360 × 640, que las letras siguen la perspectiva de la vía y que la consola usa fragmentos propios. Las muestras permiten estudiar un escenario estable y una rotación. Los cortes de una [apertura narrativa](lenguaje-anime.md) son otra decisión de dirección que debe evaluarse por separado.
