# Las cinco del taller

[Anime Tech IA](../README.md) · [Modelos 3D](../reals/aula/reparto.js) · [Diálogo de la V2](donde-quedo-mi-dibujo/v02/texto.json)

Las cinco protagonistas son mujeres adultas originales. La serie usa proporciones chibi de dos cabezas de alto. Nia conserva los colores y accesorios de la presentadora de la V1. El reparto de la V2 se construye a partir de geometría y texturas de píxeles generadas en el motor. La lámina privada de seis retratos sigue reservada al episodio en 2D.

| Índice | Personaje | Cómo reconocerla | Tarea en la historia de Michi |
|---|---|---|---|
| 0 | Nia | Pelo turquesa, dos horquillas doradas, auriculares naranja, campera violeta e iris ámbar | Dibuja al gato, consulta a las demás, sigue los datos y comprueba el resultado. |
| 1 | Luz | Coleta cobriza, pecas, ojos azules y buzo azul petróleo | Acerca la lupa y colorea un píxel. |
| 2 | Mei | Pelo negro con flequillo recto, lentes redondos, moño y chaleco ciruela | Localiza la copia guardada en el disco. |
| 3 | Sol | Dos rodetes violeta, flor amarilla, ojos turquesa y buzo coral | Muestra las aplicaciones abiertas al mismo tiempo. |
| 4 | Iris | Trenza rubia lateral, gorro verde tejido y jardinero ocre | Distingue el archivo guardado de los cambios pendientes. |

## Puesta en escena

`chica(THREE, indice)` devuelve el grupo `root` y la función `animar(t, opciones)`. Los pies descansan en Y = 0, la mirada neutra apunta a +Z y los ojos están alrededor de Y = 1,45. En un plano de cuerpo entero, dejá margen hasta Y = 2,1 y a ambos lados del pelo. Al señalar hacia la derecha, reservá el espacio hasta X = 1. Con la lupa de Luz, el centro del aro queda cerca de (0,77, 1,29, 0,24) en coordenadas de su grupo.

```js
import { chica } from "./reparto.js";

const luz = chica(THREE, 1);
escena.add(luz.root);
luz.animar(t, {
  pose: "senala", poseAnterior: "explica", pesoPose: (t - inicio) / 0.15,
  lupa: true, mirada: 0.15, inclina: 0.03, habla: hayVoz,
});
```

- Usá segundos para `t` y radianes para `mirada` e `inclina`. Una inclinación positiva baja la vista.
- Las poses disponibles son `reposo`, `habla`, `saluda`, `senala`, `explica`, `sorpresa`, `triste`, `feliz`, `teclea`, `camina` y `guino`. Para suavizar un cambio, pasá la pose previa y un peso lineal entre 0 y 1. El motor interpola brazos y cabeza con entrada y salida suaves. Para un corte directo, omití esos dos campos.
- El parámetro `habla` activa las formas de boca durante el intervalo de voz. Hay cuatro aperturas a 12 cambios por segundo, sin correspondencia fonética individual. En los silencios se conserva la expresión de la pose. La lupa de Luz sigue la palma y tiene cristal translúcido. La ampliación se resuelve con el montaje de cámara.
- Comprobá la lectura de cada cara a escala de teléfono. En la escala nativa, ojos, boca y cejas se dibujan en una textura de 96 × 80 sin suavizado y acompañan la curvatura del rostro. Vigilá el borde de las gafas de Mei, la trenza de Iris y la silueta de los dedos al saludar.

## Controles locales

Se compararon 50 vistas del reparto. Están disponibles las muestras de [frente](../resultados/donde-quedo-mi-dibujo/pruebas-arte3d/f0.png), [tres cuartos](../resultados/donde-quedo-mi-dibujo/pruebas-arte3d/f1.png), [señal y lupa](../resultados/donde-quedo-mi-dibujo/pruebas-arte3d/f2.png), [saludo](../resultados/donde-quedo-mi-dibujo/pruebas-arte3d/f5.png) y [celebración](../resultados/donde-quedo-mi-dibujo/pruebas-arte3d/f7.png). Se comprobaron las matrices de los cinco modelos para las once poses de entrada, las once de salida y cinco pesos por combinación. Los extremos de cada transición coinciden con las poses aisladas.
