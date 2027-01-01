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
- [Historias IA](../agentes/historias-ia/guias/flujo.md) combina boxeo y MTB con repeticiones y una pista visual que cobra sentido al final.
- [Minecraft IA](../agentes/minecraft-ia/guias/flujo.md) anima un mundo original de bloques en WebGL. La serie usa una voz narrativa y las ediciones especiales admiten diálogos.
- [Anime Tech IA](../agentes/anime-tech-ia/guias/flujo.md) plantea una duda, explica el mecanismo con gráficos en píxeles y lo demuestra en la escena inicial.
- [ASCII IA](../agentes/ascii-ia/guias/flujo.md) convierte la energía de una pista en movimiento de glifos, con una vista del código que los genera.
- [8 bits IA](../agentes/8-bits-ia/guias/flujo.md) prevé sprites propios, paleta limitada y ampliación sin suavizado.
- [Salud IA](../agentes/salud-ia/guias/flujo.md) separa la comprobación de fuentes y privacidad de la evaluación creativa.
- [Generativo IA](../agentes/generativo-ia/guias/flujo.md) prevé instrucciones, continuidad y coste por plano.

Cada línea define su reparto, motor, dimensiones y selección musical. Las cinco series activas comparten la [biblioteca de Julio](musica.md). Las nuevas mezclas de fondo aplican una vez el 80 % del nivel anterior. Para cambiar solo la música en un episodio narrado de dos minutos, usá `--solo-fondo`. La música principal de ASCII mueve los cuadros y requiere renderizar la imagen con el nuevo pulso.

## Producción local por versión

Para estudiar cada formato, dos personas del equipo de cinco estudian los originales y los comparables. Las otras tres se reparten el arte, la animación y el sonido. Registrá enlace, autor, duración disponible, momentos observados y limitaciones de cada muestra. Una portada identifica el encuadre inicial publicado. Una secuencia de vistas previas permite comparar acciones y planos. Reservá las conclusiones sobre voces y música para el audio efectivamente escuchado.

Las cuatro líneas nuevas tienen un `producir.py` que usa las tomas guardadas en el equipo. Los siguientes comandos se ejecutan desde la raíz. El primero comprueba una versión existente y el segundo presenta el plan de una versión nueva sin crear archivos.

```powershell
python -B agentes/historias-ia/producir.py 1 --episodio mtb --comprobar
python -B agentes/minecraft-ia/producir.py 4 --episodio farol --plan
```

Para generar el MP4 de una versión nueva, usá el número libre y omití `--plan`. El [ejecutor común](../reals/produccion.py) llama a los pasos de la línea y termina con una simulación local. Desde la carpeta de Minecraft IA se puede comprobar una copia con `python -B producir.py 2 --episodio farol --comprobar`. Instalá las dependencias de cada guía y restaurá los originales privados. Los selectores actuales son `boxeo`, `mtb`, `farol`, `ram` y `tren`. Con `--episodio piloto` se conserva el montaje corto de cada agente. En ASCII se admite `--musica` con un WAV de 120 segundos para el tren o de 20 segundos para el piloto. Los cinco montajes largos se pueden comparar en la [sala de revisión](revision.html).

Los episodios narrados conservan el guion, las palabras con sus tiempos y los cortes de las tomas de ElevenLabs. En `montaje.json`, cada número de `bloques` indica cuántas palabras se muestran juntas. Los reencuadres permiten mover los subtítulos por intervalos. El [montaje local](../reals/montaje.py) prepara las pistas de voz, efectos mezclados con voz, mezcla musical y subtítulos. Conservá el máster de imagen. Si cambiás el relato, adaptá primero las escenas, las tomas de voz y sus marcas. Repetir el render usa el mismo guion y evita gastar créditos.

## Revisión privada

**La selección final queda en `resultados/<episodio>/`**, junto a `v01/`, `v02/` y las demás versiones.

Con [música propia registrada](../agentes/minecraft-ia/recursos/README.md#fondos-de-la-serie), la serie de Minecraft IA conserva solo **`final.mp4`** con la mezcla completa para las cuatro plataformas. Los dos registros de exportación, máster y móvil, deben indicar `musica_original` y coincidir con sus archivos.

En el resto de las mezclas se mantienen las dos opciones.

- Para TikTok usá **`final.mp4`**. Conserva la imagen, los subtítulos, las voces y los efectos. La música se puede agregar en la aplicación. En una pieza exclusivamente instrumental queda solo la imagen.
- Para las otras tres plataformas usá **`final_musica.mp4`**. Contiene la mezcla completa del máster de la misma versión.

Al confirmar una entrega o registrar una decisión del titular, el [módulo de envío](../envios/telegram/finales.py) selecciona la última versión aprobada. Si todavía no hay una, elige la entrega confirmada más reciente que siga pendiente o en espera. Si se deniegan todas, retira únicamente las copias de referencia. Las pruebas locales, las simulaciones y las opiniones del invitado no cambian la selección.

Las fuentes y huellas de la selección quedan en `control/final.json`. Si falta una base limpia requerida, falla una verificación o alguien editó un archivo final a mano, se conservan los videos anteriores y el receptor muestra un aviso. Cada versión conserva sus propios archivos.

Guardar un MP4 en `resultados/` no envía nada. Cuando la revisión esté autorizada y supere los controles de su agente, marcarla como `FINALIZADA` mediante `finalizar` inicia el envío automático. [El módulo común de Telegram](../envios/telegram/README.md) entrega la revisión al titular y copia el mensaje al segundo chat. Julio decide y el invitado puede opinar por separado.

Para [corregir por Telegram](correcciones.md) una versión asociada a un motor, el titular toca **↩️ Responder** o responde al video en su chat privado. El catálogo, los cortes y las voces corresponden a la edición de origen de esa tarjeta. Cuando se resuelven las dudas se prepara una versión nueva. El motor genera y valida los archivos y el asistente conecta el resultado con `finalizar` una sola vez. Se mantienen las versiones y decisiones anteriores.

Para comprobar el flujo desde la raíz sin usar la red, usá `--simular`. Este ejemplo necesita la copia local del piloto y no vuelve a enviar la V4.

```powershell
python -m envios.telegram finalizar roblox-ia agentes/roblox-ia/resultados/La-ultima-letra-V4-Numbers.mp4 --titulo "La última letra · V4" --simular
```

Para conectar otro agente, consultá la [llamada desde Python](../reals/README.md#integración-desde-python). El receptor de botones se ejecuta desde la raíz con `python -m envios.telegram atender`.

El bot identifica la revisión por la huella del archivo. Si una entrega queda sin confirmar, [comprobá su estado](bot.md) antes de repetirla. Solo las tarjetas de Minecraft IA con destinos y aviso explícito de [Postiz](../envios/postiz/README.md) permiten publicar al aprobar. Los despliegues y la programación nocturna siguen aplazados.

[Cómo añadir una línea](repositorio.md) · [Inicio](../README.md)
