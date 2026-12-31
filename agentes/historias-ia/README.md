# Historias IA · Boxeo, ciclismo, senderismo y alta montaña

[Reproducir en el visor](../../guias/revision.html#el-tercer-golpe) · [Cómo editar desde Telegram](../../guias/correcciones.md) · [Controles del diseño](guias/retoques.md)

En la revancha de Nico, una manopla y un movimiento de hombro explican la finta. Lía intenta repetir una foto en las faldas del Huayna Potosí. Ambas historias usan personajes de ficción, viñetas animadas y efectos sincronizados con la voz.

**Nuevas historias.** La [lectura del Reel de Douglas](investigacion/losabias-relato.md) muestra cómo una cifra, una casa y un objeto vacío plantean la pregunta inicial. [La cuenta de Eva](guias/relato-deportivo.md) lleva esa idea a una decisión dividida. [Los últimos diez metros](investigacion/montana-relatos.md) la traslada al K2 e incluye otras historias del Everest, Chacaltaya y el puente Q’eswachaka.

| Revisión de dos minutos | Archivos locales | Montaje |
|---|---|---|
| [El tercer golpe · V3 · Family Affair](resultados/el-tercer-golpe/v03/revision.mp4) | [Copia móvil](resultados/el-tercer-golpe/v03/telegram.mp4) · [MP3](resultados/el-tercer-golpe/v03/el-tercer-golpe.mp3) · [Sin música](resultados/el-tercer-golpe/v03/sin-musica.mp4) | [Guion de V2](produccion/el-tercer-golpe/v02/guion.md) · [Mezcla](produccion/el-tercer-golpe/musica.json) |
| [El tercer golpe · V2](resultados/el-tercer-golpe/v02/revision.mp4) | [Copia móvil](resultados/el-tercer-golpe/v02/telegram.mp4) · [MP3](resultados/el-tercer-golpe/v02/el-tercer-golpe.mp3) · [Sin música](resultados/el-tercer-golpe/v02/sin-musica.mp4) | [Guion](produccion/el-tercer-golpe/v02/guion.md) · [Guía](guias/deportes.md) |
| [La última curva · V1](resultados/la-ultima-curva/v01/revision.mp4) | [Copia móvil](resultados/la-ultima-curva/v01/telegram.mp4) · [MP3](resultados/la-ultima-curva/v01/la-ultima-curva.mp3) · [Sin música](resultados/la-ultima-curva/v01/sin-musica.mp4) | [Guion](produccion/la-ultima-curva/guion.md) · [Guía](guias/deportes.md) |

[Ocho reels de Losabias](investigacion/losabias-planos.md) · [Atribución musical](investigacion/losabias-musica.md) · [36 ejemplos deportivos](investigacion/deportes-ia.md) · [Milluni y Zongo](investigacion/mtb-huayna.md)

### Producción local

Desde esta carpeta, [producir.py](producir.py) reutiliza los recursos de la edición elegida. Las órdenes siguientes verifican las copias existentes y muestran el plan para la siguiente versión. Al quitar `--plan` se genera una versión en una carpeta libre. La última operación es una simulación de Telegram.

Usá [la biblioteca de canciones](../../guias/musica.md) con `--pista`. `--solo-fondo` conserva la imagen y las tomas originales. En la V3, *Family Affair (Radio Edit)* arranca a los 0,240 s del archivo. Suena al 80 % del nivel de referencia y deja libres los dos amagues.

```powershell
python -B producir.py 3 --episodio boxeo --comprobar
python -B producir.py 4 --episodio boxeo --solo-fondo --pista family-affair-instrumental --plan
python -B producir.py 1 --episodio mtb --comprobar
python -B producir.py 2 --episodio mtb --plan
```

### Piloto corto conservado

Para comprobarlo usá `python -B producir.py 1 --episodio piloto --comprobar`. [Ver el piloto](resultados/el-tercer-golpe/v01/revision.mp4).

**[El tercer golpe](produccion/el-tercer-golpe/guion.md)** cuenta cómo Nico consigue que Darío bloquee un golpe imaginario. El relato pone a prueba una idea sencilla. Si el público reconoce el movimiento del hombro al tercer intento, puede anticipar la trampa antes de que la cuente el narrador.

El piloto usa dos personajes originales de cómic deportivo, un ring con tribunas, cambios de encuadre y sonido sincronizado. Está pensado para verse en el teléfono, incluso con el volumen bajo.

| Para revisar | Documentos |
|---|---|
| Guion y criterios de continuidad | [Producción](produccion/README.md) · [Flujo de trabajo](guias/flujo.md) |
| Evidencia del formato | [Reels aportados](investigacion/README.md) · [Comparación y fundamento de la finta](investigacion/comparables.md) |
| Reproducción local | [Recursos](recursos/README.md) · [Resultados](resultados/README.md) |
| Estado y decisiones | [Pendientes](PENDIENTES.md) · [Reglas](AGENTS.md) |

[Volver a REALS](../../README.md)
