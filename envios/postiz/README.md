# Publicar la serie desde Telegram con Postiz

**Una aprobación del titular, un MP4 con música y tres destinos.** La serie de Minecraft IA usa el Instagram, la página de Facebook y el canal de YouTube elegidos en la instancia propia de Postiz. El resto del proyecto mantiene el circuito privado. TikTok y Zernio quedan fuera de esta entrega.

[Preparación del VPS](../../agentes/minecraft-ia/ops/README.md) · [Textos del guion](../../agentes/minecraft-ia/produccion/lotes/prompt.md) · [Receptor](../telegram/README.md)

## Activar una vez

Con el código actualizado, usá la misma cuenta Linux, directorio de usuario y configuración de Codex que usarán el receptor y el productor. Desde la raíz de REALS ejecutá esta única orden con el dominio de la instancia. Requiere Python 3.11 o posterior y Codex CLI con soporte para `http_headers_helper`.

```bash
python3 -B -m envios.postiz activar --url https://TU-DOMINIO/api
```

Buscá **Configuración → Agentes / Dev → API Key** en Postiz. Pegá la clave en la entrada oculta de la terminal. Mantenela fuera del chat, los comandos y el repositorio. La orden también acepta la clave inicial desde `POSTIZ_API_KEY` o la credencial del servicio `postiz.key`. El origen HTTPS tiene que ser el backend de tu instalación de confianza. Nunca agregues la clave a la URL.

