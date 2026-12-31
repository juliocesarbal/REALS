# Flor de señal · Guion gráfico de la V1

**Un disco florece al girar.** La aguja fija la atención en un surco. Las curvas se separan hasta formar un lirio de luz, el lirio se multiplica y los pétalos vuelven al disco.

**Formato** de 720 × 1280, 30 cuadros por segundo, 20 segundos. Fondo negro, reflejos menta, pétalos fucsias y centros crema. En la parte inferior, un editor muestra código propio y un medidor. La imagen se lee en dos escalas. De lejos se distingue la forma. De cerca se reconocen los caracteres.

## Plan de animación

Los cuadros se cuentan desde cero y los extremos de cada intervalo de cuadros están incluidos.

| Tiempo | Cuadros | Acción y lectura buscada |
|---|---|---|
| 0–4 s | 000–119 | El vinilo ya gira. La aguja y el brillo lateral hacen reconocible el objeto antes del primer cambio. |
| 4–6 s | 120–179 | Los anillos se separan y asoma el capullo. El centro conecta las dos formas. |
| 6–10 s | 180–299 | La flor fucsia abre los pétalos. El núcleo claro mantiene la mirada en el eje. |
| 10–14 s | 300–419 | Aparecen flores secundarias. Los huecos negros permiten distinguir cada silueta. |
| 14–16 s | 420–479 | El ramo alcanza su mayor apertura. Los acentos iluminan el contorno. |
| 16–18 s | 480–539 | El conjunto se pliega hacia el centro y vuelve a tomar forma circular. |
| 18–20 s | 540–599 | Regresan los surcos. El giro continúa en el cuadro cero sin repetir el mismo cuadro al final. |

## Sonido y movimiento

Instrumental original sin diálogo. La rejilla mantiene 40 pulsos a 120 pulsos por minuto, con 15 cuadros por pulso. El [analizador](../../reals/ritmo.py) lee el [WAV de la versión](../../recursos/README.md) para seguir los ataques reales. La [escena](../../reals/flor_de_senal.py) combina un 60 % de graves y un 40 % del pulso para iluminar el disco y las flores. Los agudos modulan destellos pequeños. El medidor muestra las tres bandas.

El área de dibujo contiene 120 columnas y 85 filas de caracteres en 720 × 850 píxeles. El editor ocupa los 430 píxeles inferiores. Sus ocho líneas visibles proceden de la función `escena`.

## Control de montaje · 31 de diciembre de 2026

En las ocho vistas de la [hoja de contacto](../../resultados/flor-de-senal/v01/muestra.jpg) a 360 × 640 se distinguen el disco, el capullo, el ramo y el editor. En dos vueltas de escucha del AAC, el primer efecto recuerda la caída de la aguja. Un motivo corto de timbre brillante se repite y la percusión gana presencia cerca del segundo 12, cuando brotan las flores secundarias. El regreso a la aguja marca el reinicio sin añadir una pausa.

El AAC estéreo del [MP4](../../resultados/flor-de-senal/v01/revision.mp4) dio 960 000 muestras por canal a 48 kHz, −15 LUFS integrados y −3,2 dBTP. La correlación con la mezcla de entrada superó 0,998 en ambos canales. La huella SHA-256 de esta copia comienza por `4cf7ad660a68`.

[Cómo generar la copia](../../guias/flujo.md) · [Resultados locales](../../resultados/README.md)
