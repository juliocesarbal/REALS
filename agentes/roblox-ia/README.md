# Roblox IA · Historias de bloques

[Inicio de REALS](../../README.md) · [Flujo de este agente](guias/flujo.md) · [Recursos](recursos/README.md) · [Resultados](resultados/README.md)

**Piloto terminado · investigación en pausa.** La referencia creativa elegida es **La última letra · V4 con Numbers**. Julio recibió el video y confirmó que a Cova también le llegó. Las tareas abiertas y el punto de reanudación están en [Pendientes y responsables](PENDIENTES.md).

En el equipo de producción · [Ver V4 con música](resultados/La-ultima-letra-V4-Numbers.mp4) · [Base V4 sin fondo](resultados/La-ultima-letra-V4.mp4) · [Abrir el visor local](index.html) · [Guía de la serie](guias/guia-serie.md)

## Dónde está cada cosa

| Trabajo | Documento |
|---|---|
| Decisiones editoriales, sonido, ritmo y entrega | [Guía de la serie](guias/guia-serie.md) |
| Guion, voces, personajes, animación y costes del piloto | [Producción de La última letra](produccion/la-ultima-letra/README.md) |
| Música aportada por Julio y tiempos de la mezcla | [Ficha de Numbers](produccion/musica/numbers-v4.md) · [Otras versiones](produccion/musica/README.md) |
| Aprobación de Julio y opinión independiente de Cova | [Envíos comunes](../../envios/telegram/README.md) · [Bot privado](../../guias/bot.md) |
| Muestra por plataforma e idioma | [184 fichas en Markdown](fichas/README.md) · [Criterios](investigacion/README.md) |
| Historias repetidas, alcance y comparación de cuentas | [Patrones](investigacion/patrones.md) · [Perfiles](investigacion/cuentas/README.md) |
| Tutorial y métodos de producción | [Video 667FvENLJYs](guias/tutorial-667FvENLJYs.md) · [Cómo se hacen](guias/como-se-hacen.md) |
| Operación del proyecto | [Índice de guías](guias/README.md) · [Reglas de trabajo](AGENTS.md) · [Pendientes](PENDIENTES.md) |

## Qué está funcionando

El piloto usa un aula tridimensional, dos personajes originales, voces de ElevenLabs y subtítulos integrados. Dura 59,63 s a 1080 × 1920 y 30 fps. La base V4 conserva diálogo y efectos. La copia privada lleva el MP3 instrumental que aportó Julio y mantiene en silencio la música durante la contraseña de cinco golpes.

Cuando se envía una nueva revisión con el bot configurado, el titular recibe las opciones de aprobar, esperar o denegar. El invitado recibe un saludo propio y califica el corto. Su opinión aparece en la tarjeta del titular y no cambia la decisión. El receptor depende de que el equipo siga encendido y conectado. No se programaron tareas nocturnas ni se activó la publicación en redes.

## Cómo interpretar el estudio

Se reunieron 441 candidatos y se eligieron diez publicaciones por cada combinación de TikTok, Instagram Reels y YouTube Shorts con español, inglés, portugués, francés e indonesio. El interés regional es Estados Unidos y Brasil para inglés y portugués. Cuando el país no pudo acreditarse, las notas indican el alcance. Los resultados ordenan la muestra local por vistas observadas.

Los cuatro perfiles de referencia aportan 40 posiciones, seis de ellas ya presentes en la selección principal. Quedan 150 fichas principales y 34 adicionales. Una ficha puede basarse en una portada, subtítulos, escenas concretas o una edición comparable. Cada documento identifica el respaldo disponible. Durante la pausa, las fichas Markdown contienen la última revisión escrita. La sincronización del visor y de los archivos de intercambio queda [registrada](PENDIENTES.md).

## Cómo usar esta carpeta

El punto de partida de los comandos de estas guías es `agentes/roblox-ia/`. Desde la raíz de REALS, entrá con `Set-Location -LiteralPath agentes/roblox-ia` en PowerShell o `cd agentes/roblox-ia` en una terminal de Linux. Aquí se encuentran las [dependencias de Python](requirements.txt), el [motor](reals/motor.py), las [pruebas del agente](tests/), el [diagnóstico local](ops/diagnostico.py) y el visor. Las herramientas de Telegram y su documentación se comparten en la raíz.

## Archivos privados

La distribución original en `recursos/privados/mi-canal/`, los archivos audiovisuales de `resultados/` y la copia de trabajo de `.local/` se conservan fuera de Git. Los enlaces a video y audio requieren esos archivos locales. Los datos del bot están fuera del proyecto. Nadie debe subirlos al repositorio. El VPS sigue sin verificar y no hubo despliegue ni envío a GitHub.
