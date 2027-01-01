# Qué tomar de los 184 reels

[Catálogo con vistas y fuentes](../roblox/fichas/README.md) · [Selección por episodio](../../reals/lotes/referencias.py) · [Encargo](../../produccion/lotes/prompt.md) · [Cómo se revisa](../../guias/lotes.md)

**La primera imagen promete algo que después cambia de significado.** Es el punto de partida para inventar una historia. El espectador debería poder señalar la pista antes de escuchar la explicación.

## Qué sabemos de cada publicación

Hay 84 registros de TikTok, 50 de Shorts y 50 de Instagram, en cinco idiomas. Las fichas son una selección de publicaciones destacadas, con cifras de fechas y plataformas distintas. Hay 33 duraciones y 24 cifras de comentarios sin registrar. El catálogo no mide retención. Las vistas ayudan a escoger qué estudiar dentro de cada red. No prueban que un recurso haya causado el éxito.

| Evidencia | Lectura por ID | Qué puede usar el equipo |
|---|---|---|
| 35 fichas con observación de video | [Composición y relato](videos.json) | Tratamiento de la imagen observado. Solo 10 tienen momentos cronometrados y 11 describen animación. Una observación parcial no acredita un final. |
| 50 transcripciones de Shorts | [30 en español, inglés y portugués](guiones.json) y [20 en francés e indonesio](giros.json) | Regla, conflicto, indicio y consecuencia según el texto disponible. La imagen queda sin asignar. |
| 82 índices, 13 títulos y 4 descripciones | [99 promesas](promesas.json) | Una fuente de curiosidad. No se atribuye una secuencia al video a partir del título o de otra versión. |

Las 184 lecturas tienen un principio principal. Los más frecuentes son escala y prohibición (23 cada uno), pista (21), vínculo, poder y excepción (16 cada uno), inversión (15), elección (13), perspectiva (12), competencia y plazo (10 cada uno) e intercambio (9). Son categorías editoriales, no estadísticas de rendimiento.

## Seis lecciones que cambian una escena

| Evidencia del catálogo | Qué trasladar al reel propio | Qué tiene que comprobar otro agente |
|---|---|---|
| [La ventana · TikTok, 15,6 M de vistas aprox.](../roblox/fichas/tiktok/es/01-a-todos-los-dejan-salir-menos-a-mi.md) | Un límite obliga a observar. Al volver al mismo encuadre se entiende qué aprendió quien se quedó atrás. | ¿La pista ya estaba a la vista cuando parecía un obstáculo? |
| [El contador de mentiras · Shorts, 36 M aprox.](../roblox/fichas/youtube/en/02-in-this-world-everyone-can-see-your-lies.md) | La señal visible es cierta. La primera interpretación de la señal es injusta. | ¿La acción del segundo personaje explica el error sin añadir otra regla? |
| [La cuenta llega a cero · Shorts](../roblox/fichas/youtube/en/03-he-could-see-how-long-before-everyone-left-his-life.md) | Dejá que la actividad continúe después del plazo. El silencio o la reacción corrigen la expectativa. | ¿Hay tiempo para percibir qué cambió y qué sigue igual? |
| [El duelo · TikTok](../roblox/fichas/tiktok/fr/10-le-perdant-devient-un-meuble.md) | El reglamento permite una forma inesperada de ayuda. Separá en el encuadre a quien sostiene de quien ejecuta. | ¿Se pueden reconocer las dos contribuciones? |
| [La práctica · Shorts](../roblox/fichas/youtube/pt/10-nesse-mundo-seus-desenhos-ganham-vida.md) | Repetí un gesto ensayado en otro contexto. El cambio de lugar explica su utilidad. | ¿La diferencia de resultado se entiende con el mismo objeto? |
| [La segunda oportunidad · Shorts](../roblox/fichas/youtube/fr/03-je-me-suis-reveille-99-ans-trop-tot.md) | Un objeto transferido puede devolverle a alguien la posibilidad de elegir. | ¿El otro toma una decisión propia después de recibirlo? |

## Aplicación en cada episodio

1. Python agrupa títulos, partes, ganchos, enlaces de relato y dos pares de adaptaciones identificadas. Las 184 entradas forman 166 grupos de rotación. Por ejemplo, [la espada en inglés](../roblox/fichas/tiktok/en/09-when-you-turn-13-you-pull-a-sword-out-of-a-lake.md) y [la variante portuguesa](../roblox/fichas/tiktok/pt/05-todo-mundo-puxou-uma-espada-eu-puxei-so-o-cabo.md) descansan juntas. El agrupamiento es una ayuda y puede omitir otras similitudes.
2. Selecciona tres cuentas y grupos distintos. Busca una técnica de historia con giro documentado, una composición con evidencia visual y una promesa de curiosidad. Descarta los grupos de los últimos seis reels y favorece principios distintos, fuentes poco usadas y mayor alcance relativo en su red.
3. Los agentes reciben solo las lecciones necesarias. Conservá el principio al trasladarlo a la geometría disponible. Si una prueba habla de una cifra, por ejemplo, se puede usar una señal observable del objeto. El control editorial rechaza historias copiadas o referencias sin aplicación. Se comparan títulos, aperturas y fragmentos de nueve palabras con el catálogo.
4. El episodio guarda los enlaces a las tres fichas y el control privado registra las lecciones concretas en `referencias.json`. El revisor ve la pregunta de la historia, la apertura y el retorno en el MP4. Una publicación popular nunca autoriza el envío por sí sola.

Al ampliar el catálogo, conservá los originales generados en su propio circuito y agregá aquí una lectura por ID. `orquestar.py --comprobar` detecta faltantes, repeticiones y evidencia incompatible.
