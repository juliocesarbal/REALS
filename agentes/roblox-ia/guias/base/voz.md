# Voz, pausas y fondo opcional

**Cierra la interpretación antes de animar.** La entrega útil para montaje reúne una voz editada, tiempos por palabra, subtítulos y una lista de pausas reservadas para acciones. Un cambio de cámara puede reutilizar esos cuatro elementos.

## Elegir y dirigir una toma

1. Graba una lectura provisional del [guion](guion.md) y escucha sin mirar el texto. Anota palabras que se confunden y nombres que necesitan repetición. Si la intención falla, cambia la frase antes de pedir otra interpretación.
2. Para comparar voces usa el mismo pasaje, oculta los nombres, iguala el volumen de escucha y alterna el orden. En «Dos copias» prueba «¡Otra, Lía! Le iba a pedir que sonriera. De mi hermana solo se veían dos hojitas». La primera petición debe sonar presumida y el descubrimiento debe interrumpir esa seguridad.
3. Puntúa cada lectura de 0 a 2 en tres aspectos. ¿Se entiende el nombre a la primera? ¿Se oye el cambio de intención? ¿Queda espacio para la acción? Usa 0 si falla, 1 si requiere repetición y 2 si se entiende al primer pase. Conserva la observación que justifica cada nota.
4. Guarda texto, personaje, versión, duración y origen de cada toma. Para voces generadas, revisa el permiso de uso y el presupuesto antes de la solicitud. La [guía de locución](../eleven-api.md) separa la planificación de los envíos que consumen créditos. Guarda credenciales y audios privados fuera del repositorio.

## Así se montó el piloto

La [ficha de grabación](../../produccion/la-ultima-letra/locucion.json) conserva cinco tomas. Nico narra incluso la pregunta de la maestra. La voz de Lía entra cuando se dirige directamente a su hermano.

| Toma | Interpretación que conviene escuchar | Velocidad aplicada | Pausa posterior |
|---|---|---:|---:|
| `inicio` | Urgencia que se convierte en duda al mencionar a la familia | 1,11× | 0,10 s |
| `nudo` | Humor en el baño, desconcierto al perder la ce | 1,11× | 0,08 s |
| `pista` | Curiosidad, miedo a perder la ene y alivio al reconocer a Lía | 1,08× | 0,32 s |
| `lia` | Una pregunta íntima que deja a Nico elegir | 1,00× | 0,27 s |
| `final` | Amago de broma y respuesta sincera, sin apurar la última frase | 1,02× | 0,00 s |

El [montaje de sonido](../../reals/sonido.py) procesa las tomas a 48 kHz en mono. En `EDIT`, cada terna indica inicio de corte, fin de corte y silencio añadido en segundos de la **toma original**. Luego se aplica `SPEED` y se suma `PAUSE`. Las marcas de palabra se ajustan con las mismas operaciones. Los corchetes de actuación quedan fuera del texto visible.

Con las tomas privadas ya disponibles en `resultados/voces/`, verifica que cada nombre de archivo tenga su MP3, su JSON de generación y su `.words.json`. El comando local `python -m reals.sonido` reconstruye y reemplaza las salidas del piloto. Guarda aparte cualquier edición previa que desees conservar. En `resultados/la-ultima-letra/` quedan `voz.mp3`, `palabras.json` y `subtitulos.srt`. Los efectos se incorporan al grabar la película.

**Para otro episodio**, prepara sus propias rutas, orden, cortes, velocidades y pausas. El argumento `--tomas` solo cambia el directorio de entrada del montaje del piloto. No reutilices cortes medidos sobre una interpretación diferente.

## Los cinco golpes son parte del diálogo

La tabla combina la voz editada con los instantes de [tomas.js](../../produccion/motor/4-historias/la-ultima-letra/tomas.js). Los tiempos se cuentan desde el inicio del episodio.

| Pausa entre palabras | Impactos programados | Qué se debe oír |
|---|---|---|
| 37,415–38,340 s | 37,550 y 37,900 s | Dos golpes secos tras «mesa», procedentes del lugar vacío. |
| 40,044–41,041 s | 40,140, 40,400 y 40,660 s | Tres golpes de Nico antes de reconocer la contraseña. |

Si sustituyes una toma, vuelve a medir ambos huecos. Los planos de los golpes empiezan en segundos absolutos. Suma a cada inicio el tiempo local de cada impacto y comprueba que el último sonido se extinga antes de la siguiente palabra. Mueve juntos sonido, anillo y mano.

## Comparar con y sin música

Conserva la mezcla de voz y efectos. Para una variante con fondo, consulta [Derechos de música](../derechos-musica.md) y registra la pista y los destinos previstos. Prueba un acompañamiento tenue sin ataques que parezcan nudillos. Atenúalo antes de «mesa» y mantenlo bajo durante ambas series. Deja espacio a la pregunta de Lía y a la respuesta final.

- [ ] En el altavoz de un teléfono a volumen bajo se distinguen «ce», «i», «ene» y «Lía».
- [ ] Sin imagen y sin conocer la clave, otra persona puede repetir la llamada y la respuesta por separado. Si cuenta un golpe de más, silencia primero el fondo en ese tramo.
- [ ] A igual volumen de voz, la versión con música permite entender la misma frase final y conserva la [duración](duracion.md) de la versión base.
- [ ] Revisa el MP4 exportado con auriculares y en mono. Escucha las cuatro uniones, busca sílabas cortadas y comprueba que los subtítulos no muestren indicaciones de actuación.
