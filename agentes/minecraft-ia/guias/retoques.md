# Retoques de El último farol

Para pedir un cambio, el titular puede responder al video en su chat privado. Indicá el objeto, el cambio y la parte del episodio. Sin un final explícito, una referencia a un instante de la imagen sirve para elegir el plano que estaba en pantalla. La opción de corregir un solo cuadro permite más precisión. [Procedimiento común de correcciones](../../../guias/correcciones.md).

## Ejemplos para la versión de dos minutos

- «Del segundo 8 al 12, dejá el pelo de Nara verde y la bufanda azul».
- «En el plano de 00:37, que la luz del farol sea turquesa».
- «Desde 01:06 hasta 01:12, hacé más fuerte la lluvia».
- «En 01:21, cambiá el pelaje de la cría a blanco».
- «De 01:20 a 01:24, devolvé el color original a la cría».

Los retoques se aplican al modelo y a la iluminación antes de renderizar. Los cambios del mismo tipo se evalúan en orden. Dentro de cada intervalo prevalece el último. Al salir del intervalo sigue vigente el cambio anterior que aún corresponda. Elegir `original` restaura el material de partida durante ese tramo.

| Objetivo en el motor | Qué cambia |
|---|---|
| `nara.pelo` | Cabello y cejas de Nara. Los vecinos conservan sus colores. |
| `nara.abrigo` | Cuerpo, mangas y ribetes del abrigo. |
| `nara.bufanda` | Cuello y extremo móvil de la bufanda. |
| `zorro.pelaje` | Pelo naranja del zorro adulto. Conserva el hocico claro y la punta blanca de la cola. |
| `cria.pelaje` | Pelo de la cría, independientemente del hermano. |
| `farol.luz` | Vidrio luminoso, halo y luz de los faroles portátiles de la aldea, el sendero y el rescate. La estrella conserva el dorado. |
| `lluvia.intensidad` | Lluvia visible en aldea y puente, allí donde ya estaba prevista. El bosque y los efectos de sonido se mantienen. |

Para pelo, ropa y pelaje, los valores internos son `original`, `negro`, `blanco`, `rubio`, `castano`, `rojo`, `naranja`, `amarillo`, `verde`, `turquesa`, `azul`, `violeta` y `rosa`. El farol admite los mismos colores salvo negro, rubio y castaño. La lluvia admite `original`, `ninguna`, `suave` y `fuerte`.

## Alcance y verificación local

El [adaptador](../reals/retoques.py) calcula los cortes de los 20 planos del piloto V1 y de los 66 planos de la V2. Estos siete retoques de materiales y clima corresponden a la V2. El piloto conserva los controles comunes de edición. Las versiones que parten de V2 siguen usando sus marcas de tiempo.

La [puesta en escena](../reals/farol_v2/escena.mjs) recibe intervalos desde el cuadro inicial hasta el final excluido, a 30 cuadros por segundo. Una selección de 1 ms designa únicamente el cuadro que contiene ese instante. Una corrección prepara la pista muda en la carpeta de una versión nueva. El montaje común incorpora voz, música y subtítulos. Se conservan los videos anteriores.

Desde la carpeta del agente se puede ejecutar `python -B -m unittest discover -s tests -p test_retoques.py` sin entregas. Para una revisión visual conviene comparar el cuadro anterior al inicio, la parte corregida y el primer cuadro posterior. Revisá la lectura de la estrella, los tonos de la cara y la separación entre los dos zorros antes del [cierre privado](../../../guias/bot.md).
