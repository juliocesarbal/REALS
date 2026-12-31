# ¿Dónde quedó mi dibujo? · Aula 3D

**V02 · 120 s · 3.600 cuadros a 30 fps.** La cara de Michi sobrevivió al corte de corriente. Sus bigotes desaparecieron. Nia vuelve sobre sus pasos junto a cuatro compañeras hasta encontrar el momento en que el archivo y el dibujo en pantalla dejaron de coincidir.

[Diálogos completos](texto.json) · [Tiempos por palabra](tiempos.json) · [Guía de producción](../../../guias/aula.md) · [Contraste de fuentes](../../../investigacion/ram-v2.md)

## Guion técnico

Cada fila corresponde a una intervención de la locución. Los acentos de sonido siguen la palabra indicada dentro de esa intervención. La [pista de efectos](../../../reals/efectos_aula.py) usa su inicio, salvo el primer maullido, que espera a que Nia termine de decir «¡Michi!».

| N.º | Voz en segundos | Personaje | Acción en pantalla | Referencia de sonido |
|---|---|---|---|---|
| 01 | 0,228–2,498 | Nia | Presentar el misterio del dibujo y al sospechoso, Michi. | El gato responde al oír su nombre. |
| 02 | 2,655–9,543 | Nia | Mostrar el dibujo, la pata y el botón que corta la alimentación. | Contacto en «pata». La máquina se apaga en «apagó» y el ventilador pierde velocidad. |
| 03 | 9,582–14,083 | Nia | Volver al monitor. La cara sigue allí y faltan los bigotes. | Arranque en «prendí» y sorpresa descendente en «bigotes». |
| 04 | 14,217–18,858 | Nia | Presentar al equipo del taller y llevar la cámara al interior de la máquina. | Una corriente de aire cruza el estéreo en «entrar». |
| 05 | 18,936–20,737 | Nia | Pedirle a Mei que abra el archivo. | Clic en «abrí». |
| 06 | 20,861–25,401 | Mei | Reconocer que el dibujo se conserva en el disco aunque se corte la alimentación. | Un pulso localiza el «disco». |
| 07 | 25,525–31,944 | Nia | Seguir los datos que lee el programa para trabajar en RAM. El original permanece en el disco. | Una ráfaga sale en «datos». |
| 08 | 32,055–33,666 | Nia | Preguntar por qué hace falta trasladar la información. | Pausa de efectos para dejar abierta la pregunta. |
| 09 | 33,744–40,085 | Nia | En la biblioteca, vincular el archivo con los estantes y la memoria de trabajo con la mesa. | Cruje una hoja en «estantes». Se apoya el libro en «mesa». |
| 10 | 40,152–42,824 | Nia | Pedirle a Luz dos acercamientos hasta reconocer los píxeles. | Dos movimientos de lente en «lupa» y «más». |
| 11 | 42,949–46,941 | Luz | Pintar un solo cuadrado negro en el dibujo. | Fricción breve en «negro». |
| 12 | 47,065–52,857 | Nia | Dar una dirección al dato que modifica el procesador. Usar un casillero numerado como ejemplo. | Cierre del «casillero». |
| 13 | 52,909–59,119 | Nia | Llegar a esa posición sin recorrer las anteriores. | Un barrido rápido en «directo». |
| 14 | 59,146–66,556 | Nia | Acercar un grupo de datos al procesador para señalar la función de la caché. | Impulsos cortos en «caché». |
| 15 | 66,634–68,748 | Nia | Descubrir que Sol abrió muchas cosas a la vez. | Dejar espacio para la respuesta. |
| 16 | 68,872–75,134 | Sol | Sumar un juego, el editor, la música y una pila de pestañas. | Clics en «juego» y «editor». Ráfaga de teclas en «treinta». |
| 17 | 75,258–81,155 | Nia | Cuando falta espacio, mostrar un bloque poco usado que el sistema puede mover al disco. | Transferencia al decir «mover». |
| 18 | 81,181–87,156 | Nia | Mostrar que recuperar el bloque lleva más tiempo y puede hacer esperar al cambiar de ventana. | Viaje de regreso en «traerlas» y tres pulsos de espera en «pensando». |
| 19 | 87,268–91,540 | Nia | Señalar que ese traslado temporal no guarda el dibujo. Invitar a Iris a demostrarlo. | Se omite la confirmación para distinguir el traslado del guardado. |
| 20 | 91,644–98,454 | Iris | Guardar la cara. Agregar los bigotes y dejar pendientes los cambios. | En «Guardamos» se oye la primera confirmación. En «bigotes» se escuchan dos trazos a ambos lados. |
| 21 | 98,559–104,704 | Nia | Cortar la energía y contrastar los datos perdidos en RAM con la cara conservada en disco. | El sonido del primer corte se repite en «corta». |
| 22 | 104,782–109,087 | Nia | Mostrar que en esta aplicación el autoguardado estaba desactivado. | Un aviso grave marca «autoguardado». |
| 23 | 109,165–115,975 | Nia | Dibujar un bigote, guardar, repetir con el otro, cerrar y reabrir el archivo. Los dos quedan a la vista. | En cada «bigote» se oye el trazo y en cada «guardo», la confirmación. «Cerramos», «abrimos» y «¡Ahí!» completan la prueba. |
| 24 | 116,354–118,950 | Nia | Darle a Michi su propio teclado rosa. | En «teclado» se oye el apoyo y el traqueteo de las teclas. El maullido final responde al inicial. |

## Puntos de control

- La primera interrupción cae a los 8,487 s. Iris guarda la cara a los 91,644 s. El segundo corte interrumpe los cambios a los 100,633 s. Los dos clics de Nia coinciden con «guardo» a los 110,966 s y 112,688 s.
- La dirección permite localizar un dato. El adjetivo «aleatorio» alude a la posibilidad de acceder directamente a distintas posiciones. La analogía del casillero simplifica la traducción de direcciones y las cachés.
- Las treinta pestañas son parte del chiste. La presión sobre la memoria depende de su contenido y del resto de procesos. La paginación ilustrada es una posibilidad del sistema.
- El corte es brusco. En esta historia la aplicación tenía desactivado el autoguardado y no recuperó los trazos. Algunas aplicaciones pueden restaurar cambios. La paginación carece de la función de guardar una versión del documento.
- En el último plano de prueba deben verse los dos bigotes tras reabrir el archivo. Escuchar el montaje en mono y confirmar que los dos clics y la voz se distinguen.

**Control de la pista aislada.** Se escucharon en mono el maullido, los cambios de energía, la lupa, los datos en tránsito, el aviso y el cierre con los dos guardados y el teclado. La [pista de efectos V02](../../../resultados/donde-quedo-mi-dibujo/v02/efectos.wav) tiene un pico de −4,00 dBFS y un nivel medio de −36,44 dBFS RMS. El prefijo SHA-256 es `1078dbc0f34e`. Las [siete pruebas](../../../tests/test_efectos_aula.py) pasaron y se cotejaron las muestras con una segunda síntesis en memoria.
