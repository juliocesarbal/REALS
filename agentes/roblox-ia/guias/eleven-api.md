# Locución con ElevenLabs

**Las [correcciones desde Telegram](../../../guias/correcciones.md) utilizan el MCP de ElevenLabs conectado a Codex por OAuth.** El bot no necesita una clave de ElevenLabs. Los comandos de API directa de esta guía quedan como herramienta manual independiente para guiones nuevos.

> El piloto quedó terminado con dos voces y cinco tomas seleccionadas. Ver el [registro de producción y créditos](../produccion/la-ultima-letra/README.md). No hay generaciones en curso.

Consultado el 31 de diciembre de 2026. El [adaptador](../reals/eleven.py) usa la biblioteca estándar de Python. Su comando predeterminado genera un plan local. Las [pruebas](../tests/test_eleven.py) sustituyen la conexión HTTPS por respuestas simuladas. La integración directa queda sin probar contra una cuenta de pago.

**El piloto ya tiene voz.** Para «La última letra», conservá [la ficha del piloto](../produccion/la-ultima-letra/locucion.json) y los originales privados de `resultados/voces/`. Si vence un enlace de ElevenCreative, recuperá la generación por su ID desde el Flow original. El [conector MCP](https://elevenlabs.io/docs/eleven-creative/mcp) entrega enlaces que duran unas dos horas. Pedir otra interpretación puede consumir créditos de nuevo.

## Qué se paga

- **ElevenCreative MCP** autoriza por OAuth y descuenta créditos del espacio conectado según las condiciones de la aplicación. El descuento del 50 % de la captura indica elegibilidad, canal y vencimiento. Confirmá el importe en el historial del espacio. El proveedor indica un máximo de 1.000 generaciones por usuario en 24 horas móviles para Go, Starter y Creator, independiente del saldo. La API estándar de TTS queda fuera de ese límite concreto. [Condiciones de MCP](https://elevenlabs.io/docs/eleven-creative/mcp).
- **ElevenAPI directa** usa [autenticación propia con `xi-api-key`](https://elevenlabs.io/docs/api-reference/authentication) para el adaptador manual. El [tarifario de API](https://elevenlabs.io/pricing/api) publica USD 0,08 por 1.000 caracteres para los tres modelos admitidos aquí. El plan cuenta los caracteres de la indicación, incluidos espacios y etiquetas. Como referencia, 500 caracteres darían USD 0,04. El cobro depende de la cuenta, la voz y las condiciones vigentes. El cálculo local omite promociones, saldo, impuestos y recargos.
- El [catálogo de modelos](https://elevenlabs.io/docs/overview/models) y la [ruta con tiempos](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) permiten verificar `model_id` y capacidad de TTS mediante `GET /v1/models`. La lista local es una selección. Confirmá antes del primer envío que la voz, el modelo y el formato estén habilitados en ese espacio. Cada canal puede ofrecer modelos, controles y marcas de tiempo distintos. Aun con la misma voz, la duración y la interpretación pueden cambiar.

| Modelo | Uso sugerido | Tope local por toma | Etiquetas de actuación |
|---|---|---:|---|
| `eleven_v4` | Narración dramática y diálogo breve | 10.000 caracteres | Sí |
| `eleven_v3` | Personajes con cambios de intención | 5.000 caracteres | Sí |
| `eleven_multilingual_v2` | Narración continua y estable | 10.000 caracteres | Sin etiquetas |

Para v4, la [ficha de modelos](https://elevenlabs.io/docs/overview/models) anuncia 100.000 caracteres y la [página de precios de API](https://elevenlabs.io/pricing/api) señala 10.000 por solicitud. Se aplica el menor valor para reducir rechazos. Conviene dividir la historia por personaje y giro dramático mucho antes de llegar al tope.

## Preparar y revisar sin gasto

Desde la carpeta del agente, guardá el guion en `.local/guion-api.json` en UTF-8. Este ejemplo usa un identificador ficticio. Antes de aprobar una toma, reemplazalo por el ID de una voz autorizada para el proyecto.

```json
{
  "inicio": {
    "voz_id": "VozEjemplo1234567890",
    "modelo": "eleven_v4",
    "indicacion": "[curious] ¿Qué hacía ese tren en mi cocina?",
    "formato": "mp3_44100_192"
  }
}
```

```powershell
python -B -m reals.eleven .local/guion-api.json
python -B -m unittest discover -s tests -p "test_eleven.py"
```

El plan muestra nombre, modelo, formato, caracteres, costo orientativo, reserva y huella SHA-256. Este paso funciona sin clave ni conexión. Los nombres comienzan con una letra minúscula y admiten letras ASCII minúsculas, cifras, guion y guion bajo, hasta 48 caracteres. Los ID de voz admiten letras ASCII, cifras, guion y guion bajo, de 8 a 64 caracteres. Es una validación local de forma.

- El [formato predeterminado](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) es MP3 a 44,1 kHz y 128 kb/s. Para solicitar 192 kb/s como en el ejemplo se requiere Creator o superior. El programa admite únicamente `mp3_44100_128` y `mp3_44100_192`.
- Escribí las cifras y siglas tal como deben sonar en español. El adaptador deja al modelo detectar el idioma. Multilingual v2 carece del parámetro `language_code`. Usá [etiquetas breves de actuación](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4) como `[softly]` y comprobá el resultado al oído. Su efecto depende de la voz.
- Completá los marcadores antes de planificar. El lector rechaza las llaves de plantilla, el marcado XML, los corchetes incompletos, las solicitudes repetidas y las fichas con `generacion` o `archivo`. Compara cada toma contra las del piloto omitiendo etiquetas y espacios sobrantes. Los cambios de texto, puntuación o mayúsculas pueden eludir esa comparación.

## Envío manual de una sola toma

1. Revisá el guion, la voz, el formato y la huella completa. Comprobá la cuota disponible. El [proveedor permite limitar permisos y crédito por clave](https://elevenlabs.io/docs/api-reference/authentication). Concedé solo el permiso necesario para TTS. Mantené `ELEVENLABS_API_KEY` en el entorno privado del proceso mediante el gestor de secretos del sistema. Evitá ponerla en el guion, el historial del terminal, Git, el chat o el archivo de ejemplo.
2. Cuando quieras pagar una toma, sustituí `HUELLA_COMPLETA` por los 64 dígitos hexadecimales del plan vigente. El siguiente comando **sí puede consumir créditos**.

```powershell
python -B -m reals.eleven .local/guion-api.json --generar HUELLA_COMPLETA
```

3. El proceso reserva `resultados/voces-api/<huella>/` antes de hacer un único `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=…`. Solo transmite `text` y `model_id` en el cuerpo JSON. La [configuración predeterminada de ElevenLabs](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) permite historial. El modo de retención cero requiere Enterprise y deshabilita funciones del historial. Revisá la sensibilidad del guion antes de enviarlo.
4. La red usa HTTPS, espera hasta 120 segundos por operación de socket, rechaza redirecciones y limita la respuesta a 64 MiB. La huella deriva de la ruta y el cuerpo. Cambiar únicamente el nombre de la toma conserva la reserva. Cambiar formato, modelo, voz o texto crea una solicitud distinta que podría cobrarse.
5. Ante timeout, error HTTP, respuesta incompleta o caída del programa, la reserva permanece. Si falta `locucion.json`, tratá el envío como pendiente de verificación. Comprobá uso e historial y recuperá el audio ya creado si existe. Evitá borrar la reserva o reenviar para resolver una duda. Un error de alineación puede dejar el MP3 válido disponible para corregir sus marcas.

La reserva protege dos procesos del mismo almacén. En un VPS usá un único directorio persistente para todo el equipo y conservá sus reservas al desplegar. Un clon Git nuevo en otra máquina carece de ese estado. `resultados/` y `.local/` están excluidos de Git. Revisá aparte los permisos del sistema y cualquier sincronización en la nube.

## Del tiempo de carácter al montaje

La [API con tiempos](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) devuelve `audio_base64` y puede devolver `alignment` y `normalized_alignment`. Se usa la alineación original. Si falta, se acepta la normalizada solo cuando conserva las palabras y la puntuación del guion. Los corchetes de actuación se ocultan manteniendo los índices. Para `[softly] ¿Estás?` se conserva la marca de `¿` hasta el final de `?` y se omite la indicación de actuación.

Se verifican longitudes de las matrices, tiempos finitos y ordenados, palabras sin solapamientos y cierre dentro de la duración estimada del MP3 con 50 ms de tolerancia. La duración se obtiene de las tramas MPEG-1 Layer III de 44,1 kHz. La validación estructural requiere una escucha posterior para detectar silencios, pronunciación y desajustes perceptivos.

| Archivo por toma | Contenido |
|---|---|
| `voz-<prefijo>.mp3` | Audio original sin cambios de velocidad |
| `voz-<prefijo>.words.json` | Lista de objetos con `text`, `type` igual a `word`, `start` y `end` en segundos |
| `voz-<prefijo>.json` | Origen de alineación, duración aproximada, huella y referencias de integridad |
| `locucion.json` | Ficha de una toma, escrita al final para señalar que está completa |

El prefijo son los 16 primeros dígitos de la huella. La referencia `local-…` corresponde al SHA-256 del audio y solo identifica el archivo dentro del proyecto. Para recuperar material del proveedor conservá por separado el registro de su historial.

El formato de la ficha y sus tres archivos se comprueba con `validar_tomas` de [diagnóstico](../ops/diagnostico.py) y el filtro de etiquetas de [sonido](../reals/sonido.py). Para otro episodio hay que reunir los tres archivos de cada toma en un directorio privado común, combinar las fichas en orden de relato y configurar sus propias escenas, cortes, velocidades y pausas. El montaje actual está calibrado para «La última letra». Escuchá las uniones, alineá los subtítulos y verificá cada ancla visual contra la locución final antes de aprobar.
