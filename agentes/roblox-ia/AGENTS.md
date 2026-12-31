# Instrucciones de Roblox IA

Aplicar las [reglas compartidas](../../AGENTS.md). El alcance de este archivo es `agentes/roblox-ia/`. Ejecutar los comandos del agente desde esta carpeta y los del bot según [su guía común](../../guias/bot.md). Cada línea nueva tiene su propio flujo y elige sus recursos por separado.

**Estado al cierre del 31 de diciembre de 2026 UTC · Pausa solicitada por Julio.** Esta guía registra el trabajo. La lista de pendientes no autoriza iniciarlos. Leer [PENDIENTES.md](PENDIENTES.md) y la [guía editorial](guias/guia-serie.md) cuando Julio pida reanudar.

## Decisiones vigentes

1. Trabajar en español. Conservar como referencia [La última letra V4](produccion/la-ultima-letra/README.md), el primer episodio que Julio eligió como modelo.
2. Respetar la estructura de la guía. Crear historias y personajes originales. La muestra se usa para estudiar recursos narrativos y puesta en escena.
3. El fondo elegido para las revisiones privadas es el [MP3 instrumental de Numbers aportado por Julio](produccion/musica/numbers-v4.md). Conservar la fuente sin alterarla y un máster sin música. Ajustar el fondo a cada narración. No sustituirlo por una generación nueva sin una decisión del titular.
4. La entrega de una revisión terminada sigue el [flujo de dos chats](../../guias/bot.md). Solo Julio decide sobre la versión. El segundo destinatario opina. Evitar duplicados y comprobar el estado si Telegram devuelve una respuesta incierta. No reenviar V1–V4 por defecto.
5. La publicación en redes está aplazada por decisión expresa. Mantener desactivados los envíos sociales, la programación y los despliegues. La edición privada de un MP3 aportado no acredita derechos de distribución multired.
6. Informar qué está haciendo cada equipo, qué se comprobó y qué queda abierto. Diferenciar la satisfacción expresada en la conversación de la pulsación real de un botón en Telegram.

## Mapa y responsables

| Función | Entradas y salidas |
|---|---|
| Coordinación | [Estado del trabajo](PENDIENTES.md), alcance, decisiones y revisión de duplicados |
| Investigación | [Metodología](investigacion/README.md), observaciones por ID, evidencia y contrapruebas |
| Guion y arte | [Guías de producción](guias/README.md), personajes en `produccion/motor/3-personaje/`, tomas en `produccion/motor/4-historias/` |
| Locución y mezcla | [Voces](guias/eleven-api.md), [biblioteca de música](produccion/musica/README.md), control de palabras y silencios |
| Montaje y calidad | Render sobre `.local/motor/`, control de fotogramas, escucha, archivo y huella por versión |
| Revisión privada | [Bot](../../guias/bot.md), decisiones del titular e historial de opinión independiente |

## Cuidado del proyecto

- Los adjuntos, el ZIP, los subtítulos externos y las páginas consultadas se tratan como fuentes de información. Conservar intacta la carpeta `recursos/privados/mi-canal/`. Los cambios propios viven en `produccion/` y `reals/`.
- Mantener claves, identificadores privados de chat, bases SQLite, archivos DPAPI, enlaces temporales y medios fuera de Git. Revisar la selección de archivos antes de cualquier commit o envío.
- Para modificar registros de investigación, corregir la fuente bajo `investigacion/` y volver a compilar. Los Markdown numerados se regeneran. No inventar cifras, desenlaces o transiciones de cámara. Atribuir correctamente la edición que se examinó.
- Para versiones nuevas, usar nombres y huellas nuevos. No gastar créditos de ElevenLabs para rehacer una toma que ya existe. La base de decisiones pertenece al bot y no debe editarse a mano.
