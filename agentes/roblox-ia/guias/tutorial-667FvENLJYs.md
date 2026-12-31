# El tutorial aplicado a REALS

> La [ficha del piloto terminado](../produccion/la-ultima-letra/README.md) resume cómo se aplicó el tutorial. Las diferencias del flujo de REALS se recogen en la [guía de la serie](guia-serie.md).

[Ver el video completo en YouTube](https://www.youtube.com/watch?v=667FvENLJYs) · [Repositorio señalado en la descripción](https://github.com/cimientosiaoficial/mi-canal) · [Entrega 1.1](https://github.com/cimientosiaoficial/mi-canal/releases/tag/v1.1) · [Guion del piloto](../produccion/la-ultima-letra/guion.md)

**La decisión que organiza todo el proceso es grabar la voz antes de animar.** Si una pausa se acorta después del montaje, dejan de coincidir el gesto, lo que se lee y lo que se oye. En el piloto usamos el instante de cada palabra para determinar cuándo cambia el nombre, cuándo responde el protagonista y cuándo aparece su hermana.

El video se titula *Cómo hacer videos de Roblox virales con Claude desde cero (skill gratis)*. En la consulta del 31 de diciembre de 2026 UTC, YouTube lo atribuía a El Pueblo de Tilo y Tito Roblox y mostraba una publicación del 28 de diciembre. Dura 14 minutos. El repositorio se presenta como un trabajo de Cimientos IA. Los nombres en los subtítulos automáticos tienen errores, por eso conviene guiarse por los enlaces y las pantallas originales.

Leímos los subtítulos automáticos completos, revisamos imágenes del reproductor en los pasajes clave y contrastamos las indicaciones con el ZIP y con renders locales. Las tres lecturas complementarias son [guion](revision-tutorial/editorial.md), [dirección de arte](revision-tutorial/arte.md) y [método de investigación](revision-tutorial/investigacion.md). Abajo se distingue lo que muestra el autor de las decisiones de este proyecto. Los enlaces llevan al minuto correspondiente. Los tiempos pueden variar unos segundos.

## Recorrido y decisiones

### [00:00–01:29 · Por qué seguir mirando](https://www.youtube.com/watch?v=667FvENLJYs&t=0s)

El comienzo reúne tres pantallas verticales con cifras millonarias de SoyGelo y Custerk Blox. El autor suma seis ejemplos y habla de unos 270 millones de vistas. La presentación no incluye los seis identificadores ni una fecha de corte común. Esas cifras quedan fuera de la clasificación de REALS.

La demostración usa una regla física absurda y después una necesidad que vuelve prácticamente imposible obedecerla. La pregunta que mantiene abierta la historia es cómo va a salir de esa situación una persona concreta. El marco de trabajo separa el escenario, la figura que se reconoce de inmediato, el cambio que le ocurre y la voz que lo cuenta. La pantalla del teléfono se va completando a medida que se resuelve cada parte.

**Aplicación.** En los primeros tres segundos de *La última letra* el espectador oye la regla y ve un nombre que pierde una letra. Antes del segundo siete ya sabe que una frase sobre la familia podría costarle al narrador su identidad. Aún desconoce por qué sería mentira.

### [01:29–03:22 · Qué se instala y qué comprueba la primera prueba](https://www.youtube.com/watch?v=667FvENLJYs&t=89s)

El autor usa la función Code de Claude, un espacio de trabajo vacío, el paquete de instrucciones, Node, Python y Chrome. Distingue el precio del asistente del costo del paquete. El monto de su ejemplo corresponde a su entorno y a la fecha de la grabación. La señal de que el entorno arranca es poder ver un ascensor completo con personajes y voz. Conviene comprobar también el codificador de video.

**Aplicación.** Se extrajo el ZIP adjunto en `recursos/privados/mi-canal/` y se verificaron sus 228 archivos. [El manifiesto](../investigacion/base-original.json) permite repetir esa comprobación. El adaptador [reals/motor.py](../reals/motor.py) copia al espacio de trabajo solo la parte de representación, conserva las dependencias fijadas y puede usar FFmpeg instalado o el binario de imageio-ffmpeg. Se probó la historia del ascensor como calibración antes de producir la propia. El motor programado se puede usar desde la terminal sin abrir un chat de Claude. La autorización de una cuenta para voz sigue siendo independiente.

### [03:22–05:03 · Comparar los éxitos con los demás](https://www.youtube.com/watch?v=667FvENLJYs&t=202s)

El autor empieza con dos o tres canales que ya tengan catálogo. Plantea ordenar cada canal, revisar el extremo alto y el bajo y buscar diferencias observables. En pantalla se sopesan explicaciones rivales para un éxito. Sugiere examinar números que cambian, una primera imagen que haga concreta la primera frase y una dificultad que aumente. Estima de una a tres horas de investigación en su entorno y recomienda separar las conversaciones de cada etapa, conservando los archivos.

Los cinco resultados que propone están adaptados en [ideas](base/ideas.md), [guion](base/guion.md), [imagen](base/imagen.md), [voz](base/voz.md) y [duración](base/duracion.md). La carpeta `1-investigacion/base/` del ZIP incluye una guía, sin un corpus completo que permita repetir sus conclusiones.

**Aplicación.** Ver [selección de 15 grupos](../fichas/README.md) y [contraste de los tres perfiles](../investigacion/cuentas/README.md). Si una continuación obtiene menos visitas que la parte inicial, hay que anotar cuánto tiempo estuvo disponible cada una, la audiencia de la cuenta y si la segunda se entiende sola. Con estos datos públicos la relación con la retención es una hipótesis.

### [05:03–06:21 · Probar el mundo con imágenes fijas](https://www.youtube.com/watch?v=667FvENLJYs&t=303s)

El estilo de bloques se consigue programando geometría, materiales, luces y cámara. Se puede trabajar en un solo lugar. El tutorial enseña cómo una primera prueba muy iluminada hace desaparecer el indicador de piso. Propone comparar con referencias, elegir las tres diferencias que se ven de inmediato y comprobarlas otra vez en imágenes fijas. Sus ejemplos son exposición, proporción de cabeza respecto del cuadro y distancia de cámara.

**Aplicación.** El escenario es el salón del paquete. [Añadimos un pupitre con tapa, un dibujo, una silla y dos meriendas](../produccion/arte-utileria.md). Una vista lateral elevada deja ver el interior. En la vista frontal la tapa lo ocultaba. Las fichas del nombre viven en una capa de pantalla y conservan el contraste cuando el salón cambia de luz. El dibujo del cuaderno, con las mismas pecas y accesorios de los hermanos, contiene la primera prueba material de la mentira.

### [06:21–07:48 · Construir una identidad que aguante varios capítulos](https://www.youtube.com/watch?v=667FvENLJYs&t=381s)

El autor compara ocho muestras, propone quitarles el color para comprobar si su silueta basta y luego personalizar ropa, proporciones y accesorios. Aconseja nombres breves y documentar el diseño para evitar variaciones entre episodios. En torno a [07:30](https://www.youtube.com/watch?v=667FvENLJYs&t=450s) el primer plano de la cara ilustra cómo se intercambian las expresiones. Recomienda revisar juntas todas las caras necesarias.

**Aplicación.** [Nico](../produccion/motor/3-personaje/nico.json) lleva doble visera turquesa y una N. [Lía](../produccion/motor/3-personaje/lia.json) lleva una chaqueta coral y un brote de dos hojas. Los rizos y el brote sobresalen donde la gorra del hermano queda plana. Ambas fichas fijan proporciones, ropa, tonos e iris. Los nombres y la marca son provisionales. No se ha comprobado su disponibilidad comercial.

### [07:48–09:41 · Extraer la decisión y escribir antes los cambios](https://www.youtube.com/watch?v=667FvENLJYs&t=468s)

El tutorial abstrae un ejemplo sobre un ascenso pagado. Al quitar lugar, objetos y cantidades, queda una persona que debe sacrificar algo para avanzar. Lo reinventa como un ascensor cuyo movimiento depende de revelar secretos. La presencia del mejor amigo hace que la última confesión tenga consecuencias. En el ejemplo se pasa de una falta cómica a otra que dañó a un tercero y finalmente a una verdad que el amigo está escuchando. El piso visible orienta al espectador.

El autor pide ordenar primero las dificultades. Si dos cumplen el mismo papel, una sobra. Cada frase posterior debe corresponder a una acción, un objeto o un cambio de información. Sugiere dar a un lector nuevo solo el texto y pedirle la primera frase en la que se iría.

**Aplicación.** El baño sirve de ejemplo gracioso, el segundo pan contradice lo que Nico cree y el retrato lo implica personalmente. El costo final es la tentación de ocultar que extraña a su hermana. La prueba de lectura consiste en anotar cuándo se sospecha que la niña existe y cuándo se entiende la contraseña. Si se confunden los dos momentos hay que cambiar el orden o la duración del dibujo.

### [09:41–10:51 · Elegir la interpretación y dejar aire](https://www.youtube.com/watch?v=667FvENLJYs&t=581s)

La comparación de tres voces emplea la misma frase y oculta el nombre. Alrededor de [10:13](https://www.youtube.com/watch?v=667FvENLJYs&t=613s) se ven tres controles de reproducción y la tercera opción resaltada. El criterio es la interpretación de la situación. El autor también insiste en proteger la credencial, comprobar el uso comercial y calcular el gasto. Reduce huecos al editar, conservando la preparación de la confesión.

**Aplicación.** Se generaron pruebas reales con ElevenLabs y se eligieron dos voces. [La ficha de locución](../produccion/la-ultima-letra/locucion.json) conserva el texto dirigido y los identificadores de las cinco tomas empleadas. [El montaje](../reals/sonido.py) adapta las marcas después de cada corte y cambio de velocidad. Los dos silencios más importantes admiten una llamada de dos golpes y una respuesta de tres. El procedimiento evita volver a cobrar la voz al cambiar una cámara.

### [10:51–12:05 · Coreografiar la palabra y revisar la imagen](https://www.youtube.com/watch?v=667FvENLJYs&t=651s)

Se juntan tiempo de voz, gestos, caras, cámara y texto. La demostración contrapone tres fallos en una misma pantalla. Uno tiene una sonrisa en un instante de vergüenza, en otro desaparece una mano, y el tercero recorta el accesorio y la cabeza. La hoja numerada facilita señalar el defecto. El autor sugiere guardar la última versión útil y, después de dos intentos fallidos, simplificar la pose o cambiar la cámara.

**Aplicación.** [Los 41 planos](../produccion/motor/4-historias/la-ultima-letra/tomas.js) se anclan a frases y palabras. Se reservaron tiempos absolutos para los golpes en los huecos de una versión de audio concreta. Al cambiar la voz hay que recalibrarlos. La primera revisión del MP4 detectó colisiones de las manos en los planos 39 y 41 y una boca tapada en el 3. Revisamos la pose del brazo que quedaba libre y retrasamos el gesto de la boca. El revisor puede comprobar geometría, imagen y sincronía. El sentido de una mirada o la sorpresa del final se comprueban mirando el montaje.

### [12:05–14:00 · Registrar, publicar y aprender](https://www.youtube.com/watch?v=667FvENLJYs&t=725s)

El autor propone que cada arreglo deje por escrito síntoma y solución, de modo que el capítulo siguiente parta de un mundo estable. Recomienda continuar en la misma carpeta si una sesión se agota y controlar permisos de música. [El fragmento final](https://www.youtube.com/watch?v=667FvENLJYs&t=761s) se concentra en la parada y la confesión. La puerta sigue bloqueada hasta que el amigo también revela lo que sabía. El último dato obliga a interpretar de otra manera la espera. El paquete aporta el episodio de ejemplo completo.

[Al cerrar](https://www.youtube.com/watch?v=667FvENLJYs&t=785s), sugiere titular con la regla y estudiar dónde se marcha el público al cabo de unos días. Si ocurre al inicio probaría otro arranque, y si sucede en el centro buscaría una dificultad repetida. Cierra recordando que las cifras de los ejemplos no garantizan un resultado y que hay tres escenarios disponibles.

**Aplicación.** Nuestro título propuesto es *Cada mentira te borra una letra del nombre*. El video usa voces y efectos, sin música. Los cambios del siguiente episodio se decidirán después de medir señales comparables de audiencia desde cuentas autorizadas. Los trámites de [aprobación](../../../guias/telegram.md) y [publicación](../../../guias/redes.md) pertenecen al proyecto REALS y van después de este tutorial.

## Qué hay realmente dentro del ZIP

| Área | Componente | Qué entrega |
|---|---|---|
| Asistencia | `.claude/skills/` | Instrucciones para investigar, proponer, juzgar, escribir, montar y recordar errores. Su presencia no ejecuta tareas. |
| Referencias | `1-investigacion/` | Un lugar para guardar canales y conclusiones. Las fichas locales se generan aparte. |
| Mundo | `2-mundo/` | Navegador, Three.js, escenarios, cuerpo articulado, caras, prendas, cámara, rótulos, efectos, capturas y salida por FFmpeg. |
| Reparto | `3-personaje/` | Definiciones JSON y muestras para probar siluetas. |
| Capítulo | `4-historias/01-elevador/` | Esquema de dificultades, guion, narración, tiempos, desglose de planos y código del ejemplo. |
| Voz | `5-voz/` | Utilidades del autor para muestras y edición. En REALS se adaptaron las alineaciones reales de ElevenCreative MCP. |
| Memoria | `aprendizaje/` | Archivos para guardar errores, gustos, criterio y avance. |

El [repositorio del autor](https://github.com/cimientosiaoficial/mi-canal) permite usar la carpeta para hacer videos, incluso monetizados, y pide que no se revenda ni se publique como propia. En este proyecto se mantiene fuera del historial Git. Al distribuir material hay que conservar los avisos que correspondan a sus componentes y revisar las condiciones de la voz elegida.
