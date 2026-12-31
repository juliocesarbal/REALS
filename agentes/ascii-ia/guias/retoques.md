# Retoques de imagen en ASCII IA

[Cómo pedir una corrección](../../../guias/correcciones.md) · [Flor de señal](../produccion/flor-de-senal/guion.md) · [El tren de la lluvia](../produccion/el-tren-de-la-lluvia/guion.md)

Desde la tarjeta privada del video, respondé con el momento y el elemento que querés cambiar. Podés indicar una frase breve en español. Los nombres técnicos de esta guía sirven para comprobar el plan antes de renderizar.

## Ejemplos de pedidos

- En *Flor de señal*, «Del segundo 4 al 10 dejá la flor en tonos menta y ocultá la consola».
- En *El tren de la lluvia*, «Del segundo 20 al 24, poné al pez de color violeta y bajá la intensidad de la lluvia de código».
- Para deshacer solo parte del cambio, «Del segundo 21 al 22 devolvé al pez su color original». Las demás indicaciones del tramo siguen vigentes.

## Catálogo nativo

| Elemento | Objetivo | Valores | Alcance |
|---|---|---|---|
| Tinta de la ilustración | `ascii.color` | `original`, `menta`, `ambar`, `rosa`, `blanco`, `violeta`, `azul` | Ambas V1. Los colores se aplican como una tinta con distintas intensidades. |
| Editor inferior | `codigo.consola` | `original`, `oculta` | Ambas V1. Al ocultarlo se centra la imagen completa y su luz se extiende hacia los márgenes. |
| Lluvia de código | `codigo.lluvia` | `original`, `suave`, `intensa`, `oculta` | Solo el tren. En modo intenso cae una segunda capa desfasada. |
| Paleta del pez | `pez.color` | `original`, `menta`, `rosa`, `blanco`, `violeta`, `azul` | Solo el tren. Cambian el cuerpo, las aletas, las manchas, los reflejos y la estela de todos los peces visibles. |

La paleta del pez se aplica antes de convertir la toma en caracteres. Si también pedís una tinta uniforme para la escena, esa tinta fija el color final del conjunto. Para destacar al pez con un color distinto, mantené la ilustración en `original`. El editor, los títulos y la lluvia se agregan después de la tinta. En los planos sin pez, cambiar su color no produce una diferencia visible.

## Cómo se aplica una corrección

El [módulo de retoques](../reals/retoques.py) reconoce `flor-de-senal` y `el-tren-de-la-lluvia` en edición de origen `v01`. Sus tiempos proceden de los siete tramos y de los 36 planos medidos en las producciones entregadas. Cada corte informa el inicio del primer cuadro en milisegundos, redondeado hacia abajo. La lista termina en 20 000 o 120 000 ms según la pieza.

El inicio del tramo queda incluido y el final excluido. Un tramo de un milisegundo elige el cuadro que contiene ese instante. Si coinciden varios cambios, prevalece el último valor de cada objetivo. Usar `original` restablece solo ese elemento durante el intervalo indicado. El motor ignora objetivos ajenos. Un ejemplo de entrada interna sería el siguiente.

```json
[
  {
    "desde_ms": 20000,
    "hasta_ms": 24000,
    "aspecto": [
      {"objetivo": "pez.color", "valor": "violeta"},
      {"objetivo": "codigo.lluvia", "valor": "suave"}
    ]
  },
  {
    "desde_ms": 21000,
    "hasta_ms": 22000,
    "aspecto": [{"objetivo": "pez.color", "valor": "original"}]
  }
]
```

Cada render recupera el WAV de origen de la V1 para conservar los movimientos y el reloj de la animación. El tren también comprueba la ubicación de los cortes. La salida `imagen.mp4` conserva 720 × 1280, 30 cuadros por segundo y la duración original, sin pista de sonido. La capa compartida aplica el audio final, los ajustes generales y los controles de entrega. Sin cambios del catálogo nativo no se genera ese intermedio.

## Control local

Desde la carpeta del agente, las pruebas usan datos de ritmo de ensayo y funcionan sin servicios externos.

```powershell
python -B -m unittest discover -s tests -p test_retoques.py
```

Antes de cerrar una versión nueva, compará el primer y el último cuadro del tramo, los dos vecinos que quedan fuera, la lectura de la consola y la continuidad del audio final. Los originales de las dos V1 permanecen intactos.
