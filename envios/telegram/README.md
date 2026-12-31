# Envíos privados por Telegram

[Arquitectura](../../ARQUITECTURA.md) · [Configuración, permisos y recuperación](../../guias/bot.md) · [Pruebas locales](../../reals/README.md)

Todos los agentes usan este único módulo. Un motor termina sus controles, guarda su versión local y llama a `finalizar`. El bot comprueba la versión y envía la revisión al titular. Cuando Telegram confirma la recepción y hay un invitado configurado, el bot copia el mismo video al segundo chat con un saludo y un menú de opinión propios.

## Probar sin enviar

Desde la raíz de REALS, con el piloto disponible en el equipo, ejecutá esta simulación.

```powershell
python -m envios.telegram finalizar roblox-ia agentes/roblox-ia/resultados/La-ultima-letra-V4-Numbers.mp4 --titulo "La última letra · V4" --simular
```

Devuelve dimensiones, segundos redondeados y huella SHA-256. Esta ruta de prueba termina antes de leer las credenciales, abrir SQLite o contactar a Telegram. La V4 ya se entregó en su momento.

## Responder con una corrección

El titular puede responder al MP4 para ajustar una escena, el guion o la interpretación. En el modo `atender --asistente`, las dudas se resuelven en el chat antes de pasar el pedido a Codex. Las tomas nuevas usan el MCP de ElevenLabs conectado a Codex. La [guía de correcciones](../../guias/correcciones.md) explica cómo configurar y activar el receptor único, qué versiones admite y cómo evitar repeticiones.

```powershell
python -B -m envios.telegram atender --asistente --simular
```

## Integrar un agente

La siguiente función de ejemplo se ejecutaría desde la raíz del proyecto. El motor le pasa la ruta de una versión revisada y la huella que obtuvo al terminarla. Una llamada real a `finalizar` inicia el envío privado. Para verificar la integración sin contacto externo se puede pasar `simular=True`.

```python
from envios.telegram import finalizar

def cerrar_revision(agente, archivo, episodio, version, huella):
    return finalizar(
        agente, archivo, f"{episodio} · {version}",
        sha_esperado=huella,
    )
```

- `agente` identifica la carpeta bajo `agentes/`, por ejemplo `8-bits-ia`.
- `archivo` es una ruta absoluta o relativa al directorio de ejecución. El MP4 debe estar dentro de `agentes/<agente>/resultados/`, sin enlaces a otros destinos. Se aceptan hasta 50.000.000 de bytes. La comprobación del contenedor complementa la revisión de contenido del agente.
- `titulo` identifica episodio y versión. El primer renglón también lo recibe el invitado. El título completo con el prefijo del agente admite hasta 200 caracteres. No incluir datos privados.
- `sha_esperado` vincula el archivo al control técnico del agente. El envío vuelve a verificar la misma huella antes de transmitir.
- Para procesos que no usan Python, invocar `python -m envios.telegram finalizar AGENTE ARCHIVO --titulo "Episodio · V2" --sha256 HUELLA`. Reservar esta orden para el paso final de la producción. Guardar o copiar un MP4 en una carpeta, por sí solo, no lo envía.

## Implementación y operación

| Archivo | Qué controla |
|---|---|
| [despacho.py](despacho.py) | Entrada común, comprobación del archivo, simulación y consulta previa para evitar duplicados. |
| [telegram.py](telegram.py) | Conexión, titular, botones, reserva del envío y registro local. |
| [cambios.py](cambios.py) | Respuestas del titular, vínculo con la revisión, cola, cancelación y recuperación. |
| [modelo.py](modelo.py) y [pedido.py](pedido.py) | Lectura de la configuración de OpenAI, interpretación y validación de referencias. |
| [asistente.py](asistente.py) | Preguntas, trabajo de edición y entrega después de los controles. |
| [simulacion.py](simulacion.py) | Ejemplos de cambios sin credenciales ni acceso a servicios. |
| [opinion.py](opinion.py) | Copia privada al invitado, saludo y opinión independiente. |
| [clave_telegram.py](clave_telegram.py) | Acceso a la configuración local. Los valores quedan fuera de la carpeta. |
| [__main__.py](__main__.py) | Entrada de consola para todo el proyecto. |

`python -m envios.telegram estado` consulta el historial local. `python -m envios.telegram atender` atiende las pulsaciones de ambos chats. Basta un receptor por bot, aunque varios agentes entreguen videos. Los comandos anteriores `python -m reals.telegram` siguen funcionando.

La revisión del titular y la opinión se guardan por separado. Una misma huella entregada al mismo titular y bot conserva su decisión. Si falta un acuse, consultá la [guía del bot](../../guias/bot.md) antes de repetir. Si únicamente se rechazó la copia, se puede recuperar esa copia por separado. Ningún botón publica en redes.
