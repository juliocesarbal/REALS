# Duración y ritmo del episodio

**Mide por separado el tiempo de narración y el tiempo de pantalla.** En [La última letra](../../produccion/la-ultima-letra/guion.md) las cinco tomas originales suman 65,04 s. Una vez editada, la voz dura 58,911 s. El plano final se mantiene 0,720 s más para que se vea la reacción de los hermanos.

## Cómo presupuestar un guion nuevo

1. Graba una lectura con la intención y las respiraciones que quieres conservar. Cuenta solo las palabras que realmente se pronuncian. Cronometra aparte las acciones que necesitan silencio.
2. Calcula `segundos de lectura = 60 × palabras / palabras por minuto`. Suma las acciones pendientes y el tiempo que deseas sostener el último plano. Una pausa incluida en la lectura ya está contada.
3. Las cinco intervenciones de [Dos copias](guion.md) suman 60 palabras. A 150 palabras por minuto ocuparían 24 s. Si faltan 1,5 s para la palmada y el obturador y 1 s para ver la foto, reserva 26,5 s. Sustituye la estimación por una medición del libreto elegido.
4. Si el resultado se alarga, tacha primero las frases que explican lo que ya muestra la imagen. Después junta obstáculos equivalentes. Vuelve a leer antes de acelerar el audio. Si falta tiempo para reconocer un objeto, prolonga su plano y recorta otra parte.

La [selección de referencias](../../investigacion/patrones.md) recoge historias de duraciones distintas y favorece las de mayor alcance. Usa las comparaciones por red e idioma para escoger una segunda versión que valga la pena probar. La duración mediana de otros canales no determina cuánto necesita este desenlace.

## Mapa del piloto

Los límites interiores se toman del comienzo de cada frase en `resultados/la-ultima-letra/palabras.json`. Incluyen el aire hasta la siguiente sección. Para regenerar esa alineación, consulta la [guía de voz](voz.md).

| Intervalo en segundos | Frases | Pregunta para revisar el corte |
|---|---|---|
| 0–6,410 | 1–2 | ¿Se ve desaparecer una letra y se entiende qué afirmación dejó a Nico en peligro? |
| 6,410–10,833 | 3–4 | ¿Queda clara la posibilidad de recuperar a alguien recordando su nombre? |
| 10,833–15,752 | 5–7 | ¿Se reconoce el regreso al inicio del día y la primera mentira? |
| 15,752–24,266 | 8–12 | ¿Hay tiempo para notar la silla y las dos mitades antes de que se borre la ce? |
| 24,266–35,607 | 13–19 | ¿Se distinguen los cuatro rostros antes de acercarse a la niña? |
| 35,607–43,442 | 20–23 | ¿Se cuentan dos golpes, después tres y solo entonces se oye «Lía»? |
| 43,442–49,256 | 24–26 | ¿Se ve el pan en manos de Lía antes de su pregunta? |
| 49,256–59,631 | 27–31 y cola | ¿Se entiende por qué Nico cambia de respuesta y queda tiempo para ver a los dos? |

**Comprobación numérica.** Las 186 palabras de la pista editada dan unas 189,4 palabras por minuto, incluidos los silencios. Los [41 planos](../../produccion/motor/4-historias/la-ultima-letra/tomas.js) producen 40 cambios de plano. A 30 fotogramas por segundo, el motor redondea `59,631 × 30` a 1789 cuadros. El video resultante dura aproximadamente 59,633 s por conteo de cuadros. Usa los tiempos de audio sin redondear para fijar los impactos.

## Dos pruebas de montaje

Con el [motor](../../reals/motor.py) preparado y los archivos de voz disponibles, graba seis segundos en una ruta libre. El recorte contiene los cinco golpes y el comienzo del nombre de Lía.

```powershell
python -m reals.motor grabar --historia la-ultima-letra --alto 960 --de 36.8 --a 42.8 --salida resultados/prueba-ritmo-01.mp4
```

El fragmento debe tener 180 cuadros. El primer golpe cae a 0,750 s del inicio del fragmento y el último a 3,860 s. Comprueba esos puntos en reproducción normal y después cuadro por cuadro. Si pruebas un [fondo musical](../derechos-musica.md), compara con la versión sin música a igual volumen de voz y sin mover el inicio.

Para el control completo, indica el MP4 de la misma versión del guion y la voz. El revisor compara la duración con la película entera. Pasarle el recorte anterior produciría una discrepancia esperable.

```powershell
python -m reals.motor revisar --historia la-ultima-letra --video resultados/La-ultima-letra.mp4
```

## Antes de cerrar

- [ ] Lee el informe y las hojas numeradas en `resultados/la-ultima-letra/revisar/`. Contrasta los avisos con la [revisión de imagen](imagen.md).
- [ ] Sin detener la reproducción, un espectador puede indicar qué se perdió, cuándo reconoció a Lía y por qué la última frase importa.
- [ ] Si cambió la voz, vuelve a generar palabras y subtítulos y comprueba los tiempos absolutos de los golpes. Si cambió solo la cámara, conserva la alineación.
- [ ] Para comparar versiones, anota qué cambió, la duración y el segundo de la revelación en cada una. En un pase privado registra quién entendió el giro. Si luego dispones de analítica propia, compara el porcentaje que llega al giro y los segundos vistos en la misma ventana de observación.
