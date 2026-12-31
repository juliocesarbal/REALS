# El tren de la lluvia

[Apertura de anime en ASCII](../../guias/opening.md) · [Puesta en escena](../../reals/apertura/montaje.py) · [Generador](../../reals/apertura/motor.py)

**Una ciudad de noche, dos pasajeros y un tren con destino a Aurora.** Mio distingue un pez dorado detrás de la lluvia. Cuando levanta la vista, lo encuentra nadando a la altura de los cables. Al otro lado del andén, Ren también lo ve. El pez los guía hasta el tren y Ren alcanza la mano de Mio justo antes de que se cierren las puertas. Al salir del túnel, el cielo está lleno de peces.

La historia se entiende sin diálogo. Mio lleva el pelo rosa y una bufanda roja. Ren viste de amarillo y tiene el pelo azul. El pez proyecta destellos con forma de estrella. El número 07 asocia el cartel, el expreso y la puerta.

## Plan de edición

Los tiempos son marcas nominales. El motor mueve cada corte interior hasta cinco cuadros en ambas direcciones para buscar un acento de la grabación. Ajusta la progresión de la imagen entre cortes y mantiene intactos el reloj de la consola y la banda de 120 segundos. El primer cuadro es el 0 y el último es el 3599.

| Planos | Tiempo | Acción y cámara |
|---|---|---|
| 01–03 | 00:00–00:08 | El convoy pasa sobre el agua. Una zapatilla rompe el reflejo del pez. En primer plano, Mio gira la mirada hacia arriba y el pez cruza delante de ella. |
| 04–06 | 00:08–00:20 | La entrada de la guitarra revela el viaducto y la luna tras los cables. El título aparece sobre la vía. Pasar al perfil de Ren mirando en dirección contraria. |
| 07–09 | 00:20–00:31 | Acercarse a las aletas del pez. Abrir el encuadre hasta ver a ambos viajeros bajo la luna y cortar a la señal «Aurora 07». |
| 10–12 | 00:31–00:40 | Mio acelera. Intercalar un detalle de los pies y volver al plano de los dos. Una columna pasa cerca de la cámara. |
| 13–16 | 00:40–00:52 | Seguir al pez entre edificios. La nueva señal cambia de color. Alternar el perfil de Mio y el de Ren en carrera. |
| 17–20 | 00:52–01:07 | El tren cruza delante del disco lunar. El pez esquiva postes. Ren se adelanta mientras la luz del semáforo pasa de rojo a verde. |
| 21–23 | 01:07–01:17 | Ren extiende el brazo desde el vagón. El plano se acerca a las palmas hasta que coinciden. Mostrar a ambos dentro antes de cerrar la puerta. |
| 24–27 | 01:17–01:30 | La ciudad se desplaza detrás de las ventanas. El pez acompaña al tren, Ren sonríe y la perspectiva se hunde en el túnel. |
| 28–31 | 01:30–01:44 | El pez vuelve desde el punto de fuga. Sustituir los azules nocturnos por coral y ámbar. Desde adentro, Mio y Ren ven salir el sol. |
| 32–34 | 01:44–01:54 | El pez alcanza al cardumen. La sonrisa de Mio da paso a una vista del tren elevada sobre el agua. |
| 35–36 | 01:54–02:00 | Regresar al reflejo del comienzo con luz de día. Despedir al pez con el título y «Hasta pronto». |

## Dirección artística

- Las fachadas, los cables y los pilares se mueven a distintas velocidades. El desplazamiento de la carrera se mantiene hacia la derecha.
- Los [personajes](../../reals/apertura/personajes.py) articulan piernas, brazos, bufanda, pelo y párpados. La ondulación de la espina del [pez](../../reals/apertura/pez.py) se transmite a la cola.
- Cada plano se compone primero en RGB. Después se calcula un glifo y su color por celda. La [lluvia de código](../../reals/apertura/consola.py) cae sobre esa imagen en varias capas y disminuye al amanecer.
- Las líneas visibles del editor pertenecen a la función que arma el fotograma. El título se compone por encima con Times New Roman Bold Italic, con DejaVu Serif Bold Italic o la negrita monoespaciada del motor como alternativas.
- La revisión incluye comprobar el cruce de manos, el reflejo del agua, los rostros reducidos, la cuenta de tiempo, los cambios de intensidad y la continuidad de sonido.

## Sincronía de la V1

La [pista de montaje](../../resultados/el-tren-de-la-lluvia/v01/musica.wav) parte de *Plutonian Thrash*, de Ragnar Random. La referencia de edición es 120 BPM. El ciclo completo de carrera dura medio segundo y el paso del viaducto comienza en el cuadro 240. Al salir del túnel se alarga el movimiento de las aletas. El cardumen acompaña la caída de intensidad a partir de 01:44.

SHA-256 del WAV local de dos minutos `fc79e2fdb0c62071d3cc8052fe52438d68576f51d890481adcebdad8aa2f70b4`.

Los siguientes son los inicios de cada plano en cuadros desde cero para la mezcla indicada. El 3600 marca el final exclusivo.

```text
   0    90   165   240   360   510   600   720   840   930  1020  1080
1200  1290  1380  1470  1560  1680  1800  1920  2010  2100  2220  2306
2396  2516  2610  2701  2821  2908  3001  3118  3240  3360  3420  3480
3600
```

Desde la carpeta del agente, el [control de imagen](../../reals/apertura/control.py) decodifica los 3600 cuadros, compara el área superior entre fotogramas y extrae una hoja de 36 vistas del video. Para comprobar también la copia de revisión reemplazá el nombre del MP4.

```powershell
python -B -m reals.apertura.control resultados/el-tren-de-la-lluvia/v01/imagen.mp4
```

El control de la [imagen sin sonido](../../resultados/el-tren-de-la-lluvia/v01/imagen.mp4) encontró movimiento entre todos los pares consecutivos de cuadros en el área superior. La [hoja extraída del MP4](../../resultados/el-tren-de-la-lluvia/v01/control-imagen.jpg) muestra los 36 planos. El archivo H.264 de 322.281.186 bytes tiene la huella SHA-256 `fbaed96b0b3a3051052f7880f799b8753292b462654b505be1fd54091dfeaf3f`. La mezcla y su copia de revisión tienen huellas propias.
