# Cómo se hacen las historias animadas de bloques

> La referencia elegida por Julio es la [V4 con Numbers](guia-serie.md). Los criterios para repetir su tratamiento de las voces y las pausas están en la [ficha de mezcla](../produccion/musica/numbers-v4.md).

**Para una serie con Nico y Lía, conviene seguir con la animación por código que produjo el piloto.** La prueba más difícil, hacer coincidir cinco golpes de mesa con la voz, ya funciona en el salón. Si una historia futura exige una pelea coreografiada, una multitud o una cámara que atraviese varios ambientes, probaría primero el plano difícil en Blender. Conservaría las mismas marcas de voz y la misma duración para poder comparar las dos versiones.

[El tutorial que dio origen al proyecto](tutorial-667FvENLJYs.md) · [Guion del piloto](../produccion/la-ultima-letra/guion.md) · [Planos programados](../produccion/motor/4-historias/la-ultima-letra/tomas.js) · [Diseño de objetos y encuadres](../produccion/arte-utileria.md)

## Elegir el método según el plano

| Método | Qué se prepara una vez | Qué cambia por capítulo | Qué cuesta corregir |
|---|---|---|---|
| Three.js y FFmpeg, como en REALS | Personajes, posturas, salón, cámaras y rótulos | Guion, audio, tiempos, objetos y acciones | Una pose o interacción que el repertorio de movimientos todavía no admite |
| Roblox Studio y Moon Animator | Esqueletos, ciclos, utilería y posiciones de cámara en Studio | Actuación mediante fotogramas clave, cambios de foco narrativo y captura | Hacer coincidir un objeto con una mano y repetir la captura sin saltos ni interfaz |
| Escenario en Studio y actuación en Blender | Geometría, materiales, esqueleto comprobado y controles de animación | Coreografía, luces, cámaras y render por plano | Transferencia entre programas, trabajo de pose y tiempo de cálculo |
| Modelado en Blender, animación en Three.js y composición aparte | Modelos originales, puntos de giro, nombres de huesos y una prueba de exportación | Movimientos por código, escenas, efectos y subtítulos | Mantener compatibles los tres pasos y resolver diferencias de materiales y escala |

Las últimas tres rutas se estudiaron como alternativas. El MP4 del piloto se produjo con la primera. La estética de bloques por sí sola no identifica con qué programa se hizo un video.

## Seis demostraciones que se complementan

Consulta del 31 de diciembre de 2026 UTC. Los títulos y canales se comprobaron mediante los metadatos públicos de YouTube. El análisis de los pasos procede de los subtítulos exportados. En algunos casos son automáticos, así que las marcas llevan al pasaje y pueden adelantarse unos segundos. Las promesas de visitas y los tiempos de ejecución de cada creador dependen de su propio contexto.

### 1. Cómo convertir una regla en planos

