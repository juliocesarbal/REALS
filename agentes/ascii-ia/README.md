# ASCII IA · Aperturas musicales en ASCII

[Elegir música y escuchar las pruebas](../../guias/musica.md) · Las aperturas aceptan MP3 con `--pista`. Se verificaron *Nanana* y *Dare* con los 3.600 cuadros del tren y *Tokyo Drift X Gypsy Woman* con el corte de 20 s. La música es la pista principal y se recalcula el pulso antes de animar.

[Reproducir en el visor](../../guias/revision.html#el-tren-de-la-lluvia) · [Cómo editar desde Telegram](../../guias/correcciones.md) · [Controles del diseño](guias/retoques.md)

Dos pasajeros siguen a un pez dorado en un tren nocturno. Los 36 planos combinan dibujo original, lluvia de caracteres y una consola con código del motor. La intensidad y los cortes responden al arreglo de la grabación.

| Revisión de dos minutos | Archivos locales | Montaje |
|---|---|---|
| [El tren de la lluvia · V1](resultados/el-tren-de-la-lluvia/v01/revision.mp4) | [Copia móvil](resultados/el-tren-de-la-lluvia/v01/telegram.mp4) · [MP3](resultados/el-tren-de-la-lluvia/v01/el-tren-de-la-lluvia.mp3) | [Guion](produccion/el-tren-de-la-lluvia/guion.md) · [Guía](guias/opening.md) |

[Planos de Lartechol](investigacion/lartechol-planos.md) · [Canciones y grabaciones](investigacion/lartechol-musica.md) · [Aperturas de anime](investigacion/aperturas.md) · [Lenguaje visual](investigacion/lenguaje-anime.md)

### Producción local

Desde esta carpeta, [producir.py](producir.py) reutiliza los recursos de la edición elegida. Las órdenes siguientes verifican las copias existentes y muestran el plan para la siguiente versión. Al quitar `--plan` se genera una versión en una carpeta libre. La última operación es una simulación de Telegram.

```powershell
python -B producir.py 1 --episodio tren --comprobar
python -B producir.py 2 --episodio tren --plan
```

### Piloto corto conservado

Para comprobarlo usá `python -B producir.py 1 --episodio piloto --comprobar`. [Ver el piloto](resultados/flor-de-senal/v01/revision.mp4).

[**Flor de señal · V1**](produccion/flor-de-senal/guion.md) abre con un tocadiscos de caracteres. Los surcos se transforman en pétalos y vuelven a cerrar el disco. En los veinte segundos del bucle, la música mueve las formas y los destellos. El editor inferior deja ver cómo se construye la imagen.

El piloto se pensó para ver en un teléfono. Al revisarlo, buscá si se reconoce el vinilo en el primer segundo, si la flor se abre a tiempo con los acentos y si el último giro invita a volver a empezar.

| Para trabajar | Dónde |
|---|---|
| Entender el formato | [Fuentes de Julio](investigacion/README.md) · [Otras referencias](investigacion/comparables.md) |
| Volver a producir | [Guía de trabajo](guias/flujo.md) · [Producción](produccion/README.md) · [Recursos](recursos/README.md) |
| Revisar la versión | [Resultados locales](resultados/README.md) · [Pendientes](PENDIENTES.md) |
| Coordinar | [Reglas de ASCII IA](AGENTS.md) · [Flujo común](../../guias/flujo.md) · [Inicio](../../README.md) |
