# Historias de deporte en dos minutos

[Inicio](../README.md) · [Guion de la revancha](../produccion/el-tercer-golpe/v02/guion.md) · [Guion de Lía](../produccion/la-ultima-curva/guion.md)

## Cómo abrir la próxima historia

Partí de una [curiosidad deportiva](../investigacion/losabias-relato.md). En los primeros cuatro segundos, mostrale al espectador una contradicción y un detalle que la vuelva visible. Probá «¿Sabías que…?» con una cifra y una acción concreta. En el [K2](../investigacion/montana-relatos.md), una fila de huellas se detiene a diez metros de la cima. En [La cuenta de Eva](relato-deportivo.md), la calculadora da un ganador y el árbitro señala al otro.

| Tiempo orientativo | Pregunta que debe resolver el plano |
|---|---|
| 0–8 s | ¿Qué acaba de pasar? Mostrá la cifra en el objeto, el reloj, la tarjeta o la altura. |
| 8–35 s | ¿A quién le importa? Pasá del escenario deportivo a una escena de su vida. |
| 35–75 s | ¿Qué detalle se repetirá? Mostrá dos consecuencias de la misma pista. |
| 75–100 s | ¿Qué faltaba ver? Regresá al encuadre inicial y abrilo. |
| 100–120 s | ¿Por qué tomó esa decisión? Mostrá la consecuencia deportiva y después el gesto humano que cierra la historia. |

En un hecho documentado, vinculá el dato central a la crónica y distinguí las recreaciones. Evitá atribuir pensamientos a una persona por lo que viste en una animación. En una ficción, presentá al protagonista por su nombre y hacé reconocible el objeto que reaparecerá. La cámara cambia para revelar información.

## Una decisión que se pueda ver

El montaje muestra qué percibió el protagonista, qué hizo a continuación y qué consecuencia tuvo. Si la explicación depende de una palabra, mostrá el gesto al pronunciarla y dejá un instante para leer su efecto. Las historias de senderismo y alta montaña pueden usar el mismo criterio que estas dos ficciones.

| Elemento | El tercer golpe · V2 | La última curva · V1 |
|---|---|---|
| Continuidad | Nico lleva guantes rojos y Darío, azules. Vera conduce el entrenamiento. | La silueta de Lía, las ruedas y la trayectoria tienen que distinguirse del relieve. |
| Cambio de escala | Alterná el ring y el gimnasio. Acercate al hombro y a la guardia para explicar la trampa. | Pasá del paisaje andino al contacto de la rueda con el ripio y después a las pistas en la foto de la madre. |
| Sonido | El saco tiene peso y hace vibrar la cadena. Las manoplas suenan más secas. En la finta queda el roce de la ropa. | El paso de cadena marca el pedaleo. El trinquete de la rueda libre se oye al dejar de pedalear. Las pisadas del grupo reemplazan la cadencia de la subida. |
| Control decisivo | En el tercer amague se mueve el hombro, se levanta la guardia y todavía no hay impacto. | Al pasar de un plano abierto a un detalle, el sentido de marcha, la postura y el sonido tienen que coincidir. |

La estética de cómic deportivo se apoya en contornos de tinta, sombras de color y destellos breves. Reservá las flechas y los primeros planos para decisiones que se perderían al mirar en un teléfono. Compará cada gesto con el plano anterior y el siguiente sin audio. Después escuchá la narración y comprobá que se entiende sin forzar el volumen.

## Dónde se ajusta cada acción

| Motor de marcas | Momentos que unen sonido e imagen |
|---|---|
| [Boxeo](../reals/boxeo_v2/marcas.py) | En la semifinal, cada `choque` recibe una `respuesta`. Entre `gym` y `revancha`, comparar `manopla1` y `manopla2` con `amague`. En la final, la secuencia crítica va de `finta` a `guardia` y `cuerpo`. El toque en `saludo` se distingue del golpe deportivo. |
| [Ciclismo](../reals/mtb/marcas.py) | Las tres curvas cambian la perspectiva del viento. En `parada` se corta el pedaleo, en `papel` se gira la foto y en `caminar` entran pasos con distintos ritmos. El disparo en `foto` sucede después de la invitación de Lía y antes de mostrar las dos fotos. |

Cada función `anclas()` devuelve segundos de la narración. Los cuadros de contacto se calculan sobre las marcas del texto. Para cambiar una escena, editá primero su cronometraje y volvé a preparar las dos pistas desde las mismas marcas.

## Preparación del corte

1. Separá las observaciones de [las referencias](../investigacion/README.md) de las decisiones de la ficción. Conservá el guion, los textos y los tiempos de cada episodio en su propia carpeta de producción. El piloto original de 41,6 segundos conserva sus archivos.
2. Ajustá las frases y las pausas a 120 segundos. Verificá que los planos y la pista de voz cubran los mismos 3.600 cuadros a 30 fps. Si cambia una toma de voz, recalculá las marcas antes de crear imagen y efectos.
3. Tomá las marcas del motor visual para preparar la pista estéreo. El módulo [audio_deportes.py](../reals/audio_deportes.py) usa los generadores locales de [efectos.py](../reals/efectos.py), NumPy y SciPy. Cada corte usa su propia semilla para repetir la síntesis. Los efectos se conservan separados de la voz y la música hasta el [montaje](../../../reals/montaje.py).
4. Revisá los contactos en el WAV y después en el MP4, con especial atención a cambios de plano, golpes, pisadas y cambios de terreno. Los picos del WAV de efectos deben quedar en −4 dBFS. La revisión final se evalúa con todas las pistas juntas.
5. Registrá el estado de cada episodio en [pendientes](../PENDIENTES.md). La simulación y el cierre autorizado siguen el [procedimiento compartido](../../../guias/flujo.md#revisión-privada).

## Recrear solo los efectos

Desde `agentes/historias-ia/` con las [dependencias del agente](../requirements.txt) instaladas, ejecutá los comandos en una copia sin las salidas anteriores.

```powershell
python -B -m reals.audio_deportes boxeo
python -B -m reals.audio_deportes mtb
python -B -m unittest discover -s tests -p test_audio_deportes.py
```

El generador escribe `resultados/el-tercer-golpe/v02/efectos.wav` y `resultados/la-ultima-curva/v01/efectos.wav`. Cada archivo tiene dos canales PCM de 16 bits a 48 kHz y 5.760.000 muestras por canal. Para una versión nueva, agregá `--version v03` con el número libre correspondiente. El motor rechaza archivos existentes y protege la V1 de boxeo. Estos pasos son locales y funcionan sin credenciales.

## Resultados del control de efectos

| Pista independiente | Semilla | Pico | Nivel RMS | Inicio de SHA-256 |
|---|---:|---:|---:|---|
| [El tercer golpe · V2](../resultados/el-tercer-golpe/v02/efectos.wav) | 604 | −4,00 dBFS | −32,53 dBFS | `8c460725a2c2` |
| [La última curva · V1](../resultados/la-ultima-curva/v01/efectos.wav) | 739 | −4,00 dBFS | −35,28 dBFS | `2ac162cda630` |

Pasaron las siete [pruebas de sonido](../tests/test_audio_deportes.py) con los dos WAV presentes. En un equipo sin medios se omiten las dos comprobaciones que usan estos archivos. La escucha por fragmentos cubrió los bloqueos, las campanas, el amague, el saco y las manoplas, además de la cadena, las piedras, el papel y el cierre de Lía. El obturador entra a los 111,450 s, 180 ms después de que termina «Vengan todos».
