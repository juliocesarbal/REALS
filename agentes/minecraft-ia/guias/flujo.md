# Producción de aventuras

La [serie actual](lotes.md) empieza por [tres referencias](../investigacion/metodo/README.md), un elenco nuevo y un gancho dentro del reel. La guía siguiente conserva el procedimiento de los pilotos de *El último farol*.

## Formato vigente de dos minutos

Consultá la [guía de montaje](aventura-v2.md) y el [catálogo para corregir desde Telegram](retoques.md). Los episodios nuevos usan grabaciones musicales existentes de procedencia comprobada. La locución de ElevenLabs marca los cortes de imagen y los subtítulos. Guardá las pistas separadas y usá la [modalidad de entrega de cada fondo](lotes.md#música-y-archivos-finales). [Compará las ediciones](../../../guias/revision.html#el-ultimo-farol) antes de cerrar la revisión.

## Método del piloto corto

[Agente](../README.md) · [Reglas compartidas](../../../guias/flujo.md) · [Guion del piloto](../produccion/el-ultimo-farol/guion.md)

## Preparar una escena

1. **Estudiá la puesta en escena.** Registrá autor, fecha, enlace, secuencia observada y límites. En [la muestra de diez cortos](../investigacion/comparables.md), el tamaño del personaje frente al peligro y la reaparición de un objeto orientan al espectador. Para el piloto elegimos una cría oculta y un farol ámbar.
2. **Ensayá la historia sin sonido.** Identificá en qué plano se entiende el riesgo, dónde cambia la intención del protagonista y en qué momento un detalle resuelve la pregunta inicial. En el puente, primero se ve el robo y después aparece la cría.
3. **Cerrá el texto y las voces.** El [guion de tomas](../produccion/el-ultimo-farol/texto.json) separa narrador y protagonista por posición. La locución se genera aparte. Una toma nueva mediante un servicio externo puede consumir créditos. Conservá las tomas útiles. Si cambia la locución, recalculá el montaje de voz y [los tiempos](../produccion/el-ultimo-farol/tiempos.json).
4. **Ajustá el mundo y los actores.** Mostrá el camino antes de que cambie. Conservá la escala de los cuerpos y su apoyo en los bloques. Reservá el tramo vertical del 74 al 85 % para los subtítulos. Revisá por separado caras, apoyos, farol, último salto y puerta.
5. **Hacé coincidir los sonidos con las acciones.** Tanto el render como la síntesis usan segundos desde el inicio. Si cambiás el diálogo, buscá también las palabras que disparan las acciones del [motor](../reals/) y los [efectos](../reals/efectos.py).

## Reconstruir el piloto

Desde la raíz de REALS, en PowerShell, entrá en la carpeta del agente. Las instalaciones pueden consultar los registros de paquetes. El render necesita Chrome o Edge con WebGL 2. Las dependencias se detallan en el [inventario](../recursos/README.md).

```powershell
Set-Location -LiteralPath agentes/minecraft-ia
python -m pip install -r requirements.txt
npm.cmd install --ignore-scripts --no-audit --no-fund
python -B reals/render.py --prueba 0.5 3 4.5 --ancho 360
```

Las muestras quedan en `resultados/el-ultimo-farol/pruebas/`. Los argumentos de `--prueba` son instantes en segundos. Elegí también cuadros inmediatamente antes y después de las acciones indicadas en [el guion](../produccion/el-ultimo-farol/guion.md).

El siguiente ejemplo reconstruye V1 en una carpeta de versión vacía. En un equipo con V1 terminada, cambiá ambos números a `2` y usá `v02` en los dos comandos de montaje. Restaurá primero las [tomas de voz](../recursos/README.md) y la base musical del episodio.

```powershell
python -B reals/render.py --version 1
python -B reals/efectos.py --version 1
Set-Location -LiteralPath ../..
python -B -m reals.montaje minecraft-ia el-ultimo-farol v01 --voz
python -B -m reals.montaje minecraft-ia el-ultimo-farol v01
```

Estas etapas se ejecutan localmente. El render usa un servidor temporal en la propia máquina y un perfil aislado del navegador. La síntesis de efectos es reproducible sin conexión. Las marcas y `voz.wav` deben corresponder a la misma interpretación.

## Verificar y cerrar

- **Imagen.** Abrí la copia vertical de 720 × 1280 a 30 fps. Mirala sin audio. Identificá al zorro, el cambio de manos del farol, el segundo animal, tres apoyos y tres personajes a salvo. Revisá que el objetivo de cada encuadre quede libre de subtítulos.
- **Sonido.** Escuchá con auriculares y en mono. Las palabras de Nara deben entenderse sobre la madera. La pista de efectos sola debe tener dos canales a 48 kHz, resolución de 16 bits, pico de −4 dBFS y viento por debajo de −31 dBFS RMS. Volvé a medir la mezcla final por separado.
- **Vínculo de versión.** Confirmá que el MP4 contiene audio y video, que no corta el final y que coincide con la huella del archivo revisado. Registrá cualquier defecto y la versión resultante en [pendientes](../PENDIENTES.md).

Comprobación local desde la raíz, sin contactar al bot.

```powershell
python -B -m envios.telegram finalizar minecraft-ia agentes/minecraft-ia/resultados/el-ultimo-farol/v01/revision.mp4 --titulo "El último farol · V1" --simular
```

Solo la coordinación cierra una versión autorizada tras los controles con [`finalizar`](../../../envios/telegram/README.md) y su huella. El titular decide y el invitado opina. Si falta un acuse, comprobá el [estado de la entrega](../../../guias/bot.md) antes de repetir cualquier operación.
