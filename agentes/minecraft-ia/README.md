# Minecraft IA · Serie de aventuras de bloques

**[Cómo se crea un reel](guias/lotes.md)** · [Preparar el VPS](ops/README.md) · [Perfil de límites](ops/serie.json) · [Pendientes](PENDIENTES.md)

Un solo reel vertical de 120 s en producción. El gancho ocurre dentro de los primeros tres segundos. Se entrega únicamente la copia de revisión en Telegram. Con tres revisiones abiertas el productor espera. **En espera** mantiene su lugar. Aprobar o denegar libera uno.

## Empezar sin producir

La [integración opcional con Postiz](../../envios/postiz/README.md) presenta en Telegram los tres textos escritos por el guionista y los canales verificados. Con la integración activa, aprobar una tarjeta que anuncie la publicación envía el máster con música a Instagram, la página de Facebook y YouTube.

Desde esta carpeta, con las [dependencias](ops/README.md) instaladas, estas consultas no generan contenido ni envían mensajes.

```sh
python -B orquestar.py --plan
python -B orquestar.py --simular
python -B orquestar.py --estado
```

**Dirección creativa.** [184 fichas](investigacion/roblox/fichas/README.md) → [técnicas y pruebas por historia](investigacion/metodo/README.md) → [encargo breve](produccion/lotes/prompt.md) → [orquestador](orquestar.py). El reparto cambia con cada historia. El equipo rota el mundo, la mecánica, el conflicto, el inicio y la forma de resolverlo. También puede explorar [dos formas de suspenso](investigacion/suspenso.md).

**[Música y entregables](guias/lotes.md#música-y-archivos-finales).** *Numbers* instrumental, la copia privada de Farol, es el fondo habitual. Para música propia registrada de ElevenLabs o Sound se conserva una sola mezcla final con música.

## Referencias de producción

| Episodio | Qué estudiar | Archivos locales |
|---|---|---|
| [El cielo a sus pies · Año Nuevo 2027](produccion/el-cielo-a-sus-pies/v01/guion.md) | La perspectiva del gigante y el reflejo que hace posible su deseo. [Estudio](investigacion/ano-nuevo-2027.md) | [Reel](resultados/el-cielo-a-sus-pies/v01/revision.mp4) · [Móvil](resultados/el-cielo-a-sus-pies/v01/telegram.mp4) |
| [El último farol](produccion/el-ultimo-farol/v02/guion.md) | La marca que permite seguir el objeto durante el rescate. [Montaje](guias/aventura-v2.md) | [V3](resultados/el-ultimo-farol/v03/revision.mp4) · [Visor](../../guias/revision.html#el-ultimo-farol) |

Los medios y perfiles privados quedan fuera del clon. Para verificar una copia existente usá `python -B producir.py 1 --episodio cielo --comprobar` o `python -B producir.py 3 --episodio farol --comprobar`.

[Reglas](AGENTS.md) · [Investigación](investigacion/README.md) · [Ediciones](produccion/README.md) · [Resultados](resultados/README.md) · [Retoques históricos](guias/retoques.md) · [REALS](../../README.md)
