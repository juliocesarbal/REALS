# Minecraft IA · Aventuras de bloques

[Producción por turnos en el VPS](guias/lotes.md) · [184 referencias importadas de Roblox](investigacion/roblox/fichas/README.md) · [Prompt editorial](produccion/lotes/prompt.md)

**El cielo a sus pies · Año Nuevo 2027** · [Reel de dos minutos](resultados/el-cielo-a-sus-pies/v01/revision.mp4) · [Copia móvil](resultados/el-cielo-a-sus-pies/v01/telegram.mp4) · [Sin música](resultados/el-cielo-a-sus-pies/v01/sin-musica.mp4)

El guardián de la plaza lleva cien años oyendo los fuegos artificiales sin poder verlos. Esta vez Lía le promete que a medianoche va a ver los colores. La V1 queda en revisión local.

[Saludo de diez segundos](resultados/el-cielo-a-sus-pies/v01/historia-2027.mp4) · [Portada para redes](resultados/el-cielo-a-sus-pies/v01/portada-2027.jpg) · [Fotograma del cierre](resultados/el-cielo-a-sus-pies/v01/portada.jpg) · [Guion y texto para acompañar el reel](produccion/el-cielo-a-sus-pies/v01/guion.md) · [Referencias](investigacion/ano-nuevo-2027.md)

**El último farol** · [TikTok · final.mp4](resultados/el-ultimo-farol/final.mp4) · [Otras tres plataformas · final_musica.mp4](resultados/el-ultimo-farol/final_musica.mp4)

Ambos videos mantienen las voces, los efectos y los subtítulos. El segundo incluye *Numbers* con el volumen un 20 % más bajo que en la V2. La [prueba local con otra canción](../../guias/musica.md) sigue disponible por separado.

[Reproducir en el visor](../../guias/revision.html#el-ultimo-farol) · [Cómo editar desde Telegram](../../guias/correcciones.md) · [Controles del diseño](guias/retoques.md)

Nara persigue al ladrón de los faroles y descubre por qué hay una luz en cada curva. La estrella del vidrio permite reconocer el mismo farol antes y después del rescate. Esta edición conserva la estética 3D de bloques del piloto.

| Revisión de dos minutos | Archivos locales | Montaje |
|---|---|---|
| [El último farol · V3](resultados/el-ultimo-farol/v03/revision.mp4) | [Copia móvil](resultados/el-ultimo-farol/v03/telegram.mp4) · [MP3](resultados/el-ultimo-farol/v03/el-ultimo-farol.mp3) · [Sin música](resultados/el-ultimo-farol/v03/sin-musica.mp4) | [Guion de V2](produccion/el-ultimo-farol/v02/guion.md) · [Mezcla de V3](PENDIENTES.md) |
| [El último farol · V2](resultados/el-ultimo-farol/v02/revision.mp4) | [Copia móvil](resultados/el-ultimo-farol/v02/telegram.mp4) · [MP3](resultados/el-ultimo-farol/v02/el-ultimo-farol.mp3) · [Sin música](resultados/el-ultimo-farol/v02/sin-musica.mp4) | [Guion](produccion/el-ultimo-farol/v02/guion.md) · [Guía](guias/aventura-v2.md) |

[Planos de FinyWAR](investigacion/finywar-planos.md) · [Créditos de seis reels y 39 Shorts](investigacion/finywar-musica.md) · [Cámaras](investigacion/planos-largos.md) · [Alternativas orquestales](investigacion/musica-aventura.md)

### Producción local

Desde esta carpeta, [producir.py](producir.py) reutiliza los recursos de la edición elegida. Las órdenes siguientes verifican las copias existentes y muestran el plan para la siguiente versión. Al quitar `--plan` se genera una versión en una carpeta libre. La última operación es una simulación de Telegram.

```powershell
python -B producir.py 1 --episodio cielo --comprobar
python -B producir.py 2 --episodio cielo --plan
python -B producir.py 3 --episodio farol --comprobar
python -B producir.py 4 --episodio farol --solo-fondo --pista original --plan
```

### Piloto corto conservado

Para comprobarlo usá `python -B producir.py 1 --episodio piloto --comprobar`. [Ver el piloto](resultados/el-ultimo-farol/v01/revision.mp4).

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
