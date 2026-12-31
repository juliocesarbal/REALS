# Anime Tech IA · Tecnología en 3D pixelado

[Elegir música y escuchar las pruebas](../../guias/musica.md) · La próxima producción del aula usa *Messages from the Stars* desde el segundo 2. La prueba mantuvo la voz de las presentadoras y el maullido. La V2 conserva el chiptune.

[Reproducir en el visor](../../guias/revision.html#donde-quedo-mi-dibujo) · [Cómo editar desde Telegram](../../guias/correcciones.md) · [Controles del diseño](guias/retoques.md)

[Cinco presentadoras originales](produccion/reparto.md) entran en la computadora para averiguar por qué desaparecieron los bigotes de Michi. Cambios de cámara, modelos de vóxeles y una comparación antes y después de apagar la compu muestran qué se guarda.

| Revisión de dos minutos | Archivos locales | Montaje |
|---|---|---|
| [¿Dónde quedó mi dibujo? · V2](resultados/donde-quedo-mi-dibujo/v02/revision.mp4) | [Copia móvil](resultados/donde-quedo-mi-dibujo/v02/telegram.mp4) · [MP3](resultados/donde-quedo-mi-dibujo/v02/donde-quedo-mi-dibujo.mp3) · [Sin música](resultados/donde-quedo-mi-dibujo/v02/sin-musica.mp4) | [Guion](produccion/donde-quedo-mi-dibujo/v02/guion.md) · [Guía](guias/aula.md) |

[Planos de La escuelita de Rei](investigacion/escuelita-planos.md) · [Música y voces](investigacion/escuelita-sonido.md) · [Estética 3D](investigacion/estetica-3d.md) · [Fuentes técnicas de RAM](investigacion/ram-v2.md)

### Producción local

Desde esta carpeta, [producir.py](producir.py) reutiliza los recursos de la edición elegida. Las órdenes siguientes verifican las copias existentes y muestran el plan para la siguiente versión. Al quitar `--plan` se genera una versión en una carpeta libre. La última operación es una simulación de Telegram.

```powershell
python -B producir.py 2 --episodio ram --comprobar
python -B producir.py 3 --episodio ram --plan
```

### Piloto corto conservado

Para comprobarlo usá `python -B producir.py 1 --episodio piloto --comprobar`. [Ver el piloto](resultados/donde-quedo-mi-dibujo/v01/revision.mp4).

En [¿Dónde quedó mi dibujo?](produccion/donde-quedo-mi-dibujo/guion.md), una presentadora de anime y su gato muestran qué hace la RAM. Quien nunca abrió una computadora debería poder explicar por qué un dibujo guardado sobrevive a un corte de corriente y qué cambios podrían perderse.

La serie parte de un incidente cotidiano. La cámara entra en la computadora para mostrar el mecanismo en acción y vuelve al escritorio para comprobar el resultado. El piloto dura 44,1 segundos y combina animación por cuadros, gráficos de píxeles, locución en español, subtítulos, música y efectos originales.

| Antes de empezar | Al trabajar |
|---|---|
| [Reglas del agente](AGENTS.md) | [Flujo específico](guias/flujo.md) |
| [Pendientes](PENDIENTES.md) | [Guion y decisiones](produccion/README.md) |
| [Fuentes](investigacion/README.md) | [Resultados locales](resultados/README.md) |
| [Recursos y permisos](recursos/README.md) | [Proceso compartido](../../guias/flujo.md) |

La [primera versión local](resultados/donde-quedo-mi-dibujo/v01/revision.mp4) requiere los medios del equipo de producción. Consultá los [pendientes](PENDIENTES.md) para distinguir los controles técnicos de las decisiones de revisión.

[Inicio](../../README.md) · [Cómo añadir un agente](../../guias/repositorio.md)
