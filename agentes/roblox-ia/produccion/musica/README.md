# Archivo de música

**Fondo elegido para la revisión privada de la serie** · [Numbers de TEMPOREX, V4](numbers-v4.md). La mezcla emplea el MP3 instrumental que entregó Julio. Las dos composiciones de ElevenLabs se conservan para comparar. La selección de un fondo no concede permiso para publicarlo en varias redes.

| Uso | Registro | Audio | Estado |
|---|---|---|---|
| Hablar con un humano | [V1 · Numbers](hablar-con-un-humano-v1.md) | [MP4 de revisión](../../resultados/hablar-con-un-humano/v01/revision.mp4) · [Base sin música](../../resultados/hablar-con-un-humano/v01/voz-efectos.mp4) | Telegram confirmó las dos entregas privadas |
| La última letra | [V4 · Numbers](numbers-v4.md) | [MP4 de revisión](../../resultados/La-ultima-letra-V4-Numbers.mp4) · [Base V4 sin música](../../resultados/La-ultima-letra-V4.mp4) | Referencia del piloto, entregada en privado |
| Base del episodio | [V1 · solo voz y efectos](../../resultados/La-ultima-letra.mp4) | [Voces elegidas](../la-ultima-letra/locucion.json) | Conservada para comparar y mezclar |
| Prueba de piano y cuerdas | [V2 · Dos golpes, tres respuestas](dos-golpes-tres-respuestas.md) | [MP3](../../resultados/musica/Dos-golpes-tres-respuestas.mp3) | Sin seleccionar |
| Prueba de marimba y bajo | [V3 · Secreto a voces](secreto-a-voces.md) | [MP3](../../resultados/musica/Secreto-a-voces.mp3) · [Bucle WAV](../../resultados/musica/Secreto-a-voces-bucle.wav) | Sin seleccionar |
| Referencias | [Gelo Roblox y CusterBloxy](../../investigacion/cuentas/creditos-musica.md) | [Créditos y edición de Numbers](../../investigacion/cuentas/numbers-fuentes.md) | No se comprobó una coincidencia acústica entre los dos TikToks y el archivo aportado |

Las dos pruebas suman 927,2475 créditos según los registros de las generaciones. El campo de centavos suma 18,54495 centavos de USD. Es una equivalencia del proveedor, no una factura ni un cargo adicional comprobado. Las voces se contabilizan aparte.

## Música en las próximas mezclas

[El mezclador local](../../reals/mezcla.py) mantiene *Numbers* de forma predeterminada. Cada nueva versión parte de la voz y los efectos del máster limpio y del archivo musical original. Sobre el fondo aplica una sola vez el **80 % de amplitud** (−1,94 dB). Conserva los silencios y las bajadas bajo el diálogo. Una segunda edición parte otra vez del original. Las revisiones entregadas conservan los niveles de su ficha histórica.

Para probar otra música desde `agentes/roblox-ia/`, indicá el alias de un MP3 instalado en `recursos/privados/musica/` y una salida libre. Estos ejemplos guardan borradores locales.

```powershell
python -B -m reals.mezcla --ficha produccion/musica/hablar-con-un-humano-v1.json --pista family-affair-instrumental --salida resultados/hablar-con-un-humano/pruebas/family-instrumental.mp4
python -B -m reals.mezcla --ficha produccion/musica/hablar-con-un-humano-v1.json --pista original --salida resultados/hablar-con-un-humano/pruebas/numbers.mp4
```

Con `--pista original` o sin seleccionar otro MP3 se usa el fondo de la ficha. Para ver los alias, ejecutá `python -B -m reals.biblioteca` desde la raíz de REALS. La [biblioteca](../../../../reals/biblioteca.py) comprueba la huella de cada pista. El montaje usa el principio de la grabación, a velocidad normal. Para los 120 s de la comedia elegí una pista lo bastante larga. *Tokyo Drift X Gypsy Woman* dura 77,46 s y alcanza para el piloto de 59,63 s.

Antes de aplicar la curva, el mezclador ajusta el tramo del MP3 opcional a −16,9 LUFS, la medida de *Numbers* con la ecualización de la serie. Luego ajusta el nivel durante el diálogo y aplica el 80 %. Junto a cada MP4 queda un informe `.mezcla.json` con archivo musical, SHA-256, ajuste aplicado, factor final, silencios y mediciones de la mezcla completa.

## Cómo registrar otra toma

1. Conservar el MP3 aportado en la biblioteca local. Desde la raíz, `python -B -m reals.biblioteca --instalar` instala los fondos nuevos en las carpetas privadas de cada serie. No guardar direcciones de descarga temporales ni datos de inicio de sesión.
2. Crear un Markdown y un JSON con el mismo nombre base en esta carpeta. Para el texto, seguir la [plantilla](plantilla.md). Conservar la huella, procedencia, alcance del permiso, límites, costo indicado y duración real.
3. Identificar en el guion las líneas que deben quedar limpias y los puntos donde una entrada musical explicaría de más el desenlace. Registrar la curva utilizada y comparar el volumen con el diálogo.
4. Conservar una versión sin música. La aprobación de una mezcla anterior no se hereda. Anotar por separado las decisiones editoriales y las autorizaciones para publicación.

Los ficheros de audio y video viven en la copia de trabajo. Una copia de Git requiere restaurarlos desde el archivo privado para activar los enlaces de escucha y reproducción.
