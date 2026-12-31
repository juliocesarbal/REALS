# Herramientas compartidas

Este paquete conserva el [simulador](../guias/simulador.md), las pruebas compartidas y la compatibilidad con los comandos anteriores. [envios/telegram/](../envios/telegram/README.md) gestiona los envíos automáticos de revisiones privadas, las decisiones de Julio y las opiniones del segundo chat. Las credenciales y la base real se guardan fuera del repositorio.

## Integración desde Python

Desde la raíz de REALS, el agente marca como `FINALIZADA` una revisión autorizada al llamar a la función siguiente. **La llamada inicia el envío real a los dos chats.** Para una prueba local, usá el [ejemplo con `--simular`](../guias/flujo.md#revisión-privada).

```python
from envios.telegram import finalizar

finalizar(agente, archivo, titulo)
```

- `agente` es el nombre de la carpeta de la línea, por ejemplo `roblox-ia`.
- `archivo` es la ruta al MP4 dentro de `agentes/<agente>/resultados/`.
- `titulo` identifica el episodio y la versión. El módulo añade el nombre del agente al comienzo.

Guardar un archivo no activa la entrega. Para leer las respuestas a los botones, ejecutá `python -m envios.telegram atender` desde la raíz. Consultá el [procedimiento del bot](../guias/bot.md) para verificar los estados.

## Correcciones desde Telegram

[correcciones](correcciones/__init__.py) localiza la revisión por huella, calcula el cuadro visible, valida el plan de [Codex](correcciones/codex.py) y reserva una versión nueva. El motor de cada agente recibe únicamente sus datos de edición. Para la voz se utiliza el [MCP de ElevenLabs](correcciones/mcp_voz.py) mediante [Codex App Server](correcciones/servidor.py). Consultá la [guía de activación y recuperación](../guias/correcciones.md).

## Compatibilidad

Desde la raíz siguen disponibles los comandos históricos de Telegram como `python -m reals.telegram` y `python -m reals.clave_telegram`, además del simulador `python -m reals.aprobacion`. También se conserva el acceso a los comandos de producción del [paquete de Roblox IA](../agentes/roblox-ia/reals/). Las líneas nuevas mantienen su propia entrada, sus dependencias y su directorio de ejecución.

## Verificación sin envíos

Desde la raíz, ejecutar las pruebas comunes. Los ejemplos de generación, las dependencias y las pruebas adicionales de Roblox se ejecutan desde la carpeta de ese agente. Las suites sustituyen los servicios externos por pruebas locales. La [prueba de estructura](tests/test_estructura.py) exige que cada agente conserve las ocho guías de la plantilla. En una copia con Git también verifica las exclusiones con y sin distinción entre mayúsculas y minúsculas.

```powershell
python -B -m unittest discover -s reals/tests
python -B -m envios.telegram atender --asistente --simular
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
