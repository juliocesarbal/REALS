# REALS · Agentes de video con IA

**[Arquitectura y diseño](ARQUITECTURA.md)** · [Envíos por Telegram](envios/telegram/README.md) · [Guía del bot](guias/bot.md) · [Corregir desde Telegram](guias/correcciones.md)

Cada tipo de video tiene su propia carpeta, guías, fuentes, producción y resultados. El equipo comparte los criterios de archivo y la revisión privada. Para trabajar en una temática, empezá por su carpeta.

| Agente | Estado | Qué contiene |
|---|---|---|
| [Roblox IA](agentes/roblox-ia/README.md) | Dos episodios terminados · investigación en pausa | Historias 3D de bloques, motor, voces, [visor local](agentes/roblox-ia/index.html) y [184 fichas](agentes/roblox-ia/fichas/README.md) |
| [8 bits IA](agentes/8-bits-ia/README.md) | En diseño | Arte de píxeles, sprites propios, paletas y animación por cuadros |
| [Salud IA](agentes/salud-ia/README.md) | En diseño | Divulgación, trazabilidad de fuentes, privacidad y revisión especializada |
| [Video generativo IA](agentes/generativo-ia/README.md) | En diseño | Referencias, instrucciones por plano, continuidad y presupuesto |

[Flujo común](guias/flujo.md) · [Añadir una temática](guias/repositorio.md) · [Reglas para agentes](AGENTS.md) · [Pendientes](PENDIENTES.md)

## Mapa de carpetas

```text
REALS/
├── agentes/                    Una carpeta por tipo de video
│   ├── roblox-ia/              Piloto y herramientas que ya funcionan
│   ├── 8-bits-ia/
│   ├── salud-ia/
│   └── generativo-ia/
├── envios/telegram/            Entregas, botones, diálogo y cola de correcciones
├── guias/                      Flujo, colaboración y revisión privada
├── reals/                      Integración de Codex, simulador, pruebas y compatibilidad
└── plantillas/agente/          Base vacía para la siguiente temática
```

Dentro de cada agente, `produccion/` reúne el material editable y `resultados/` guarda los archivos generados. Git solo conserva el README de cada carpeta de resultados. Los originales locales viven en `recursos/privados/`. La copia obtenida desde el repositorio no incluye videos, voces, recursos privados ni credenciales.

## Dónde encontrar los episodios

- [Hablar con un humano](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md) reúne la comedia de Julio y Sheyla, el guion, los controles y las copias de revisión.
- [Producción de La última letra](agentes/roblox-ia/produccion/la-ultima-letra/README.md) reúne guion, tiempos de voz y decisiones de la V4.
- [Resultados de Roblox IA](agentes/roblox-ia/resultados/README.md) indica cómo abrir el MP4 con música y la base limpia en el equipo de producción.
- [Envíos por Telegram](envios/telegram/README.md) explica cómo conectar el cierre de un video al bot. La [guía de revisión](guias/bot.md) describe las dos tarjetas privadas. El titular decide y el invitado aporta una opinión independiente.

La publicación automática y el despliegue siguen aplazados. Julio gestionará manualmente la publicación del repositorio privado.
