# Arquitectura de REALS

[Inicio](README.md) · [Agentes](agentes/README.md) · [Envíos a Telegram](envios/telegram/README.md) · [Guía para añadir una temática](guias/repositorio.md)

**Cada agente produce su video. El equipo comparte un único sistema de revisión privada en [`envios/telegram/`](envios/telegram/README.md).** Para cambiar la forma de animar, trabajá dentro de la temática correspondiente. Para cambiar quién recibe las revisiones o qué hacen los botones, consultá el módulo de envíos y su [guía de configuración](guias/bot.md).

## Recorrido de una revisión

```mermaid
flowchart TD
    R["Roblox IA · motor operativo"] --> Q{"¿Superó los controles del agente?"}
    H1["Historias IA · cómic deportivo"] --> Q
    M1["Minecraft IA · aventura de bloques"] --> Q
    A1["Anime Tech IA · explicación en píxeles"] --> Q
    F1["ASCII IA · intro musical"] --> Q
    B["8 bits IA · en diseño"] -.-> Q
    S["Salud IA · en diseño"] -.-> Q
    G["Generativo IA · en diseño"] -.-> Q
    Q -->|No| T["Corregir en el agente"]
    Q -->|Sí| V["MP4 local en resultados del agente"]
    V -->|Prueba o borrador| L["Se queda en el equipo"]
    V -->|Finalizar revisión autorizada| F["envios/telegram · finalizar"]
    F --> H{"¿Qué indica la huella?"}
    H -->|Ya entregada| D["Conservar la decisión anterior"]
    H -->|Sin confirmar| M["Comprobar el chat antes de repetir"]
    H -->|Nueva| P["Video privado al titular"]
    P --> A["Aprobar · En espera · Denegar"]
    P -->|Huella editable| RE["↩️ Responder · solo titular"]
    P -->|Con acuse e invitado configurado| C["Copia privada para opinar"]
    C --> O["Me gustó · Haría cambios · No me convenció"]
    A --> DB[("Decisión local")]
    DB -->|Solo aprobación del titular con ficha de publicación| PS["Postiz · un MP4, tres destinos"]
    O --> OP[("Opinión independiente")]
```

Las líneas discontinuas indican motores en diseño. El menú se actualiza sobre el mismo mensaje. Al cerrar la decisión, el titular puede iniciar una nueva versión si la huella es editable. Las revisiones son privadas salvo en las nuevas tarjetas de Minecraft IA que muestran los tres destinos de [Postiz](envios/postiz/README.md), los textos y el efecto de aprobar. Cada destino tiene su propio acuse.

## Serie de Minecraft IA

El [orquestador local](agentes/minecraft-ia/orquestar.py) conserva una producción por vez y usa [sesiones independientes](agentes/minecraft-ia/guias/lotes.md) para concepto, arte, guion, comprobación y revisión visual. Las [lecciones de las fichas](agentes/minecraft-ia/investigacion/metodo/README.md) quedan dentro de la temática. El [bloqueo por línea](reals/exclusion.py) cubre también producción manual y correcciones. La espera y la memoria editorial residen en el agente.

Telegram mantiene el destino y las decisiones. Cuenta hasta tres revisiones abiertas de Minecraft IA en la transacción de reserva. En espera ocupa un lugar y la opinión del invitado nunca lo libera. El [plan del VPS](agentes/minecraft-ia/ops/README.md) conserva un único receptor. La preparación es local.

## Del mensaje a la siguiente versión

El [modo local de correcciones](guias/correcciones.md) se activa en el mismo receptor de Telegram. Los botones y sus permisos se conservan. La modalidad normal de `atender` sigue disponible. El titular inicia una edición con una respuesta al video.

```mermaid
flowchart TD
    T["Telegram · respuesta del titular"] --> B["Receptor único · mensaje y huella de la revisión"]
    B -->|Petición literal del catálogo de series| LOCAL["Plan local por versión"]
    LOCAL --> V
    B -->|Interpretación libre| D["API de OpenAI · interpretar el cambio"]
    D -->|Faltan datos| P["Pregunta privada"]
    P -->|Aclaración del titular| B
    D -->|Pedido claro| C["Codex CLI · plan de edición"]
    C -->|Duda del editor| P
    C --> V["Validar alcance, tiempo y versión"]
    V -->|Necesita una toma nueva| M["Codex App Server · MCP de ElevenLabs"]
    M --> E["Motor del episodio · nueva versión local"]
    V -->|Imagen o tomas existentes| E
    E --> Q["Control de imagen, sonido, tamaño y huella"]
    Q -->|Superado| F["finalizar · revisión privada en Telegram"]
```

[envios/telegram](envios/telegram/README.md) conoce los chats y mantiene la conversación. [reals/correcciones](reals/correcciones/__init__.py) vincula la huella con un motor instalado, solicita el plan y valida sus límites. Cada agente implementa sus escenas, locución y exportación. Para incorporar otra línea, registrar el módulo local y sus versiones comprobadas, preparar su catálogo de intervenciones y planos y probar su contrato. El texto enviado al bot no elige módulos, rutas, programas ni destinatarios.

