# REALS · Agentes de video con IA

**[Arquitectura y diseño](ARQUITECTURA.md)** · [Envíos por Telegram](envios/telegram/README.md) · [Guía del bot](guias/bot.md) · [Corregir desde Telegram](guias/correcciones.md)

Cada tipo de video tiene su propia carpeta, guías, fuentes, producción y resultados. El equipo comparte los criterios de archivo y la revisión privada. Para trabajar en una temática, empezá por su carpeta.

| Agente | Estado | Qué contiene |
|---|---|---|
| [Roblox IA](agentes/roblox-ia/README.md) | Dos episodios terminados · investigación en pausa | Historias 3D de bloques, motor, voces, [visor local](agentes/roblox-ia/index.html) y [184 fichas](agentes/roblox-ia/fichas/README.md) |
| [Historias IA](agentes/historias-ia/README.md) | Piloto V1 · 41,6 s | [El tercer golpe](agentes/historias-ia/resultados/el-tercer-golpe/v01/revision.mp4) · Una finta de boxeo contada en viñetas animadas |
| [Minecraft IA](agentes/minecraft-ia/README.md) | Piloto V1 · 43,4 s | [El último farol](agentes/minecraft-ia/resultados/el-ultimo-farol/v01/revision.mp4) · Un rescate en un valle de bloques con dos voces |
| [Anime Tech IA](agentes/anime-tech-ia/README.md) | Piloto V1 · 44,1 s | [¿Dónde quedó mi dibujo?](agentes/anime-tech-ia/resultados/donde-quedo-mi-dibujo/v01/revision.mp4) · La RAM explicada con un dibujo y un gato |
| [ASCII IA](agentes/ascii-ia/README.md) | Piloto V1 · 20 s | [Flor de señal](agentes/ascii-ia/resultados/flor-de-senal/v01/revision.mp4) · Un vinilo se convierte en lirios al pulso de la [música original](agentes/ascii-ia/resultados/flor-de-senal/v01/musica.wav) |
| [8 bits IA](agentes/8-bits-ia/README.md) | En diseño | Arte de píxeles, sprites propios, paletas y animación por cuadros |
| [Salud IA](agentes/salud-ia/README.md) | En diseño | Divulgación, trazabilidad de fuentes, privacidad y revisión especializada |
| [Video generativo IA](agentes/generativo-ia/README.md) | En diseño | Referencias, instrucciones por plano, continuidad y presupuesto |

[Flujo común](guias/flujo.md) · [Añadir una temática](guias/repositorio.md) · [Reglas para agentes](AGENTS.md) · [Pendientes](PENDIENTES.md)

## Mapa de carpetas

```text
REALS/
├── agentes/                    Una carpeta por tipo de video
│   ├── roblox-ia/              Piloto y herramientas que ya funcionan
│   ├── historias-ia/           Cómic deportivo y explicación de una jugada
│   ├── minecraft-ia/           Aventura 3D en un mundo de vóxeles
│   ├── anime-tech-ia/          Conceptos de tecnología con sprites originales
│   ├── ascii-ia/               Intros musicales de caracteres animados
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
