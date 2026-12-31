# ¿Dónde quedó mi dibujo? · Comprobación técnica de la V2

[Locución de las 24 intervenciones](../produccion/donde-quedo-mi-dibujo/v02/texto.json) · [Muestra visual y fuentes de la V1](comparables.md) · [Flujo del agente](../guias/flujo.md)

**Revisión del 31 de diciembre de 2026.** Nia abre una ilustración guardada en un SSD local. Dibuja dos bigotes en un editor ficticio, con el autoguardado desactivado y sin una copia de recuperación disponible. El botón que pisa Michi provoca una interrupción brusca de energía. La escena supone que la escritura anterior ya terminó. Un apagado normal podría permitir guardar antes de salir.

## Qué cambia en cada paso

| Acción | Dibujo abierto | Archivo de Nia en el SSD | Indicio visual |
|---|---|---|---|
| Abrir | Cara | Cara | Mantener la cara en el SSD mientras aparece la versión de trabajo. |
| Pintar los bigotes | Cara con bigotes | Cara | El lápiz cruza las mejillas solo en el editor. |
| Desplazar datos poco usados | La edición sigue abierta | Cara | Los bloques viajan a un espacio temporal diferente del archivo. |
| Cortar la corriente y volver a abrir | Cara | Cara | Desaparecen los datos volátiles. El archivo sigue disponible. |
| Dibujar un bigote y guardar | Cara con el primer trazo | Cara con el primer trazo | Aparece la confirmación de guardado al terminar el trazo. |
| Repetir, cerrar y abrir | Cara con ambos trazos | Cara con ambos trazos | Mostrar el resultado al reabrir, ya sin el cursor ni el cartel. |

Esta tabla sigue el **estado del documento**. Un procesador puede trabajar con partes del dibujo en caché, un editor puede usar memoria gráfica y el sistema puede tener datos temporales en el disco. Dibujar una sola copia de trabajo simplifica el recorrido.

## Qué respalda cada explicación

### Frases 5 a 9 · Estante, mesa y memoria

La memoria principal de una computadora típica usa DRAM. Las celdas necesitan refresco periódico y pierden lo almacenado al quedarse sin alimentación. Un SSD conserva los archivos en memoria flash no volátil. La diferencia sirve para explicar el corte de luz. La rapidez de la RAM facilita trabajar con datos activos, mientras que la capacidad permite mantener más datos disponibles a la vez. [Kingston explica el refresco de DRAM y el acceso a datos](https://www.kingston.com/es/blog/pc-performance/what-is-computer-memory). [IBM describe la memoria flash en SSD](https://www.ibm.com/mx-es/think/topics/virtual-memory).

Abrir el archivo implica leer sus datos y preparar una representación que el editor pueda modificar. El estante conserva el original. Para una segunda apertura, el sistema puede tener ya los datos en memoria y ahorrarse otra lectura física. La biblioteca representa el uso de los datos, sin pretender que cada apertura obligue a mover el archivo completo. [Documentación del núcleo de Linux sobre caché de archivos](https://docs.kernel.org/admin-guide/mm/concepts.html#page-cache).

### Frases 10 a 14 · Píxel, dirección y caché

1. **Píxel.** El cuadrado que señala Luz representa una posición de la imagen. Su color puede requerir varios bytes. Por ejemplo, en una imagen RGBA sin comprimir con ocho bits por canal, cada píxel ocupa cuatro bytes. En una fila continua, el segundo píxel empieza cuatro bytes después del primero. [MDN explica la disposición de los canales en ImageData](https://developer.mozilla.org/en-US/docs/Web/API/ImageData/data).
2. **Dirección.** El casillero tiene un número. La CPU puede pedir datos por dirección sin recorrer todos los números anteriores. El adjetivo «aleatorio» habla de la libertad para elegir el orden. El sistema traduce direcciones virtuales y el hardware puede traer bloques vecinos. Un píxel del dibujo y una celda física de memoria representan unidades distintas. [Open University presenta la memoria principal](https://www.open.edu/openlearn/mod/oucontent/view.php?id=112559&section=_unit3.4) y [TechTarget explica el acceso directo por dirección](https://www.techtarget.com/news/RAM-random-access-memory/859240/).
3. **Caché de la CPU.** Si vuelve a pedirse un dato disponible en una caché rápida del procesador, puede atenderse allí. Para ilustrarlo, resaltar el primer acceso y acortar el recorrido al repetirlo. Elegir la misma zona del dibujo permite ver la ventaja sin prometer que toda consulta repetida será un acierto. Esta caché difiere de la caché de archivos que administra el sistema operativo. [IBM describe la caché integrada en la CPU](https://www.ibm.com/es-es/think/topics/cpu-use-cases).

### Frases 15 a 19 · Qué pasa al abrir muchas cosas

Treinta pestañas forman parte del chiste de Sol. El uso real depende del contenido y de cada aplicación. En Windows, el administrador de memoria puede trasladar páginas modificadas y poco usadas al archivo de paginación. Si el programa vuelve a necesitarlas, leerlas desde almacenamiento puede introducir una demora. Una página que ya tiene una copia en un archivo puede descartarse de RAM y volver a leerse desde ese archivo. Por eso interesa que el guion diga «puede» y «a veces». [Microsoft Learn describe la paginación](https://learn.microsoft.com/es-es/windows/client-management/introduction-page-file) y [el mapa entre direcciones virtuales y memoria física](https://learn.microsoft.com/es-es/windows/win32/memory/virtual-address-space-and-physical-storage).

La animación debe mantener separados el bloque temporal desplazado y el documento de Michi. La paginación permite al sistema administrar la sesión abierta. Guardar requiere que la aplicación escriba una versión que pueda volver a leer como documento. Que algunos bytes lleguen al SSD por paginación no actualiza el dibujo guardado.

### Frases 20 a 24 · Qué se puede recuperar

Cuando Iris guarda la cara, el editor escribe el documento. Los dos cambios siguientes quedan pendientes. En un sistema real puede haber un intervalo entre solicitar la escritura y que los datos lleguen al medio físico. La alerta de guardado de este ejemplo representa una operación ya completada. [El núcleo de Linux documenta la escritura diferida](https://docs.kernel.org/admin-guide/mm/concepts.html#page-cache).

La recuperación depende del editor y del momento del fallo. Por ejemplo, Krita puede crear archivos de autoguardado y ofrecer restaurarlos al volver a abrir la aplicación después de una interrupción. Un archivo de recuperación puede estar desactualizado. La escena explica lo que le pasó a Nia bajo las condiciones indicadas al principio. [Manual de Krita sobre guardado, autoguardado y copias](https://docs.krita.org/en/user_manual/autosave.html).

**Control en silencio.** Antes del corte, debe verse la misma cara en ambos lugares y los bigotes únicamente en la versión de trabajo. Durante el paso temporal al disco no debe aparecer la confirmación de guardado. Al final, la primera confirmación muestra un lado dibujado y la segunda muestra los dos. El último plano de la ilustración permite comprobar que se conservaron al reabrirla.