## Qué va en cada carpeta

```text
REALS/
├── agentes/
│   ├── roblox-ia/          Piloto, motor, visor y catálogo de historias
│   ├── historias-ia/       Personajes articulados y cámaras del ring
│   ├── minecraft-ia/       Escenas WebGL y modelos de bloques originales
│   ├── anime-tech-ia/      Animación por cuadros y diagramas
│   ├── ascii-ia/           Música, análisis de pulso y geometría de glifos
│   ├── 8-bits-ia/          Diseño de animación por cuadros
│   ├── salud-ia/           Diseño de divulgación y verificación de fuentes
│   └── generativo-ia/      Diseño por planos, continuidad y coste
├── envios/telegram/        Entrega, botones, configuración y consulta de estado
├── guias/                  Procedimientos compartidos
├── plantillas/agente/      Estructura para la próxima temática
├── reals/                  Simulador, pruebas comunes y accesos históricos
├── ARQUITECTURA.md         Este mapa
├── AGENTS.md               Instrucciones compartidas
├── PENDIENTES.md           Estado del equipo y trabajo aplazado
└── README.md               Entrada al proyecto
```

### Dentro de un agente

| Ruta | Criterio de diseño |
|---|---|
| `README.md`, `AGENTS.md` y `PENDIENTES.md` | Alcance, reglas, responsables y decisiones de esa temática. |
| `investigacion/` y `guias/` | Fuentes, evidencia, estilo narrativo y controles de calidad propios. |
| `produccion/<episodio>/` | Guion, parámetros, planes de tomas y decisiones de edición reproducibles. |
| `recursos/` | Inventario y condiciones de uso. Los originales locales se guardan en `privados/`. |
| `resultados/<episodio>/v01/` | Copias locales por versión. Para una corrección usar `v02/`. Se conservan los nombres originales del piloto. |
| `reals/`, `tests/` y dependencias | Se agregan cuando esa línea tiene un motor. El resto del equipo puede trabajar sin instalarlo. |

Los criterios de salud, los sprites de 8 bits y las cámaras de Roblox pertenecen a sus respectivos agentes. Cada motor puede usar sus propias herramientas. La interfaz común recibe un archivo final y su identificación editorial.

## Cómo conectar un motor

1. Crear su carpeta desde la [plantilla](plantillas/agente/README.md) y registrar el método en `guias/flujo.md`. Las [instrucciones de colaboración](guias/repositorio.md) explican cómo separar ramas y carpetas.
2. Guardar una versión nueva en `agentes/<agente>/resultados/<episodio>/v01/revision.mp4`. Comprobar imagen, audio, contenido y permisos según esa línea.
3. En el paso de cierre, llamar una sola vez a [`finalizar(agente, archivo, titulo)`](envios/telegram/despacho.py). El agente puede proporcionar `sha_esperado` para vincular la entrega al archivo que pasó los controles. El [compresor común](reals/compresion.py) conserva el máster y reduce la copia móvil a un máximo de 720p y 22 MB. Las correcciones generan esa copia antes de registrar la versión. La [subida](envios/telegram/subida.py) se recupera sobre la misma tarjeta del titular. El [ejemplo de simulación](envios/telegram/README.md) se ejecuta sin claves ni red.
4. Revisar el acuse del titular y el de la copia por separado. El receptor de botones guarda las decisiones. Si un acuse se pierde, comprobar el estado antes de repetir.

En Roblox IA, [la mezcla](agentes/roblox-ia/reals/mezcla.py) permite marcar la versión final con `--finalizar "Episodio · V2"`. Para la base de voz y efectos, [el empaquetado](agentes/roblox-ia/reals/entrega.py) usa `cerrar`. Ambos llaman al mismo módulo. El visor, la investigación y el render de prueba funcionan por separado.

## Límites y datos privados

- **Git** conserva código, guías, pruebas, índices y parámetros. [Las exclusiones](.gitignore) dejan fuera los medios, los datos privados, los entornos de trabajo y todo lo que haya dentro de cada `resultados/` salvo su `README.md` directo. Una copia de Git requiere restaurar los [recursos privados del motor](agentes/roblox-ia/recursos/README.md) para reproducir el piloto.
- **Telegram** guarda credenciales protegidas e historial de revisión fuera del repositorio. El mismo bot atiende a todas las líneas. Sigue disponible el comando anterior `python -m reals.telegram` para las instalaciones existentes.
- **Compatibilidad** permite ejecutar los comandos históricos de Roblox desde la raíz. Los módulos de producción siguen en `agentes/roblox-ia/reals/`. Los agentes nuevos usan su propia carpeta y el módulo común de envíos.
- **Pendiente** quedan los motores de 8 bits, Salud y Generativo, el despliegue al VPS, la operación nocturna y la validación del primer piloto aprobado en las tres redes. El [estado general](PENDIENTES.md) recoge lo que requiere otra decisión.

[Pruebas sin envíos](reals/README.md) · [Guía del bot](guias/bot.md) · [Flujo editorial](guias/flujo.md)
