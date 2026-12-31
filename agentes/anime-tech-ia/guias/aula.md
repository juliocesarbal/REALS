# Anime Tech IA · Aula 3D

[Guion técnico](../produccion/donde-quedo-mi-dibujo/v02/guion.md) · [Evidencia técnica de la V2](../investigacion/ram-v2.md) · [Estética del aula](../investigacion/estetica-3d.md) · [Versión original en píxeles](flujo.md)

En esta versión la cámara sigue el dibujo de Michi durante dos minutos. [Las cinco integrantes del taller](../produccion/reparto.md) ayudan a descubrir qué puede recuperarse al interrumpirse la alimentación y en qué momento un cambio pasa a formar parte del archivo.

## Preparar el episodio

Conservá la primera versión en `v01/`. Los textos y tiempos de las doce intervenciones del piloto en píxeles pertenecen a ese montaje. Para el aula, usá los [textos](../produccion/donde-quedo-mi-dibujo/v02/texto.json) y las [marcas de voz](../produccion/donde-quedo-mi-dibujo/v02/tiempos.json) de la carpeta `produccion/donde-quedo-mi-dibujo/v02/`.

### Requisitos locales

- Python con las [dependencias del agente](../requirements.txt), Node.js y Chrome o Edge con WebGL 2 para la imagen.
- Tomas de voz y fondo musical privados del episodio. Los comandos de render y mezcla reutilizan estas tomas.
- Para instalar las dependencias de imagen por primera vez, ejecutá `npm install --ignore-scripts --no-audit --no-fund --no-package-lock` en la carpeta del agente. Esta instalación puede consultar el registro de paquetes.

## Generar la revisión

Desde la raíz de REALS, prepará la voz. Elegí una versión libre antes de empezar. El ejemplo nombra la carpeta inicial de la versión 3D.

```powershell
python -B -m reals.montaje anime-tech-ia donde-quedo-mi-dibujo v02 --voz
```

Desde `agentes/anime-tech-ia/`, revisá primero la muestra. El [motor del aula](../reals/aula/render.py) recoge dos cuadros por frase en `resultados/donde-quedo-mi-dibujo/v02/control-aula/`. La animación de [Three.js](../package.json) usa un lienzo de 360 × 640 y amplía por dos con vecino más cercano. Verificá que las orejas del gato, los ojos de la presentadora y las líneas del dibujo se separen del fondo.

```powershell
python -B -m reals.aula.render --muestra
python -B -m unittest discover -s tests -p "test_efectos_aula.py"
python -B -m reals.efectos_aula --version 2
python -B -m reals.aula.render
```

La [síntesis de efectos](../reals/efectos_aula.py) genera `resultados/donde-quedo-mi-dibujo/v02/efectos.wav`. La pista tiene 5.760.000 muestras por canal, PCM de 16 bits a 48 kHz en estéreo y un pico de −4 dBFS. La imagen dura 3.600 cuadros a 30 fps. El audio de voz y la música se agregan al montar la revisión.

Para examinar un gesto entre dos cuadros de la muestra, agregá al render `--prueba` y los instantes en segundos con punto decimal. Por ejemplo, `python -B -m reals.aula.render --prueba 0.4 0.5 0.6` toma tres muestras de la apertura. El render y los efectos admiten `--version 3` para reconstruir el montaje del aula en otra carpeta sin tocar la revisión existente.

Desde la raíz de REALS, prepará la mezcla y comprobá el archivo mediante una simulación local.

```powershell
python -B -m reals.montaje anime-tech-ia donde-quedo-mi-dibujo v02
python -B -m envios.telegram finalizar anime-tech-ia agentes/anime-tech-ia/resultados/donde-quedo-mi-dibujo/v02/revision.mp4 --titulo "¿Dónde quedó mi dibujo? · Aula 3D · V2" --simular
```

## Escuchar por capas

1. Reproducí solo los efectos. El aire del aula continúa al apagar la PC. El ventilador de la máquina pierde velocidad y se detiene. El trazo sobre la superficie y las teclas tienen sonidos distintos.
2. Compará el clic seguido de una confirmación con el aviso descendente del autoguardado desactivado. Los datos que se desplazan entre RAM y disco usan impulsos breves con movimiento lateral. Estas señales representan acciones y ayudan a seguir la animación.
3. Escuchá la mezcla en mono y en auriculares. Deben entenderse las excepciones al hablar de guardar y recuperar un archivo. Si alguna consonante se pierde detrás de un efecto, ajustá su nivel individual y volvé a comprobar el plano.
4. Sin sonido, seguí el mismo dibujo desde la RAM hasta el archivo. La presencia de datos en disco por paginación debe distinguirse del guardado de un documento. Confirmá que se lea la última versión recuperable y que los subtítulos dejen visible el dato que cambia.

Los controles locales terminan con la simulación. Para una revisión privada autorizada, la coordinación aplica el [procedimiento común](../../../guias/bot.md) y registra los dos acuses por separado.
