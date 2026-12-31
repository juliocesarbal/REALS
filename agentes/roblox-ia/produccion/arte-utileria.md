# La última letra · utilería y encuadres

En el recreo, la servilleta turquesa de Nico queda a la izquierda y la coral de Lía a la derecha. La segunda servilleta comparte el color de la silla vacía, la chaqueta del dibujo y la futura aparición. El dibujo tiene cuatro personas tomadas de la mano. Los dos niños comparten la misma sonrisa y el espacio entre los dientes. El brote verde y la gorra turquesa permiten reconocerlos aun en un teléfono. El papel dice «MI FAMILIA» y reserva el nombre de Lía para la voz de Nico.

## Conexión con el salón

El [módulo de utilería](motor/2-mundo/lugares/letra.js) está preparado para superponerlo en la copia de trabajo de `mi-canal` 1.1. Importa Three.js y los constructores de `../motor/piezas.js`. El dibujo, la madera y los cuadros se generan con Canvas en el navegador. No requieren fuentes, imágenes, red ni archivos de caché.

Crear la utilería una vez al cargar el salón. Llamar a la función devuelta después de posar a los personajes y actualizar sus matrices de mundo, antes de renderizar cada fotograma. `s` es el tiempo local del plano en segundos. El estado debe llegar con las curvas de animación ya evaluadas.

```js
import { montarLetra } from '../lugares/letra.js';

const utileria = montarLetra(lugar);
utileria({ pupitre: true, pan: 'ambos' }, s);
```

Los ejemplos siguientes corresponden a planos independientes. La última llamada de cada fotograma define todo lo visible.

| Campo | Valor y efecto |
| --- | --- |
| `pupitre` | `true` activa la escena. Omitirlo, usar `false` o llamar a `utileria()` oculta el conjunto. |
| `silla` | Visible por defecto. Con `false` libera el espacio de Lía. |
| `moverSilla` | De 0 a 1, desliza el asiento a la derecha y hacia el fondo con un giro. Al terminar, el centro queda en `[2.28,1.22,-0.61]`. |
| `pan` | `'ambos'` por defecto. También admite `'izq'`, `'der'` y `false`. Las servilletas acompañan a cada mitad. |
| `deslizar` | De 0 a 1, acerca la mitad derecha a Nico. Su centro pasa de X 0.79 a X 0.38. |
| `abrir` | De 0 a 1, levanta la tapa desde el lado de Nico, con la bisagra en el borde delantero. Cuando está abierta queda la hoja en el compartimiento. |
| `hoja` | De 0 a 1, presenta el dibujo hacia la cámara. Con la tapa abierta, mantener `abrir:1` mientras sube la hoja. La tapa se cierra sola en la segunda parte del recorrido. Con la tapa cerrada la hoja se levanta directamente desde la mesa. |
| `lado` | `'der'` para los dos golpes de Lía en ámbar, `'izq'` para los tres de Nico en turquesa. |
| `golpes` | Hasta tres instantes en segundos desde el inicio del plano. Cada impacto lanza un anillo y trazos de luz durante 0.38 s. El sonido se monta por separado. |
| `mano` | Posición mundial de la muñeca de Lía en formato `[x,y,z]`. Traslada la mitad derecha a la mano, incluso con `pan:false`. Usar `pan:'ambos'` para dejar visible su servilleta vacía. |

La apertura y la presentación de la hoja retiran la merienda de la mesa. Conviene cortar al pupitre ya despejado antes de la apertura. Para sostener el papel erguido basta con `hoja:1`. Evitar que el plano muestre las manos de Nico fuera de la hoja durante el primer plano.

## Marcas en el salón

El eje X avanza hacia la derecha del espectador, Y hacia arriba y Z hacia la cámara principal. Las coordenadas están en el espacio local del salón salvo el dato de la muñeca.

| Elemento | Centro XYZ | Tamaño o posición |
| --- | --- | --- |
| Tablero de madera | `[0,2.07,1.48]` | 3.24 de ancho por 1.60 de fondo. Borde de Nico en Z 0.68. |
| Asiento de Lía | `[1.02,1.22,0.02]` | Respaldo coral centrado cerca de `[1.05,2.33,-0.51]`. |
| Nico | `[-1.35,0,-0.43]` | Pies. Girarlo a su izquierda para mirar la silla situada a la derecha del espectador. |
| Lía | `[1.35,0,-0.43]` | Pies. Usar `silla:false` al aparecer de pie. |
| Sándwiches | `[-0.79,2.29,1.52]` y `[0.79,2.29,1.52]` | Corte visible desde +Z. Miga, tomate, lechuga, queso y corteza con semillas. |
| Papel erguido | `[0,3.07,1.55]` | 2.04 × 1.53. Los rostros de los niños quedan cerca de X ±0.24 e Y 3.05. |
| Golpes | `[±0.79,2.14,1.02]` | Usar `pan:false` para que el borde de la servilleta no cubra el anillo. |

## Planos verticales de detalle

Usar `Pelicula._ellos` mediante una toma `['cerca', [], { punto: [...], alto, giro, sube, fov: 34, acerca: 0, borroso: 0.002 }]`. El punto sitúa el foco en la utilería. Los valores de giro están en grados. Conservar los primeros planos del papel sin vibración para que se entienda la sonrisa.

| Plano | Punto | Alto | Giro | Sube |
| --- | --- | ---: | ---: | ---: |
| Dos meriendas | `[0,2.30,1.50]` | 5.70 | 5 | 3.80 |
| Mitad de Lía | `[0.79,2.29,1.52]` | 2.60 | -8 | 1.55 |
| Silla vacía | `[1.02,2.20,-0.36]` | 3.10 | -7 | 1.65 |
| Apertura, vista desde un costado | `[0,2.47,1.41]` | 5.80 | 26 | 3.45 |
| Dibujo completo | `[0,3.07,1.55]` | 4.20 | 0 | 0.68 |
| Sonrisas de los niños | `[0,3.05,1.55]` | 1.85 | 0 | 0.30 |
| Contraseña de Lía | `[0.79,2.14,1.02]` | 2.80 | 0 | 2.80 |
| Respuesta de Nico | `[-0.79,2.14,1.02]` | 2.80 | 0 | 2.80 |

### Ejemplos de continuidad

```js
// Toma del pupitre una vez despejado. Abrir, levantar y mantener.
const progreso = (inicio, duracion) => {
  const k = Math.max(0, Math.min(1, (s - inicio) / duracion));
  return k * k * (3 - 2 * k);
};
utileria({ pupitre: true, pan: false, abrir: progreso(0, .52), hoja: progreso(.57, 1.14) }, s);

// Toma de la contraseña. Sustituir los instantes por los golpes de la mezcla.
utileria({ pupitre: true, pan: false, lado: 'der', golpes: [.20, .54] }, s);

// Contraplano de la respuesta.
utileria({ pupitre: true, pan: false, lado: 'izq', golpes: [.12, .38, .64] }, s);

// Reencuentro. Elegir la muñeca con la palma hacia arriba.
const mano = lia.manos[0].getWorldPosition(new THREE.Vector3()).toArray();
utileria({ pupitre: true, silla: false, pan: 'ambos', mano }, s);
```

La comprobación geométrica con Three.js a 9:16 y FOV 34° situó la hoja completa entre el 6 % y el 94.5 % del ancho. Las dos servilletas quedaron entre el 8 % y el 91 %. Son márgenes previos al movimiento de cámara, al ajuste automático del salón y a los subtítulos.