[Blurky · “In This Town” Videos: How to Make Them](https://www.youtube.com/watch?v=U1bIPzHfMlA)

- [00:19](https://www.youtube.com/watch?v=U1bIPzHfMlA&t=19s). La regla altera rutinas corrientes. Basta cambiar lo que se ve en un buzón o cómo se pasa lista para que se entienda que la costumbre afecta a todo el pueblo.
- [00:38](https://www.youtube.com/watch?v=U1bIPzHfMlA&t=38s). Una excepción pone a alguien en peligro, el protagonista descubre el motivo y toma una decisión. El desenlace cambia cómo se entiende el arranque.
- [01:08](https://www.youtube.com/watch?v=U1bIPzHfMlA&t=68s). El autor separa escenario, personajes, voz, traslado a Blender, cámara, movimiento y edición. En [01:35](https://www.youtube.com/watch?v=U1bIPzHfMlA&t=95s) asigna a la cámara parte del movimiento y propone alternar el plano que explica el entorno con el que recoge la reacción.

**Prueba para el próximo guion.** Dibujar tres cuadros sin texto, el objeto normal transformado por la regla, la única persona que actúa distinto y el objeto al final. Si el primero y el tercero dicen lo mismo, revisar qué descubrió el protagonista. En el piloto sirven la silla vacía, la segunda ración y la misma ración en manos de Lía.

### 2. Comparar motores sin cambiar la historia

[Lim Vic · How to Make Viral “In This Town” Roblox Shorts (FREE, Mobile + PC Full Tutorial)](https://www.youtube.com/watch?v=1tSOpPbIKhY)

En [00:31](https://www.youtube.com/watch?v=1tSOpPbIKhY&t=31s) distingue un motor ligero con Three.js y otro basado en Blender. En [02:05](https://www.youtube.com/watch?v=1tSOpPbIKhY&t=125s) y [03:39](https://www.youtube.com/watch?v=1tSOpPbIKhY&t=219s) presenta la misma premisa para comparar las salidas. Sus estimaciones de minutos por render carecen de datos suficientes para calcular la capacidad de este servidor.

**Prueba comparable.** Usar los mismos seis segundos de audio, la misma posición de cámara y una única acción. Medir legibilidad de ojos y manos en el teléfono, tiempo hasta ver la primera imagen, tiempo de corrección y memoria máxima. Una demostración iniciada desde el móvil deja abierta la pregunta de dónde se ejecuta el render. Tampoco se presupone que otro asistente pueda instalar o ejecutar los paquetes del video.

### 3. Mejorar la puesta en escena con una prueba corta

[Version Six · How to Make Roblox “In This Town” Viral Shorts (Step by Step + Free Skill)](https://www.youtube.com/watch?v=PJjXT9aQk3c)

| Pasaje | Qué hizo el autor | Qué comprobar en REALS |
|---|---|---|
| [00:55–01:41](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=55s) | Describe una comparación de 61 piezas de cuatro canales, con cortes, luz, movimiento y voz. Encuentra diferencias de historia entre videos visualmente parecidos. | Comparar dentro de una cuenta y a igual antigüedad. Es una hipótesis del autor sobre su muestra. La tabla original no forma parte de los datos de REALS. |
| [02:25–03:24](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=145s) | Propone explicar pronto la regla y su costo, y hacer que la debilidad del personaje resuelva el conflicto. | Preguntar qué se perdería antes del segundo diez. Mostrar la prueba que cambia la interpretación antes de explicarla. |
| [05:35–06:25](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=335s) | Ensaya diez segundos con dos personajes y revisa proporciones, posición de brazos y apoyo de los pies. | Ensayar la acción que más depende de un contacto. Para una caminata, fijar un punto del suelo y mirar si la suela se desliza mientras soporta el peso. |
| [06:33–07:22](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=393s) | Desplaza la luz frontal unos 45° hacia un lateral, añade un contraluz y asocia el movimiento de boca con los turnos. | Revisar el relieve de la cara y la separación del pelo respecto del fondo. La voz en primera persona puede ser pensamiento. Activar la boca solo cuando el personaje habla en escena. |
| [08:45–09:12](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=525s) | Detecta que la luz exterior y la del interior se acumulan. Mantiene la continuidad de la calle vista desde una ventana. | Probar las luces por separado. Revisar dos ángulos de la misma habitación para detectar sombras incoherentes o zonas blancas sin detalle. |
| [09:12–10:02](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=552s) | Separa movimiento, decoración y materiales entre tres agentes. Una versión posterior atraviesa el vidrio y rompe encuadres. Recupera el último resultado válido. | Asignar archivos distintos por especialidad. Tras integrarlos, repetir una captura del mismo instante y conservar el MP4 revisado hasta comparar el nuevo. |

### 4. Del decorado al actor en Blender

[JamsTheMans · How I Make My Roblox Animations in Blender & Roblox Studio!](https://www.youtube.com/watch?v=M6ygoJXuC7s)

El autor lo presenta como una demostración de su trabajo. En [01:12](https://www.youtube.com/watch?v=M6ygoJXuC7s&t=72s) exporta el escenario y el personaje por separado en OBJ. En [01:37](https://www.youtube.com/watch?v=M6ygoJXuC7s&t=97s) vincula el accesorio a la cabeza y las piezas al esqueleto. Esta distinción evita perder horas al importar. El [manual de OBJ de Blender](https://docs.blender.org/manual/en/5.0/files/import_export/obj.html) indica que el archivo transporta geometría y materiales básicos y carece de esqueleto, parentesco entre objetos y cámara.

A [02:36](https://www.youtube.com/watch?v=M6ygoJXuC7s&t=156s) incorpora audio y usa la forma de onda para animar. Primero fija una postura legible, luego acompaña el torso con la cabeza y termina el gesto de las manos sobre un accesorio. En [03:52](https://www.youtube.com/watch?v=M6ygoJXuC7s&t=232s) ensaya cambios de pose cada tres cuadros. En una línea de tiempo a 30 fps eso equivale a diez poses distintas por segundo en las curvas afectadas. El [modificador de interpolación escalonada](https://docs.blender.org/manual/en/5.3/editors/graph_editor/fcurves/modifiers.html) permite explorar ese efecto. Mantendría fluidos cámara y texto y revisaría cuadro por cuadro los contactos.

**Si el modelo debe volver al navegador**, una alternativa a probar es exportar una copia glTF con animación y comprobarla en Three.js. El [exportador glTF de Blender](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) contempla transformaciones de objetos, huesos y formas. El [sistema de animación de Three.js](https://threejs.org/manual/pages/animation-system.html) organiza las propiedades animadas en pistas. REALS utiliza un cuerpo propio. Incorporar un modelo externo exigiría adaptar el cargador y las posiciones de manos y ojos.

### 5. Cómo controlar cada postura en Studio

[Sam Earth · How to make VIRAL Roblox animation shorts with Moon Animator (Full Tutorial)](https://www.youtube.com/watch?v=CwZuyxA6CBc)

1. [00:54](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=54s). Elegir el esqueleto antes de animar. La [guía del generador de personajes](https://create.roblox.com/docs/studio/rig-builder) distingue R6, con seis piezas, de R15, con quince y mayor rango de movimiento. Para probar un golpe preciso de muñeca y codo conviene comparar cuánto movimiento independiente permite cada opción.
2. [03:27](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=207s) y [06:25](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=385s). Fijar la postura, reflejarla y repetir el ciclo. Revisar la transición del último fotograma al primero. Para una marcha, ajustar el avance del cuerpo a la distancia que recorre el pie.
3. [08:55](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=535s) y [16:00](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=960s). Elegir cómo acelera la acción entre dos posturas. Superponer la pose anterior ayuda a comprobar la trayectoria de una mano. El [editor de animación de Studio](https://create.roblox.com/docs/animation/editor) también permite cambiar la interpolación por fotograma clave.
4. [19:25](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=1165s) y [22:25](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=1345s). Vincular el objeto al brazo adecuado y transferir ciclos entre esqueletos compatibles. Dar nombres distintos a las copias evita aplicar la actuación al personaje equivocado.
5. [23:51](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=1431s) y [27:26](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=1646s). La posición y orientación de cámara se animan con CFrame. El campo de visión controla cuánto entra en cuadro. Mover la cámara cambia la relación entre primer término y fondo. Ensayar cada parámetro por separado antes de combinarlos.
6. [30:54](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=1854s). Mover la luz en el momento en que cambia la historia. Para capturar, revisar que no queden nombres ni herramientas superpuestos, como se ve desde [06:55](https://www.youtube.com/watch?v=CwZuyxA6CBc&t=415s).

**Costo y entorno.** Aunque la descripción del video usa la palabra «gratis», la [ficha oficial de Moon Animator 2 de @xsixx](https://create.roblox.com/store/asset/4725618216) mostraba un precio de compra durante la consulta. La [guía de instalación de Studio](https://create.roblox.com/docs/studio/setup) documenta Windows y macOS. Para este proyecto lo reservaría a una estación de trabajo si se elige esa ruta.

### 6. Separar el render de imagen del montaje de texto

[Misterhill · Cara Bikin Animasi Gaya Roblox Viral “In This Town” Pakai Claude AI](https://www.youtube.com/watch?v=yxkj0VOw5hE) · Tutorial en indonesio

- [03:04–04:34](https://www.youtube.com/watch?v=yxkj0VOw5hE&t=184s). El autor parte de una costumbre local, imagina la excepción y la convierte en la solución. Propone una imagen por frase y usa una palabra destacada. El límite de diez palabras por frase es su regla de edición.
- [04:34–05:16](https://www.youtube.com/watch?v=yxkj0VOw5hE&t=274s). Cierra la voz y obtiene marcas por palabra antes de calcular imágenes. Sube el tono conservando la velocidad. [Version Six, en 04:56](https://www.youtube.com/watch?v=PJjXT9aQk3c&t=296s), modifica ambos parámetros. En [la mezcla de REALS](../reals/sonido.py) usamos el [filtro de tempo de FFmpeg](https://www.ffmpeg.org/ffmpeg-filters.html#atempo) por fragmento, desde 1,00 hasta 1,11, conservando natural la pregunta de Lía.
- [05:16–06:40](https://www.youtube.com/watch?v=yxkj0VOw5hE&t=316s). Construye el reparto de bloques en Blender, programa los pasos según la distancia recorrida y calcula movimientos secundarios. Para el encuadre vertical sugiere situar una figura por delante de la otra o cortar a planos individuales. Comprueba una imagen por toma.
- [06:40–07:27](https://www.youtube.com/watch?v=yxkj0VOw5hE&t=400s). Renderiza la imagen en Chrome y compone voz y subtítulos en Remotion. Esta separación admite corregir un texto sin volver a calcular el mundo. El piloto actual dibuja la palabra dentro del propio render. Su archivo SRT permite revisar el texto y los tiempos, pero editarlo deja intactas las letras ya visibles en el MP4.
- [07:27–08:55](https://www.youtube.com/watch?v=yxkj0VOw5hE&t=447s). Revisa los fotogramas contiguos a los cortes y prueba iniciar el gesto antes de cambiar de cámara. Así, al entrar al plano detalle, el espectador ya sabe hacia dónde mirar.

## Ejercicio de producción con la contraseña del piloto

El reloj del episodio es la voz aprobada. La tabla combina [el guion](../produccion/la-ultima-letra/guion.md), las marcas de `resultados/la-ultima-letra/palabras.json` y los desplazamientos del [archivo de tomas](../produccion/motor/4-historias/la-ultima-letra/tomas.js). Los números se refieren a este montaje. Cambiar la toma de voz exige volver a colocar los efectos.

| Segundo | Qué se ve o se oye | Qué revisar |
|---|---|---|
| 36,155 | Nico escucha y dirige la mirada hacia la derecha. | El espectador debe anticipar la dirección del corte. |
| 36,800 | Entra el detalle del lado de la silla vacía. | El primer golpe aún no ha ocurrido. |
| 37,550 y 37,900 | Suenan dos impactos y se ven sus ondas. | La frase anterior termina a los 37,415 s. La siguiente comienza a los 38,340 s. |
| 39,530 | La cámara pasa a la izquierda. La mano de Nico queda a la vista. | El brazo debe tener alcance suficiente para llegar a la madera. |
| 40,140, 40,400 y 40,660 | Responde con tres golpes. | Los tres caen entre el final de la palabra «tres» a los 40,044 s y la frase de reconocimiento a los 41,041 s. |
| 42,452 | El nombre de Lía devuelve la luz cálida. | Aún se conserva una sola letra para Nico. |
| 43,322 y 44,636 | Primero se mueve la silla. Después aparecen ambos hermanos. | El cambio de plano deja ver el pan que ahora sostiene Lía. |

### El mismo golpe en tres herramientas

- **Motor del piloto.** Definir un instante de contacto. Desde 0,13 s antes llevar la mano hacia el punto de la mesa, disparar la onda y el sonido en el impacto e iniciar el regreso 0,01 s después. Los tres golpes usan la misma función. Si el codo no llega, mover el cuerpo y revisar el alcance.
- **Moon Animator.** Probar tres poses en la pista del brazo, muñeca levantada, contacto y rebote. Copiar el ciclo dos veces, ubicar el punto de contacto de cada copia sobre el sonido y mirar la trayectoria con la superposición de fotogramas. Mantener quieta la mesa.
- **Blender.** Marcar los tres picos en el audio. Usar un objetivo situado en el tablero para colocar la mano y revisar en una vista lateral que el puño se detenga en la superficie. Animar hombro y codo antes del contacto. Al alejar la cámara debe seguir leyéndose la respuesta.

Con 30 fotogramas por segundo, los contactos más próximos al sonido quedan en los cuadros 1204, 1212 y 1220 si el primero de la película es el cero. El cálculo es `redondear(segundos × 30)`. Si el programa inicia la numeración en uno, sumar uno. Mantener la precisión original del sonido incluso cuando la imagen deba caer en el cuadro más cercano.

**Cómo evaluar el ritmo.** Los 41 planos del piloto suman 59,63 s. Al restar los tiempos programados consecutivos, la mediana es 1,33 s y la media 1,45 s. Hay 33 planos entre uno y dos segundos, tres más breves y cinco más largos. Los dos planos que superan 2,5 s corresponden al amago de mentira y a la respuesta final. La actuación necesita tiempo allí. La duración se midió sobre el plan de cámara, antes de redondear al cuadro.

## Qué enviar al VPS

La hipótesis de trabajo es un VPS con 4 vCPU, 8 GB de RAM y 120 GB de disco. La velocidad, el sistema y la GPU disponibles en destino requieren una medición real. Separaría la generación de la voz de la cola de render. Si se corrige un encuadre, se reutiliza el archivo de audio con su alineación.

~~~mermaid
flowchart TD
    A[Guion y diseño propio] --> B[Escuchar y aprobar voz]
    B --> C[Marcas por palabra y plan de cámara]
    C --> D[Prueba del plano difícil]
    D --> E{¿Se entiende y respeta los contactos?}
    E -- Ajustar pose --> D
    E -- Precisa trabajo manual --> F[Corregir en la estación de trabajo]
    F --> D
    E -- Sí --> G[Un render de prueba en el equipo de destino]
    G --> H{¿Tiempo y memoria aceptables?}
    H -- Sí --> I[Render completo en destino]
    H -- No --> J[Render en equipo local con GPU]
    I --> K[Revisión técnica y visionado completo]
    J --> K
    K --> L[Paquete para aprobación]
~~~

### Una prueba corta que se puede repetir

Con la base verificada, las dependencias instaladas y la voz privada del piloto preparada, ejecutar desde la carpeta del agente. El primer comando solicita imágenes fijas. El segundo produce un fragmento de 180 cuadros con las dos series de golpes. El nombre del MP4 debe estar libre. Los dos comandos usan el adaptador [reals/motor.py](../reals/motor.py).

~~~sh
python -m reals.motor foto --cpu --historia la-ultima-letra --alto 960 --t 37.7,40.14,40.40,40.66,42.55
python -m reals.motor grabar --cpu --historia la-ultima-letra --alto 960 --de 36.8 --a 42.8 --salida resultados/prueba-nudillos-960.mp4
~~~

1. Anotar el tiempo de arranque por separado del tiempo de dibujo. Medir el máximo de RAM del conjunto de procesos y el espacio libre antes y después. Comprobar que el archivo se reproduce de principio a fin y que se distinguen los cinco contactos.
2. Repetir el segundo comando con `--alto 1920` y otra salida. Al pasar de 540 × 960 a 1080 × 1920 se cuadruplica la cantidad de píxeles. La duración del cálculo se obtiene de la nueva medición.
3. Usar una segunda prueba con dos personajes, por ejemplo `--de 54 --a 59.6`. Para estimar una duración conservadora, tomar el tramo más lento por cuadro, multiplicar por 1789 y sumar un arranque. El resultado orienta la planificación y se debe contrastar con el primer capítulo completo.
4. Si el servidor empieza a intercambiar memoria con el disco, pierde el contexto gráfico o rebasa la ventana prevista, mantener allí el catálogo, la cola y las verificaciones. Un equipo con GPU puede devolver el MP4 terminado.

**Por qué empezar con un trabajo a la vez.** El grabador de la versión 1.1 utiliza el puerto local 8795 como bloqueo para impedir dos grabaciones simultáneas en la misma máquina. Conviene poner los capítulos en cola y mantener ese puerto cerrado al exterior. Preparar guiones, actores y decorado puede hacerse en paralelo sobre copias separadas.

El motor pasa imágenes YUV 4:2:0 de ocho bits a FFmpeg. Un capítulo de 1789 cuadros a 1080 × 1920 mueve unos 5,18 GiB de datos crudos a lo largo del render. El proceso entrega cada cuadro a medida que el codificador lo admite. La RAM máxima depende del navegador, sus texturas y el codificador, que trabajan al mismo tiempo.

La opción `--cpu` pide [SwiftShader mediante ANGLE en Chromium](https://chromium.googlesource.com/chromium/src/%2B/main/docs/gpu/swiftshader.md), que ejecuta los gráficos en CPU. Conviene comprobar expresamente que la compilación instalada crea el contexto WebGL. En una ruta distinta, [Blender permite renderizar un archivo en segundo plano](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html) y [Remotion permite limitar los procesos simultáneos](https://www.remotion.dev/docs/renderer/render-media#concurrency). Ninguna de esas dos herramientas extra es necesaria para el piloto.

## Dos cautelas al investigar

- [In This Town · Someone Keeps Posting My Roblox Videos. Check the Name](https://www.youtube.com/watch?v=Sj_Lqbcgr9U&t=21s). El creador describe republicaciones que considera ajenas. El testimonio explica por qué una misma historia puede aparecer con otro usuario. Para atribuir autoría conviene enlazar los perfiles que el propio creador identifica y conservar el ID de cada versión. Las vistas de dos publicaciones siguen siendo dos métricas distintas.
- [Meep Man · Roblox Blender Animation Tutorial 2025 | Roblox Studio + Blender](https://www.youtube.com/watch?v=k8hanW7FFuA). La descripción menciona herramientas de intercambio. En el material exportado predominan indicaciones musicales, sin una explicación verbal de pasos que permita reconstruirlos. Se incluye como referencia visual para consultar. La secuencia de exportación de esta guía se fundamenta en JamsTheMans y la documentación de los formatos.
