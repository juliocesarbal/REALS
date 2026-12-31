# Cómo producir una intro ASCII

## Formato vigente de dos minutos

Consultá la [guía de montaje](opening.md) y el [catálogo para corregir desde Telegram](retoques.md). Los episodios nuevos usan grabaciones musicales existentes de procedencia comprobada. La animación se analiza sobre el audio ya editado. [Compará las ediciones](../../../guias/revision.html#el-tren-de-la-lluvia) antes de cerrar la revisión.

## Método del piloto corto

[Agente](../README.md) · [Guion gráfico](../produccion/flor-de-senal/guion.md) · [Flujo compartido](../../../guias/flujo.md)

## Del estudio a la animación

1. Registrá en [investigación](../investigacion/README.md) cada enlace único y el tipo de evidencia disponible. Separá lo que se ve en una portada de lo que sucede durante una reproducción.
2. Elegí dos formas que compartan un gesto. En el piloto, los surcos del disco y los pétalos se abren alrededor del mismo eje. Dibujá el recorrido de ida y vuelta y anotá los cambios por cuadro.
3. Prepará un instrumental original de veinte segundos. Conservá el WAV de la versión junto al montaje. Si encargás una generación nueva, revisá su coste en el proveedor antes de solicitarla. La ejecución del motor sobre la pista guardada es local.
4. Usá [ritmo.py](../reals/ritmo.py) para analizar el WAV cuadro por cuadro. FFmpeg decodifica dos canales a 24 kHz solo para el análisis. La transformada de Fourier mide graves de 30 a 200 Hz, medios de 200 a 3000 Hz y agudos de 3000 a 11 500 Hz. El aumento de energía por frecuencia marca ataques. Si no hay un pulso regular cerca del tempo propuesto, el cálculo conserva el tempo de diseño.
5. Revisá una muestra y después el video entero con sonido. El análisis modifica la animación. Si retocás la pista, volvé a generar la imagen.

## Reproducción local

Desde la raíz de REALS en PowerShell, entrá en la carpeta del agente. El entorno de Python requiere [NumPy, Pillow e imageio-ffmpeg](../requirements.txt). El motor busca Consolas o DejaVu Sans Mono, tanto en redonda como en negrita. La instalación de dependencias puede consultar el índice de paquetes.

```powershell
Set-Location -LiteralPath agentes/ascii-ia
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests
```

Restaurá el [instrumental de trabajo](../recursos/README.md) en `resultados/flor-de-senal/v01/musica.wav`. En una carpeta de versión sin entrega previa, generá la hoja de contacto y el MP4 desde el agente.

```powershell
python -B -m reals.motor --muestra
python -B -m reals.motor
```

Los archivos se describen en [resultados](../resultados/README.md). Si existe una versión entregada, prepará el WAV de la carpeta siguiente y usá `--version v02` en ambos comandos. Conservá intacta la versión anterior.

## Controles de salida

- Comprobá los 600 cuadros de 720 × 1280 a 30 fps, video H.264 y sonido AAC. Verificá que no falte el primer ataque ni sobre una cola de silencio.
- Mirá el video al tamaño de un teléfono. Deben reconocerse aguja, surcos y pétalos. Los glifos del editor tienen que seguir siendo legibles.
- Reproducí dos vueltas con auriculares. Comprobá que los cambios fuertes del audio tengan respuesta en la imagen, el último giro conecte con el primero y la unión no produzca un clic.
- Si un control falla, detené la revisión y corregí el origen. Registrá en [pendientes](../PENDIENTES.md) el resultado, la versión y la huella de la copia controlada.

Desde la raíz de REALS, la siguiente simulación valida la copia local sin iniciar ningún envío.

```powershell
python -B -m envios.telegram finalizar ascii-ia agentes/ascii-ia/resultados/flor-de-senal/v01/revision.mp4 --titulo "Flor de señal · V1" --simular
```

Con el cierre autorizado y los controles completos, coordinación usa [finalizar](../../../envios/telegram/README.md) una sola vez con la huella esperada. Verificá por separado el acuse del titular y el de la copia de opinión. Si falta una confirmación, seguí la [guía del bot](../../../guias/bot.md) antes de repetir.
