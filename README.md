# REALS · Agentes de video con IA

**Prioridad · [Serie de Minecraft IA](agentes/minecraft-ia/README.md)**. Un reel por vez, hasta tres revisiones abiertas en Telegram. [Guía de las 184 fichas](agentes/minecraft-ia/investigacion/metodo/README.md) · [Orquestación](agentes/minecraft-ia/guias/lotes.md) · [Piloto futuro en el VPS](agentes/minecraft-ia/ops/README.md)

**[Arquitectura y diseño](ARQUITECTURA.md)** · [Envíos por Telegram](envios/telegram/README.md) · [Guía del bot](guias/bot.md) · [Corregir desde Telegram](guias/correcciones.md)

**[Abrir los cinco videos de dos minutos](guias/revision.html)** · [Biblioteca y pruebas de música](guias/musica.md) · [Investigación por canal](guias/referencias.md) · [Ejemplos para ↩️ Responder](guias/correcciones.md#qué-podés-pedir-en-cada-diseño)

Cada tipo de video tiene su propia carpeta, guías, fuentes, producción y resultados. El equipo comparte los criterios de archivo y la revisión privada. Para trabajar en una temática, empezá por su carpeta.

| Agente | Estado | Qué contiene |
|---|---|---|
| [Roblox IA](agentes/roblox-ia/README.md) | Dos episodios terminados · investigación en pausa | Historias 3D de bloques, motor, voces, [visor local](agentes/roblox-ia/index.html) y [184 fichas](agentes/roblox-ia/fichas/README.md) |
| [Historias IA](agentes/historias-ia/README.md) | Deportes · 2 × 120 s | [El tercer golpe V3 · Family Affair](guias/revision.html#el-tercer-golpe) y [La última curva V1](guias/revision.html#la-ultima-curva) · [Guiones de montaña y senderismo](agentes/historias-ia/investigacion/montana-relatos.md) |
| [Minecraft IA](agentes/minecraft-ia/README.md) | Aventura 3D · 120 s | [El último farol V3](guias/revision.html#el-ultimo-farol) · [TikTok](agentes/minecraft-ia/resultados/el-ultimo-farol/final.mp4) · [Otras tres plataformas](agentes/minecraft-ia/resultados/el-ultimo-farol/final_musica.mp4) |
| [Anime Tech IA](agentes/anime-tech-ia/README.md) | Aula de vóxeles · 120 s | [¿Dónde quedó mi dibujo? V2](guias/revision.html#donde-quedo-mi-dibujo) · La RAM explicada con un dibujo y un gato |
| [ASCII IA](agentes/ascii-ia/README.md) | Apertura musical · 120 s | [El tren de la lluvia V1](guias/revision.html#el-tren-de-la-lluvia) · Dos viajeros y un pez dorado bajo la lluvia de código |
| [8 bits IA](agentes/8-bits-ia/README.md) | En diseño | Arte de píxeles, sprites propios, paletas y animación por cuadros |
| [Salud IA](agentes/salud-ia/README.md) | En diseño | Divulgación, trazabilidad de fuentes, privacidad y revisión especializada |
| [Video generativo IA](agentes/generativo-ia/README.md) | En diseño | Referencias, instrucciones por plano, continuidad y presupuesto |

[Flujo común](guias/flujo.md) · [Añadir una temática](guias/repositorio.md) · [Reglas para agentes](AGENTS.md) · [Pendientes](PENDIENTES.md)

## Mapa de carpetas

```text
REALS/
├── agentes/                    Una carpeta por tipo de video
│   ├── roblox-ia/              Piloto y herramientas que ya funcionan
│   ├── historias-ia/           Relatos deportivos de boxeo y ciclismo de montaña
│   ├── minecraft-ia/           Aventura 3D en un mundo de vóxeles
│   ├── anime-tech-ia/          Tecnología con animación de píxeles y vóxeles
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

En `agentes/<agente>/resultados/<episodio>/`, junto a las carpetas de versiones, quedan dos videos de la [misma revisión](guias/flujo.md#revisión-privada). Usá `final.mp4` para TikTok, con voces y efectos sin música, y `final_musica.mp4` para las otras tres plataformas, con la mezcla completa.

La [sala de revisión](guias/revision.html) reúne cinco másteres, copias de Telegram, cuatro mezclas sin música, cortes MP3 y enlaces a los guiones. Se conservan también los [cuatro pilotos](guias/correcciones.md) y la posibilidad de pedir cambios desde su propia tarjeta.

- [Hablar con un humano](agentes/roblox-ia/produccion/hablar-con-un-humano/README.md) reúne la comedia de Julio y Sheyla, el guion, los controles y las copias de revisión.
- [Producción de La última letra](agentes/roblox-ia/produccion/la-ultima-letra/README.md) reúne guion, tiempos de voz y decisiones de la V4.
- [Resultados de Roblox IA](agentes/roblox-ia/resultados/README.md) indica cómo abrir el MP4 con música y la base limpia en el equipo de producción.
- [Envíos por Telegram](envios/telegram/README.md) explica cómo conectar el cierre de un video al bot. La [guía de revisión](guias/bot.md) describe las dos tarjetas privadas. El titular decide y el invitado aporta una opinión independiente.

La [integración opcional de Postiz](envios/postiz/README.md) permite al titular publicar una nueva revisión de Minecraft IA en Instagram, Facebook y YouTube al aprobarla. Se habilita por usuario en el VPS. El despliegue y la publicación del repositorio privado siguen a cargo de Julio.
