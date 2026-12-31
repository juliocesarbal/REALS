# Minecraft IA · Reglas de trabajo

Para los capítulos nuevos, apuntá a 120 segundos con música de procedencia registrada. Revisá [el formato vigente](guias/aventura-v2.md) y [los retoques disponibles](guias/retoques.md). Al corregir desde Telegram, usá la edición asociada al mensaje original y conservá sus otras versiones.

Seguí las [reglas de REALS](../../AGENTS.md) y consultá los [pendientes](PENDIENTES.md) antes de modificar este agente. Trabajá en español.

- Esta línea cuenta aventuras breves para pantalla vertical en mundos tridimensionales de bloques. Diseñá la geometría, las texturas, los personajes y el audio de cada episodio. Minecraft identifica la referencia visual que pidió Julio. Evitá extraer modelos, canciones o escenas de juegos y publicaciones de terceros.
- Identificá en cada [fuente](investigacion/README.md) qué se pudo comprobar. Una portada permite evaluar el encuadre. Para describir un movimiento o un desenlace hace falta evidencia de esa secuencia.
- Mantené una acción legible por plano. Definí qué sostiene cada personaje, de qué lado está el peligro y qué cambia al cruzar de una toma a otra. Verificá en la [guía](guias/flujo.md) la sincronía de voz, efectos y subtítulos.
- Conservá en `produccion/<episodio>/` el guion y las marcas. Guardá tomas e intermedios en `resultados/<episodio>/vNN/` y fuentes de acceso restringido en `recursos/privados/`. Excluí medios, dependencias y secretos de Git.
- Frená el cierre si el rescate resulta confuso, falta un personaje u objeto esencial, hay textos tapados o el sonido impide comprender el diálogo. Corregí una revisión cerrada en una versión nueva.
- Registrá primero lo pendiente. Para una entrega autorizada usá el [módulo compartido](../../envios/telegram/README.md) una vez, desde la raíz. El motor local carece de datos del bot. Los ensayos usan `--simular`. Una opinión y una decisión son registros independientes. Ante un acuse incierto consultá el [procedimiento](../../guias/bot.md) antes de volver a intentar.
