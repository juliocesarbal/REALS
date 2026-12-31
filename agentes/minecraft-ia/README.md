# Minecraft IA · Aventuras de bloques

[Ver V1](resultados/el-ultimo-farol/v01/revision.mp4) · [Revisar fotogramas](resultados/el-ultimo-farol/v01/revision.jpg) · [Generar otra versión](../../guias/flujo.md#producción-local-por-versión)

Desde esta carpeta, `python -B producir.py 1 --comprobar` verifica la V1 sin enviarla. Para reconstruir el episodio tras editarlo, consultá los pasos con `python -B producir.py 2 --plan` y usá `python -B producir.py 2` si esa versión sigue libre. [El programa](producir.py) reutiliza las voces y la música locales. Si cambiaste el texto, actualizá antes las tomas de voz y los tiempos.

[Inicio de REALS](../../README.md) · [Guía de producción](guias/flujo.md) · [Reglas](AGENTS.md) · [Pendientes](PENDIENTES.md)

**[El último farol](produccion/el-ultimo-farol/guion.md)** abre la serie. Cada noche, un zorro vuelve al mismo puente. Cuando las tablas empiezan a caer, Nara corre a buscarlo y el zorro le roba el único farol que lleva. ¿Para qué necesita luz al borde del precipicio?

El piloto usa un mundo 3D de vóxeles y personajes originales. Está pensado para quien disfruta de una aventura corta en el teléfono. La primera revisión busca comprobar si se entiende por qué el zorro se queda en peligro y si la última escena cambia la lectura del robo.

| Material | Dónde encontrarlo |
|---|---|
| Estudio de la referencia y otras piezas | [Reels de partida](investigacion/README.md) · [Comparaciones](investigacion/comparables.md) |
| Guion, marcas y versiones | [Producción](produccion/README.md) |
| Herramientas y material local | [Inventario](recursos/README.md) · [Resultados](resultados/README.md) |
| Motor del piloto | [Render de imagen](reals/render.py) · [Efectos](reals/efectos.py) · [Montaje común](guias/flujo.md#reconstruir-el-piloto) |

La referencia a Minecraft describe la estética. El corto usa una escena construida para REALS. La [revisión privada](../../guias/bot.md) se mantiene separada de cualquier publicación.
