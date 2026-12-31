# Retoques de deportes

Usá **Responder** sobre el video que querés corregir en el chat de revisión. Nombrá a la persona y el objeto. Para acotar el cambio, indicá dos tiempos del video.

## El tercer golpe · V2 y V3

Respondé a la V3 para trabajar con *Family Affair (Radio Edit)*. «Restaurá el volumen original de la música» recupera la mezcla de esa tarjeta, con la reducción del 20 % ya aplicada. La V2 conserva *Victory of the Swine*. Ambas ediciones tienen la misma imagen y locución.

- «De 00:08 a 00:10 poné los guantes de Darío verdes».
- «Poné los guantes de Nico violeta en todo el video». Un cambio visual mantiene la locución. En este guion se menciona el guante rojo a los 96 s. Si querés modificar también esa frase, pedilo de forma explícita.
- «De 01:32 a 01:35 ocultá las flechas».

Los guantes conservan el volumen, las costuras y los reflejos. El pantalón y la tarjeta de puntuación mantienen sus colores. La flecha y el círculo forman una sola señal que aparece en las explicaciones de técnica, tanto en el ring como en el gimnasio.

## La última curva · V1

- «De 00:35 a 00:40 pintá el casco de Lía verde».
- «De 00:27 a 00:29 poné la bicicleta de Lía violeta».
- «De 01:55 a 02:00 restaurá el casco de Lía».

El casco y la bicicleta se pueden ajustar por separado. El color de la bicicleta se aplica al cuadro y a sus detalles de pintura, también al ver el camino desde el manubrio. El retrato final refleja los cambios activos en ese tramo. El resto del grupo y la fotografía antigua conservan su aspecto.

## Catálogo de dibujo

| Edición de origen | Duración | Planos | Objetivos |
| --- | ---: | ---: | --- |
| `el-tercer-golpe/v01` | 41,6 s | 15 | Piloto con mapa de planos y ajustes comunes del editor |
| `el-tercer-golpe/v02` | 120 s | 41 | `nico.guantes`, `dario.guantes`, `ring.flechas` |
| `el-tercer-golpe/v03` | 120 s | 41 | Mismos controles de dibujo de V2, con la pista y la curva de V3 |
| `la-ultima-curva/v01` | 120 s | 41 | `lia.casco`, `lia.bicicleta` |

Todos los objetivos admiten `rojo`, `azul`, `verde`, `turquesa`, `amarillo`, `naranja`, `violeta`, `rosa`, `negro`, `blanco` y `original`. Las señales también admiten `ocultar`.

Si coinciden varios pedidos sobre el mismo objeto, gana el último activo en ese cuadro. `original` recupera el dibujo de la edición de origen durante el intervalo. Al terminar ese tramo, vuelven a aplicarse los cambios que sigan vigentes. Los cambios de color son inmediatos y solo se ven cuando el objeto está en pantalla.

## Integración y pruebas

El [módulo de retoques](../reals/retoques.py) expone `catalogo`, `cortes` y `renderizar`. El mapa incluye cero, el primer cuadro de cada plano y el fin exclusivo, en milisegundos. Los ajustes abarcan desde `desde_ms` inclusive hasta `hasta_ms` exclusivo. El editor reserva un intervalo de un milisegundo para seleccionar el fotograma que contiene el instante indicado.

Cuando hay cambios de dibujo, el módulo genera `imagen.mp4` en una carpeta nueva a 720 × 1280 y 30 fps, sin audio. El editor común aplica encuadre, luz, subtítulos y sonido. La entrega sigue el [procedimiento de revisión](../../../guias/bot.md).

Para verificar los cortes, los intervalos y la independencia entre objetos desde la raíz, ejecutá `python -B -m unittest discover -s agentes/historias-ia/tests -p test_retoques.py`. Desde la carpeta del agente, ejecutá `python -B -m unittest discover -s tests -p test_retoques.py`. Ambas pruebas funcionan localmente y sin contactar al bot.