1. Consulta [las integraciones activas](https://docs.postiz.com/public-api/integrations/list). Exige un destino inequívoco por cada una de las tres redes. Guarda nombre, proveedor e identificador. Si una cuenta deja de coincidir, el receptor aparta la publicación.
2. Guarda los archivos privados `postiz.json` y `postiz.key` con permisos 0600 en `~/.config/reals/` o bajo `XDG_CONFIG_HOME`. La clave está en texto plano, protegida por los permisos del usuario. Usá una cuenta de servicio sin privilegios y mantené su directorio privado.
3. Añade la entrada `mcp_servers.postiz` a `~/.codex/config.toml` o `CODEX_HOME/config.toml`. Conserva las demás entradas. El [comando de cabeceras de Codex](https://github.com/openai/codex/blob/main/codex-rs/core/config.schema.json) lee la clave local para la autenticación Bearer de [Postiz MCP](https://github.com/gitroomhq/postiz-app/blob/main/libraries/nestjs-libraries/src/chat/start.mcp.ts). La clave no se escribe en TOML, en el historial ni en el prompt. Un proceso de Codex que estuviera abierto puede necesitar reiniciarse para ver el cambio.
4. Codex comprueba el catálogo de herramientas sin iniciar un turno de modelo. Se verifica que existan las operaciones de canales y publicación. Recién entonces se guarda `postiz.activo` asociado al perfil. Repetir la orden verifica el mismo destino y conserva la configuración. Si existe otro MCP con el mismo nombre o una clave distinta, se conserva el anterior.

La activación prepara la cuenta. No instala ni inicia procesos de producción, no crea una segunda escucha de Telegram y no sube videos. El [receptor único y el productor](../../agentes/minecraft-ia/ops/README.md#3-probar-antes-de-dejarlo-en-espera) deben estar ejecutando esta versión del proyecto en esa cuenta. Después de actualizar, reiniciá las instancias anteriores de esos procesos cuando no haya una entrega en curso. El traspaso de Telegram y el piloto supervisado siguen siendo pasos independientes.

## Qué haría el botón

El guionista prepara los textos junto con la historia. El comprobador revisa el gancho, la variedad y los posibles spoilers. El productor valida el MP4 y guarda la ficha junto con la reserva de la tarjeta en la base privada. El titular ve los tres destinos, los textos y el aviso **Aprobar publica ahora en las 3 redes**. Las tarjetas anteriores con la leyenda de revisión privada, las opiniones, las notas y las correcciones sin ficha propia quedan excluidas.

| Acción | Efecto |
|---|---|
| Aprobar esa tarjeta | Guarda la decisión y tres solicitudes únicas en la misma transacción. Libera un lugar de revisión. |
| En espera | Conserva un lugar y mantiene la decisión abierta. |
| Denegar | Cierra esa versión y libera un lugar. |
| Opinión del invitado | Solo informa al titular. |

El receptor vuelve a comprobar la identidad del bot, titular, tarjeta, máster, copia móvil, pista de audio y destinos. Sube una vez `vNN/revision.mp4` con la música autorizada, en bloques y sin ajuste automático. El archivo es vertical de 720 × 1280, 30 fps, 120 s. Usa la [subida de archivo local](https://docs.postiz.com/public-api/uploads/upload-file) y [creación inmediata](https://docs.postiz.com/public-api/posts/create) de la API del mismo servidor. El MCP permite consultar y operar desde Codex. El envío del botón no requiere otra decisión de un modelo.

| Red | Contenido de la versión aprobada |
|---|---|
| [Instagram](https://docs.postiz.com/public-api/providers/instagram) | Un video vertical con el gancho visual en el pie, sin modo de prueba. Admite también Instagram Standalone. |
| [Facebook](https://docs.postiz.com/public-api/providers/facebook) | Video completo en la página, con su propia presentación del conflicto. Postiz usa el tipo de publicación de video. La clasificación final la decide Facebook. |
| [YouTube](https://docs.postiz.com/public-api/providers/youtube) | Video público para público general, título, descripción y entre una y cinco etiquetas. YouTube decide la clasificación como Short. |

El titular confirmó la misma mezcla para los tres destinos, incluida la pista habitual de la serie. Si se cambia de pista o audiencia, revisar el permiso y la configuración antes de aprobar. [YouTube bloquea los Shorts de más de un minuto que tengan una reclamación activa de Content ID](https://support.google.com/youtube/answer/15424877?hl=es). En el piloto comprobá el resultado en cada canal.

## Consultar y pausar

```bash
python3 -B -m envios.postiz comprobar
python3 -B -m envios.telegram estado
python3 -B -m envios.postiz pausar
```

La primera orden consulta la conexión sin escribir publicaciones. La segunda lee el historial local del bot y muestra el estado por destino. La tercera desactiva las nuevas solicitudes del receptor y deja las credenciales y el MCP intactos. Una transferencia ya iniciada puede finalizar. Si pulsás Aprobar en una tarjeta de publicación durante la pausa, Telegram avisa que la decisión no se guardó. Solo las aprobaciones previas a la pausa conservan sus destinos pendientes. Para volver a habilitar, usá la misma orden de activación.

- **En cola** indica que Postiz devolvió un identificador para esa cuenta. **Publicado** indica que Postiz informó `PUBLISHED`. La visibilidad, la clasificación y las reclamaciones de cada plataforma se verifican por separado.
- **Revisar** indica un cambio de cuenta, archivo, acceso o respuesta inesperada. **Sin acuse** indica una creación cuyo resultado se desconoce. Revisá el calendario de Postiz y la cuenta afectada antes de intervenir. Los códigos de rechazo y los resultados ambiguos no provocan reenvíos automáticos. No publiques de nuevo en los otros destinos.
- Al recuperar una base anterior, mantené la publicación en pausa hasta cotejar las decisiones con Postiz. Conservá la base y el máster de cada revisión. Los alias `final.mp4` y `final_musica.mp4` pueden cambiar y no se usan para decidir qué subir.

## Pruebas locales

```bash
python3 -B -m unittest reals.tests.test_activar_postiz reals.tests.test_cliente_postiz reals.tests.test_publicacion_postiz
python3 -B -m unittest discover -s agentes/minecraft-ia/tests -p 'test_textos_redes.py'
python3 -B agentes/minecraft-ia/orquestar.py --simular
```

Se usan credenciales, cuentas y respuestas ficticias. La simulación de cupos termina sin generar contenido ni contactar al bot.
