# Recursos de Historias IA

## Grabaciones de la edición de 120 segundos

### El tercer golpe · V3

*Family Affair (Radio Edit)*, MP3 de Julio en `privados/musica/family-affair-radio.mp3`. SHA-256 `fa524a592308fe32fff7486231838ca86973397c2b4c20ef762735edda3ab70e`. [Entrada y descensos en las fintas](../produccion/el-tercer-golpe/musica.json) · [Escuchar el corte](../resultados/el-tercer-golpe/v03/el-tercer-golpe.mp3) · [Biblioteca](../../../guias/musica.md). La voz de Carlos y los efectos provienen de la V2.

### El tercer golpe · V2

*Victory of the Swine* · Ragnar Random · [Rock Music for Games, pista 27](https://ragnarrandom.itch.io/rock-music-for-games). El autor publica su grabación con CC0 y declara que se produjo sin IA generativa.

Guitarras y batería con un descenso de 6 dB durante el último amague. Carlos narra el combate. Las tomas son de ElevenLabs v4. Los perfiles permanecen en el archivo privado de la edición.

Original de trabajo en `privados/el-tercer-golpe/v02/victory.ogg`. SHA-256 `fb16ad36fb7700a9a14e98e007f16e7c477f02cd74563c40444a08375e3efb32`. Se conserva también la conversión a MP3 en la carpeta privada y el [corte musical de 120 s](../resultados/el-tercer-golpe/v02/el-tercer-golpe.mp3) en resultados.

### La última curva · V1

*La mañana* · Grieg · Musopen Symphony · [Grabación de Musopen Symphony](https://commons.wikimedia.org/wiki/File%3AGrieg_-_Peer_Gynt_Suite_No._1%2C_Op._46_-_I._Morning_Mood_%28Musopen_Symphony%29.flac). La ficha distingue la obra de Edvard Grieg y la interpretación de [Musopen](https://musopen.org/es/blog/musopen-kickstarter-project-1-complete/). Ambas se identifican como de dominio público.

El ajuste levanta los primeros compases, reserva espacio a la cadena y permite que crezca la orquesta al despejarse la nube. Daniela narra la historia de Lía. Las tomas son de ElevenLabs v4. Los perfiles permanecen en el archivo privado de la edición.

Original de trabajo en `privados/la-ultima-curva/amanecer.flac`. SHA-256 `b667041ee4766e81b77e062e8fb1861c8aae418b4747fb0e3fec1dc0c80e3292`. Se conserva también la conversión a MP3 en la carpeta privada y el [corte musical de 120 s](../resultados/la-ultima-curva/v01/la-ultima-curva.mp3) en resultados.

## Recursos del piloto corto

| Material | Procedencia y comprobación |
|---|---|
| Nico y Darío | [Dibujos articulados propios](../reals/personajes.py). Verificá que Nico mantenga guantes rojos y Darío azules a ambos lados de cada corte. |
| Cuadrilátero y tribunas | [Escenografía generada localmente](../reals/estadio.py). Las cuerdas, el piso y los reflectores deben conservar la profundidad cuando cambia la cámara. |
| Efectos | [Síntesis local](../reals/efectos.py) de ruido filtrado, impactos, resonancias metálicas y reflexiones. Semilla 603. No requiere bancos de sonido ni música externa. |
| Narración | [Texto original](../produccion/el-tercer-golpe/texto.json) de doce intervenciones. Voz Carlos de ElevenLabs v4 a través de MCP. Usá la toma generada para esta versión junto con sus marcas. Una síntesis nueva puede consumir créditos y requiere volver a cronometrar. |
| Música | Fondo instrumental original de Sound para esta historia. Revisá que deje oír el amague, los impactos y la campana. |
| Herramientas | [Dependencias de Python](../requirements.txt) y fuentes Impact y Arial Negrita instaladas en Windows. No redistribuir los archivos de las fuentes. |

El [estudio de referencias](../investigacion/README.md) orienta la puesta en escena. La producción excluye cuadros, música y grabaciones de esas publicaciones. Para reconstruir la V1, restaurá `narrador.mp3`, `narrador.json` y `musica.wav` en `privados/el-tercer-golpe/`. Los [medios generados](../resultados/README.md) solo existen en el equipo de trabajo. Las condiciones de uso de la voz y del fondo requieren revisión antes de difundir el episodio en redes.

[Volver a Historias IA](../README.md)
