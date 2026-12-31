# Cómo cambia una plaza en 101 segundos

**Caso de estudio** · [@klipt0, el pueblo que mira sus propias historias](https://www.tiktok.com/@klipt0/video/7719217649737157909) · [Transcripción de contraste](https://ttanon.com/@klipt0/video/7719217649737157909) · Consulta del 31 de diciembre de 2026 UTC.

A las seis, la calle queda vacía. Al final, a la misma hora, la plaza se llena. El efecto funciona porque el espectador puede comparar dos imágenes sin saber nada de la biografía del personaje. Para escribir un episodio nuevo conviene diseñar primero ese par de imágenes.

| Intervalo | Función del momento | Qué se observa y por qué importa |
|---|---|---|
| 0–9 s | Regla verificable | Vista elevada de la plaza, acercamiento al reloj, vecinos que se retiran y un caminante que queda solo. La hora transforma una costumbre abstracta en un evento predecible. |
| 9–17 s | Explicación visual | Aparece el programa que consume el pueblo. El presentador rojo y el salón doméstico se alternan, conectando lo que sucede fuera y dentro. |
| 17–31 s | Excepción y comedia | El animal con antenas sigue por la calle y aparece en la panadería. Un protagonista diferente puede actuar cuando el resto queda paralizado. |
| 31–45 s | Incidente | Se repite la espera, pero la pantalla reemplaza al anfitrión con un aviso. Se enseñan varios oficios y edades afectados por el fallo. |
| 45–59 s | Investigación y revelación | Una pendiente conduce al cuarto de las antenas. El rojo del presentador destaca bajo luz azul. El autor agotado cambia la lectura del problema. |
| 59–66 s | Decisión | Una cámara vacía, una bombilla y un dibujo permiten presentar una salida. La idea es cambiar quién hace el programa. |
| 66–81 s | Prueba pública | Se regresa a la plaza, esta vez con gente. La preparación incluye al creador, los niños y una figura mayor. El trípode entra en cuadro. |
| 81–92 s | Resultado | El encuadre se abre y permite descubrir la escala de la participación. Se mantiene más tiempo que los planos de exposición. |
| 92–101 s | Cierre | La misma pantalla muestra a la comunidad. El plano nocturno del presentador cierra el conflicto emocional. |

Los intervalos son aproximaciones editoriales agrupadas. El contador de TikTok muestra 1:41. La copia generada por la función oficial de descarga, antes de cambiar el encargo a fichas de texto, incluía una cartela adicional. Se midieron únicamente los primeros 101 s. Se revisaron el reproductor, fotogramas cada dos segundos y tres transiciones en detalle. El archivo y la transcripción íntegra quedan fuera de la biblioteca.

## Qué se midió

La copia de análisis era H.264 de 576 × 1024 a 30 fotogramas por segundo con audio AAC estéreo de 44,1 kHz. Estas propiedades corresponden a una **versión de distribución**. El formato del máster del creador sigue sin conocerse.

| Umbral de cambio de escena | Transiciones al agrupar las separadas por menos de 0,4 s | Intervalo mediano |
|---:|---:|---:|
| 8 | 52 | 1,83 s |
| 10 | 51 | 1,85 s |
| 12 | 50 | 1,87 s |

Se utilizó [scdet de FFmpeg](https://ffmpeg.org/ffmpeg-filters.html#scdet) a 288 × 512. Con umbral 8 hubo 55 detecciones antes de agrupar. Alrededor de 66,4 s se juntan un desplazamiento y un corte. A 80,8 s hay un breve plano cenital entre dos encuadres, y a 99 s un cambio de luz dentro del plano nocturno. Agrupar puede eliminar un plano verdadero. Un acercamiento continuo puede provocar una detección falsa. Con umbral 10, los intervalos centrales van aproximadamente de 1,51 a 2,3 s. Se cuentan intervalos hasta el inicio y final del tramo. El salto de 85,83 a 92,20 s invita a revisar manualmente el movimiento de cámara.

El audio integrado medido con [ebur128](https://ffmpeg.org/ffmpeg-filters.html#ebur128) fue de −15,5 LUFS, con rango de 4,4 LU y pico verdadero aproximado de −2,8 dBTP. No permite deducir qué proveedor generó la voz, el volumen de la pista aislada ni si hubo síntesis. El texto blanco grueso tiene borde oscuro. Las palabras de énfasis alternan amarillo, rojo y otros colores. La posición se mantiene cerca del 77 % de altura en las tomas observadas. Conviene elevarla si la interfaz de destino la tapa.

Para reproducir las mediciones con **material propio o autorizado**, el siguiente ejemplo analiza el tramo elegido sin guardar video.

```sh
ffmpeg -hide_banner -i propia.mp4 -an -vf "trim=end=101,scale=288:512,scdet=threshold=10" -f null -
ffmpeg -hide_banner -i propia.mp4 -vn -af "atrim=end=101,ebur128=peak=true:framelog=verbose" -f null -
```

## Dos resultados distintos en el mismo perfil

| Observación directa en TikTok | Ritual de las seis | [Búsqueda del tesoro](https://www.tiktok.com/@klipt0/video/7720316097471237396) |
|---|---:|---:|
| Duración de la historia | 101 s | 91 s |
| Vistas aproximadas | 2.000.000 | 4.300.000 |
| Me gusta aproximados | 360.500 | 586.600 |
| Comentarios | 2.296 | 2.087 |
| Guardados aproximados | 41.200 | 42.100 |
| Compartidos aproximados | 13.500 | 160.000 |
| Compartidos por mil vistas | 6,75 | 37,21 |
| Me gusta por mil vistas | 180,25 | 136,42 |

La historia del tesoro convierte un cartel de recompensa en una multitud de aspirantes y termina cuestionando si el premio era único. Tiene unas 5,5 veces más compartidos por vista, mientras que el relato del ritual obtiene más Me gusta por vista. Los contadores son públicos y redondeados, con edades y exposición diferentes. Dos piezas no bastan para atribuir el resultado a un recurso narrativo. **Ensayo recomendado** — publicar dos historias originales de duración comparable, una con cierre emocional y otra con una pregunta visual resuelta en el último plano. Comparar las tasas a 24 horas y a siete días sin cambiar de cuenta ni mezclar plataformas.

## Decisiones reutilizables

1. Preparar un escenario principal con dos estados opuestos, un reloj o señal legible y un objeto que provoque la acción.
2. Reservar tres escalas de cámara para cada lugar. Un plano amplio establece la regla, el medio muestra la reacción y el detalle revela la trampa.
3. Dar al personaje que se aparta del resto una silueta y un color que se reconozcan incluso de espaldas.
4. Hacer que el protagonista cambie la situación por una decisión propia. Dejar tiempo para leer el resultado.
5. Diseñar figuras, nombres, decorados, objetos y voces nuevos. La evidencia disponible no identifica el software que usó @klipt0.
