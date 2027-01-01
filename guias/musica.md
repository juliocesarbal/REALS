# Música para las revisiones privadas

[Comparar las dos mezclas de boxeo](revision.html#el-tercer-golpe) · [Cómo editar desde Telegram](correcciones.md) · [Producción](flujo.md)

**Nivel de los fondos nuevos.** La música bajo una locución queda al 80 % de la amplitud anterior, equivalente a −1,94 dB. Se aplica una sola vez después de normalizar cada canción. No cambies el volumen de la voz ni vuelvas a aplicar el descuento en las fichas. Una canción distinta puede percibirse de forma diferente aunque tenga la misma energía media.

**Minecraft IA.** [La serie y Farol](../agentes/minecraft-ia/guias/lotes.md#música-y-archivos-finales) vuelven a usar *Numbers* instrumental de TEMPOREX, copia privada aportada por Julio. La prueba de *Still D.R.E.* se conserva como comparación. Para [música propia registrada](../agentes/minecraft-ia/recursos/README.md#fondos-de-la-serie) de ElevenLabs o Sound, una mezcla final con música sirve para las cuatro redes según el criterio editorial de la serie.

## Cómo suena cada combinación

La primera fila es la versión enviada. Las tres siguientes documentan pruebas locales de mezcla. Conservan la imagen, las voces, los efectos, los subtítulos y los dos minutos del original. Los videos anteriores permanecen intactos.

En la [sala de revisión](revision.html), abrí un episodio y elegí un momento clave. En boxeo alterná entre «V3 · Family Affair» y «V2 · Victory». Para los otros tres relatos, elegí «Prueba local» y «Mezcla enviada». La reproducción sigue en el mismo instante. Con la tecla M podés aislar las voces y los efectos. El archivo M4A incluye la mezcla completa de prueba. El MP3 de cada versión enviada contiene el corte de la canción.

| Episodio | Música | Ver o escuchar | Mezcla completa |
|---|---|---|---|
| [El tercer golpe](../agentes/historias-ia/produccion/el-tercer-golpe/musica.json) | Family Affair (Radio Edit) | [V3 · Telegram](../agentes/historias-ia/resultados/el-tercer-golpe/v03/telegram.mp4) | −14,5 LUFS · −1,7 dBTP |
| [La última curva](../agentes/historias-ia/produccion/la-ultima-curva/musica.json) | We Can Make the World Stop | [MTB](../agentes/historias-ia/resultados/la-ultima-curva/control/prueba-musica/previa.mp4) · [Audio](../agentes/historias-ia/resultados/la-ultima-curva/control/prueba-musica/previa.m4a) | −14,5 LUFS · −3,4 dBTP |
| [El último farol](../agentes/minecraft-ia/produccion/el-ultimo-farol/musica.json) | Still D.R.E. (Instrumental) | [Minecraft](../agentes/minecraft-ia/resultados/el-ultimo-farol/control/prueba-musica/previa.mp4) · [Audio](../agentes/minecraft-ia/resultados/el-ultimo-farol/control/prueba-musica/previa.m4a) | −14,3 LUFS · −2,2 dBTP |
| [¿Dónde quedó mi dibujo?](../agentes/anime-tech-ia/produccion/donde-quedo-mi-dibujo/musica.json) | Messages from the Stars | [Anime Tech](../agentes/anime-tech-ia/resultados/donde-quedo-mi-dibujo/control/prueba-musica/previa.mp4) · [Audio](../agentes/anime-tech-ia/resultados/donde-quedo-mi-dibujo/control/prueba-musica/previa.m4a) | −14,4 LUFS · −2,7 dBTP |

En [Roblox](../agentes/roblox-ia/produccion/musica/README.md) sigue elegida *Numbers*. El editor aplica el nuevo nivel y admite las otras canciones. En [ASCII](../agentes/ascii-ia/README.md) la música es protagonista. Al elegir otra pista, el motor vuelve a analizar los acentos y ajusta los cortes antes de animar. Se comprobó con *Nanana* y *Dare* en el tren y con el corte de 20 s de *Tokyo Drift X Gypsy Woman* para el piloto.

## Catálogo local de Julio

En la PC hay doce MP3 en `musica/` y once contenidos distintos. Las dos copias de *Tokyo Drift X Gypsy Woman* tienen la misma huella. A las nueve pistas de la tabla se suman dos versiones de *Numbers*. La [transferencia privada al VPS](../agentes/minecraft-ia/ops/README.md#transferir-la-música-desde-la-pc) reconoce el instrumental de Farol (3:05) por su huella y lo separa de la otra versión (2:06). Los MP3 quedan fuera de Git.

El [instalador local](../reals/biblioteca.py) conserva los originales y prepara las copias en `recursos/privados/musica/` de cada agente. Estos archivos son aportes de Julio para trabajar en el proyecto. La etiqueta «Audio original» de un Reel no identifica ninguna de estas grabaciones.

| Nombre para `--pista` | Duración aproximada | Cuándo probarla |
|---|---:|---|
| `family-affair-radio` | 4:05 | Boxeo con pausas entre las frases. La entrada de la V3 es 0,240 s. |
| `family-affair-instrumental` | 4:31 | Una discusión o una secuencia con dos voces. |
| `dare` | 4:05 | Un montaje de comedia o una apertura ASCII. |
| `messages-from-the-stars` | 7:41 | Tecnología y exploración. En el aula, la percusión entra desde el segundo 2 del MP3. |
| `nanana` | 2:44 | Movimiento continuo, bici o animación de glifos. |
| `still-dre-instrumental` | 4:28 | Aventuras con diálogo o una explicación técnica. |
| `still-dre` | 4:31 | Montajes con poca narración. |
| `we-can-make-the-world-stop` | 5:25 | Planos abiertos de montaña, cambios de ritmo y vuelta al grupo. |
| `tokyo-drift-gypsy-woman` | 1:17 | Pilotos cortos y transiciones. No cubre 120 s. |

## Preparar una nueva versión

Desde la raíz, el primer comando lista los MP3 y el segundo verifica o instala los que faltan. Si agregás un archivo distinto con el mismo título, el identificador nuevo incorpora parte de la huella. Se rechazan enlaces y copias que hayan cambiado.

```powershell
python -B -m reals.biblioteca
python -B -m reals.biblioteca --instalar
```

Los ejemplos siguientes muestran planes. Para generar una versión local, elegí un número libre y omití `--plan`. El último paso es una simulación de envío. Para usar la canción anterior de la receta conservando el nuevo nivel, pasá `--pista original`. La opción `--inicio-musica` toma segundos del MP3 seleccionado.

```powershell
python -B agentes/historias-ia/producir.py 4 --episodio boxeo --solo-fondo --pista family-affair-instrumental --plan
python -B agentes/historias-ia/producir.py 2 --episodio mtb --solo-fondo --plan
python -B agentes/minecraft-ia/producir.py 4 --episodio farol --solo-fondo --pista still-dre-instrumental --plan
python -B agentes/anime-tech-ia/producir.py 3 --episodio ram --solo-fondo --pista messages-from-the-stars --inicio-musica 2 --plan
python -B agentes/ascii-ia/producir.py 2 --episodio tren --pista nanana --plan
```

**Qué conserva el cambio de fondo.** En los cuatro relatos largos, `--solo-fondo` usa la edición de imagen de la receta. Verifica el registro de exportación, los dos flujos de video, la voz, la base, los efectos y los subtítulos. Codifica el AAC una vez y lo copia al MP4 de Telegram. Una edición posterior con otros cambios visuales requiere sus propias fuentes. En ASCII la imagen depende de la canción y se vuelve a dibujar.

**Qué conserva Telegram.** Las tarjetas previas siguen vinculadas a sus archivos. Para retocar *Family Affair*, respondé a la V3 de boxeo. La V2 mantiene su guitarra y su mezcla. Las peticiones de volumen se calculan sobre la edición respondida. La selección de una canción por alias se hace en producción local. El registro del bot admite únicamente las versiones verificadas.
