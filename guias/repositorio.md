# Cómo colaborar y añadir otra temática

El equipo comparte un repositorio. La **carpeta** identifica el tipo de video y permanece cuando se integra el trabajo. La **rama de Git** sirve para preparar y revisar un cambio. Así, dos personas pueden trabajar en temáticas distintas sin mover el contenido de una a la otra. [Ramas en GitHub](https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-branches).

## Agregar una línea

1. Elegí un nombre corto en minúsculas, con guiones y sin espacios. Ejemplo de carpeta futura · `agentes/aventuras-ia/`. Si el equipo trabaja con ramas, una propuesta para el cambio sería `agente/aventuras-ia`.
2. Copiá [la plantilla completa](../plantillas/agente/README.md) en esa carpeta. El ejemplo siguiente se ejecuta desde la raíz de REALS en PowerShell. Se detiene si el destino ya existe.
3. Cambiá el título, las reglas, las decisiones pendientes y la guía del nuevo flujo. Actualizá su ficha en [el índice general](../README.md), [el directorio](../agentes/README.md) y [los pendientes](../PENDIENTES.md).
4. Cuando exista código, añadí `reals/`, `tests/` y sus dependencias dentro del nuevo agente. Mantené separadas las herramientas que requieran entornos específicos.
5. Para integrar la revisión privada, usá [envios/telegram/](../envios/telegram/README.md) desde la raíz. El agente llama a `finalizar(agente, archivo, titulo)` solo al marcar como `FINALIZADA` una revisión autorizada que superó sus controles. Ese paso inicia el envío automático a los dos chats. Guardar el archivo en `resultados/` por sí solo no lo envía. Probá primero el [ejemplo sin red](flujo.md#revisión-privada).

```powershell
$destino = 'agentes/aventuras-ia'
if (Test-Path -LiteralPath $destino) { throw 'La carpeta ya existe.' }
Copy-Item -LiteralPath 'plantillas/agente' -Destination $destino -Recurse -ErrorAction Stop
```

El ejemplo no crea ramas ni inicia generación. Para la primera integración, conviene que cada persona modifique únicamente su línea y acuerde con la otra quién actualiza las tablas comunes.

## Qué debe viajar a GitHub

| Se conserva en Git | Se queda en el equipo |
|---|---|
| Guías, código, pruebas y plantillas | Videos, voces, música, fotogramas y archivos del editor |
| Investigación escrita, CSV, JSON, subtítulos y parámetros reproducibles | Paquetes descargados, dependencias, modelos locales y cachés |
| Inventario de recursos, procedencia y huellas pertinentes | `recursos/privados/`, `.local/`, archivos de entorno, sesiones y bases de decisiones |
| `resultados/README.md` | Todo el resto del contenido de `resultados/`, incluidas subcarpetas y archivos sin extensión |

El [archivo de exclusiones](../.gitignore) se aplica también a agentes que se agreguen en el futuro. Usá un cliente Git para seleccionar el material del repositorio. Evitá arrastrar la carpeta de trabajo completa al formulario de subida del navegador. Una copia obtenida desde Git recupera las guías y el código. Las producciones privadas deben conservarse en un respaldo independiente.

## Comprobaciones locales antes de la publicación manual

Las siguientes consultas solo leen el estado. La segunda muestra la regla que excluye una ruta, incluso si se trata de un ejemplo. La tercera permite detectar si se registraron archivos privados por otro medio. [Git explica las reglas de exclusión](https://git-scm.com/docs/gitignore) y [el diagnóstico de una ruta](https://git-scm.com/docs/git-check-ignore).

```powershell
git status --short --untracked-files=all
git check-ignore -v --no-index -- agentes/8-bits-ia/resultados/demo/v01/revision.mp4
git ls-files -- ':(glob)**/resultados/**' ':(glob)**/recursos/privados/**' ':(glob)**/.local/**'
```

Una vez que haya archivos bajo control de versiones, la última consulta solo debería encontrar los README directos de las carpetas de resultados. Las reglas de exclusión no retiran archivos que Git ya sigue. El [equipo puede revisar también las indicaciones de GitHub](https://docs.github.com/es/get-started/getting-started-with-git/ignoring-files). Si cambia una clave, renovarla fuera del proyecto.

## Dónde quedaron las rutas anteriores

| Antes | Ahora |
|---|---|
| `salidas/` | [agentes/roblox-ia/resultados/](../agentes/roblox-ia/resultados/README.md) |
| `index.html` y `visor/` | [agentes/roblox-ia/index.html](../agentes/roblox-ia/index.html) y su carpeta `visor/` |
| `agents/` | [Guías comunes](flujo.md) y [guías propias de Roblox IA](../agentes/roblox-ia/guias/README.md) |
| `produccion/`, `investigacion/` y `fichas/` | Las mismas carpetas bajo [agentes/roblox-ia/](../agentes/roblox-ia/README.md) |
| `mi-canal/` y `.local/` | `agentes/roblox-ia/recursos/privados/mi-canal/` y `agentes/roblox-ia/.local/` |
| Bot y configuración de Telegram en `reals/` | [envios/telegram/](../envios/telegram/README.md) para todas las líneas. Los comandos anteriores siguen disponibles desde la raíz |
| Resto de `reals/` y `tests/` | Simulador, pruebas compartidas y compatibilidad en [reals/](../reals/README.md). Motor, visor, adaptador de voz y pruebas propias en Roblox IA |

Las credenciales, los destinatarios privados y la base de decisiones permanecen fuera del repositorio. Consultá el [procedimiento del bot](bot.md) para configurar el acceso y verificar las entregas.
