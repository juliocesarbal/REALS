# Herramientas compartidas

Este paquete conserva el [simulador](../guias/simulador.md), las pruebas compartidas y la compatibilidad con los comandos anteriores. [envios/telegram/](../envios/telegram/README.md) gestiona los envíos automáticos de revisiones privadas, las decisiones de Julio y las opiniones del segundo chat. Las credenciales y la base real se guardan fuera del repositorio.

## Producción local de las series

La [biblioteca local](biblioteca.py) distribuye las grabaciones aportadas entre las cinco líneas activas. [pistas.py](pistas.py) verifica la duración, prepara los cortes y registra sus niveles. Para conservar la imagen exacta de un episodio narrado de 120 s, [remezcla.py](remezcla.py) reutiliza el máster y la copia móvil. [Ejemplos y pruebas de audio](../guias/musica.md).

[El flujo por versión](../guias/flujo.md#producción-local-por-versión) usa [produccion.py](produccion.py) para coordinar las órdenes de cada línea. Para los capítulos narrados, [montaje.py](montaje.py) lee cortes de las voces, mezcla con NumPy, genera subtítulos ASS y exporta con FFmpeg. Las rutas específicas y la dirección de arte quedan dentro de cada agente. El comando `producir.py` termina con `--simular` y deja el envío a cargo de quien verifica la copia.

[pistas.py](pistas.py) prepara las tomas y [exportar.py](exportar.py) verifica las salidas y las huellas de la copia móvil, del máster y de la mezcla sin música cuando corresponde. Para ver las entregas y sus fuentes, abrí la [sala de revisión](../guias/revision.html).

## Integración desde Python

Desde la raíz de REALS, el agente marca como `FINALIZADA` una revisión autorizada al llamar a la función siguiente. **La llamada inicia el envío real a los dos chats.** Para una prueba local, usá el [ejemplo con `--simular`](../guias/flujo.md#revisión-privada).

```python
from envios.telegram import finalizar

finalizar(agente, archivo, titulo)
```

- `agente` es el nombre de la carpeta de la línea, por ejemplo `roblox-ia`.
- `archivo` es la ruta al MP4 dentro de `agentes/<agente>/resultados/`.
- `titulo` identifica el episodio y la versión. El módulo añade el nombre del agente al comienzo.

Guardar un archivo no activa la entrega. El [compresor](compresion.py) prepara copias móviles de hasta 720p y 22 MB sin reemplazar el máster. Para leer las respuestas a los botones, ejecutá `python -m envios.telegram atender` desde la raíz. Agregá `--asistente` para las correcciones y la recuperación automática de subidas. Consultá el [procedimiento del bot](../guias/bot.md) para verificar los estados.

## Correcciones desde Telegram

[correcciones](correcciones/__init__.py) localiza la revisión por huella, calcula el cuadro visible, valida el plan de [Codex](correcciones/codex.py) y reserva una versión nueva. El motor de cada agente recibe únicamente sus datos de edición. Para la voz se utiliza el [MCP de ElevenLabs](correcciones/mcp_voz.py) mediante [Codex App Server](correcciones/servidor.py). Consultá la [guía de activación y recuperación](../guias/correcciones.md).

Para las cuatro series nuevas, [series.py](correcciones/series.py) separa la versión de revisión de la edición fuente. Cada módulo local `reals/edicion.py` inscribe sus originales y ejemplos. Su `reals/retoques.py` mapea cortes, materiales y cambios de escena. [editar_serie.py](correcciones/editar_serie.py) orquesta [voz](correcciones/locucion_series.py), [mezcla y títulos](correcciones/mezcla_series.py), [cámara](correcciones/camara_series.py) y exportación. El motor recibe un plan validado. Los datos del bot quedan en el receptor.

## Compatibilidad

Desde la raíz siguen disponibles los comandos históricos de Telegram como `python -m reals.telegram` y `python -m reals.clave_telegram`, además del simulador `python -m reals.aprobacion`. También se conserva el acceso a los comandos de producción del [paquete de Roblox IA](../agentes/roblox-ia/reals/). Las líneas nuevas mantienen su propia entrada, sus dependencias y su directorio de ejecución.

## Verificación sin envíos

Desde la raíz, ejecutar las pruebas comunes. Los ejemplos de generación, las dependencias y las pruebas adicionales de Roblox se ejecutan desde la carpeta de ese agente. Las suites sustituyen los servicios externos por pruebas locales. La [prueba de estructura](tests/test_estructura.py) exige que cada agente conserve las ocho guías de la plantilla. En una copia con Git también verifica las exclusiones con y sin distinción entre mayúsculas y minúsculas.

```powershell
python -B -m unittest discover -s reals/tests
python -B -m envios.telegram atender --asistente --simular
foreach ($a in 'historias-ia','minecraft-ia','anime-tech-ia','ascii-ia') {
    Push-Location -LiteralPath "agentes/$a"
    try { python -B -m unittest discover -s tests } finally { Pop-Location }
}
Push-Location -LiteralPath agentes/roblox-ia
try {
    python -B -m unittest discover -s tests
    python -B -m unittest discover -s ops -p 'test_*.py'
    python -B -m reals.visor --verificar
} finally {
    Pop-Location
}
```

Para la prueba de reproducción en el navegador, el agente necesita sus dependencias, Chrome y los medios locales. Desde `agentes/roblox-ia/` usá `node visor/verificar.cjs`. La guía [de recursos](../agentes/roblox-ia/recursos/README.md) distingue lo que se entrega por Git de lo que debe estar en el equipo.

[Inicio](../README.md) · [Colaboración](../guias/repositorio.md)
