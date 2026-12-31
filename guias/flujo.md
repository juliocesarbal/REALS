# Flujo común de los agentes de video

La carpeta de cada agente reúne su método y su historial. El equipo comparte la forma de identificar un episodio, guardar sus materiales, comprobar una versión y pedir una revisión privada.

| Etapa | Qué guardar | Dónde, dentro del agente |
|---|---|---|
| Alcance | Objetivo, público, decisiones y asuntos abiertos | `README.md`, `AGENTS.md` y `PENDIENTES.md` |
| Investigación | Fuentes públicas, fecha, observaciones verificadas y límites | `investigacion/` |
| Diseño | Método, controles de calidad y criterios de aceptación propios | `guias/flujo.md` |
| Producción | Guion, lista de planos, indicaciones, parámetros y decisiones de audio | `produccion/<episodio>/` |
| Recursos | Inventario reproducible y requisitos de uso | `recursos/README.md` |
| Material local | Originales con acceso restringido, pruebas y entregas | `recursos/privados/` y `resultados/<episodio>/v01/` |
| Desarrollo, si corresponde | Código, pruebas y dependencias de ese agente | `reals/`, `tests/` y manifiesto propio |

Para un episodio nuevo elegí un nombre corto, por ejemplo `puerta-azul`. Conservá el guion en `produccion/puerta-azul/guion.md` y la primera copia de revisión en `resultados/puerta-azul/v01/revision.mp4`. Una corrección va en `v02/`. No hace falta renombrar los archivos históricos del piloto.

## Qué varía según el agente

- [Roblox IA](../agentes/roblox-ia/guias/flujo.md) usa personajes 3D, tiempos por palabra, cámaras y mezcla de diálogo.
- [Historias IA](../agentes/historias-ia/guias/flujo.md) explica una decisión deportiva con dos personajes dibujados, repeticiones y una pista visual.
- [Minecraft IA](../agentes/minecraft-ia/guias/flujo.md) anima un mundo original de bloques en WebGL y combina una narración y una segunda voz.
- [Anime Tech IA](../agentes/anime-tech-ia/guias/flujo.md) plantea una duda, explica el mecanismo con gráficos en píxeles y lo demuestra en la escena inicial.
- [ASCII IA](../agentes/ascii-ia/guias/flujo.md) convierte la energía de una pista en movimiento de glifos, con una vista del código que los genera.
- [8 bits IA](../agentes/8-bits-ia/guias/flujo.md) prevé sprites propios, paleta limitada y ampliación sin suavizado.
- [Salud IA](../agentes/salud-ia/guias/flujo.md) separa la comprobación de fuentes y privacidad de la evaluación creativa.
- [Generativo IA](../agentes/generativo-ia/guias/flujo.md) prevé instrucciones, continuidad y coste por plano.

Cada línea define sus recursos. La elección de música, voces, personajes, motor y dimensiones de un agente no se distribuye a los demás.

## Producción local por versión

Para cada piloto, dos personas del equipo de cinco estudian los originales y los comparables. Las otras tres se reparten el arte, la animación y el sonido. Registrá enlace, autor, duración disponible, momentos observados y limitaciones de cada muestra. Una portada identifica el encuadre inicial publicado. Una secuencia de vistas previas permite comparar acciones y planos. Reservá las conclusiones sobre voces y música para el audio efectivamente escuchado.

Las cuatro líneas nuevas tienen un `producir.py` que usa las tomas guardadas en el equipo. Los siguientes comandos se ejecutan desde la raíz. El primero comprueba una versión existente y el segundo presenta el plan de una versión nueva sin crear archivos.

```powershell
python -B agentes/historias-ia/producir.py 1 --comprobar
python -B agentes/minecraft-ia/producir.py 2 --plan
```

Para generar el MP4 de una versión nueva, usá el número libre y omití `--plan`. El [ejecutor común](../reals/produccion.py) llama a los pasos de la línea y termina con una simulación local. Funciona desde la carpeta del agente con `python -B producir.py 2`. Instalá las dependencias de su guía y restaurá los originales privados. Para ASCII se puede pasar `--musica` con otro WAV de veinte segundos. Sin esa opción, toma la pista de la primera versión.

Los pilotos narrados conservan el guion, las palabras con sus tiempos y los cortes de las tomas de ElevenLabs. En `montaje.json`, cada número de `bloques` indica cuántas palabras se muestran juntas. Los reencuadres permiten mover los subtítulos por intervalos. El [montaje local](../reals/montaje.py) prepara las pistas de voz, efectos mezclados con voz, mezcla musical y subtítulos. Conservá el máster de imagen. Si cambiás el relato, adaptá primero las escenas, las tomas de voz y sus marcas. Repetir el render usa el mismo guion y evita gastar créditos.

## Revisión privada

Guardar un MP4 en `resultados/` no envía nada. Cuando la revisión esté autorizada y supere los controles de su agente, marcarla como `FINALIZADA` mediante `finalizar` inicia el envío automático. [El módulo común de Telegram](../envios/telegram/README.md) entrega la revisión al titular y copia el mensaje al segundo chat. Julio decide y el invitado puede opinar por separado.

Para [corregir por Telegram](correcciones.md) una versión asociada a un motor, el titular responde al video en el chat privado. Cuando se resuelven las dudas se prepara una versión nueva. El motor genera y valida los archivos y el asistente conecta el resultado con `finalizar` una sola vez. Se mantienen las versiones y decisiones anteriores.

Para comprobar el flujo desde la raíz sin usar la red, usá `--simular`. Este ejemplo necesita la copia local del piloto y no vuelve a enviar la V4.

```powershell
python -m envios.telegram finalizar roblox-ia agentes/roblox-ia/resultados/La-ultima-letra-V4-Numbers.mp4 --titulo "La última letra · V4" --simular
```

Para conectar otro agente, consultá la [llamada desde Python](../reals/README.md#integración-desde-python). El receptor de botones se ejecuta desde la raíz con `python -m envios.telegram atender`.

El bot identifica la revisión por la huella del archivo. Si una entrega queda sin confirmar, [comprobá su estado](bot.md) antes de repetirla. Una decisión privada no activa publicaciones en redes. Los despliegues y la programación nocturna siguen aplazados.

[Cómo añadir una línea](repositorio.md) · [Inicio](../README.md)
