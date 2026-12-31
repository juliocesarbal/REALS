# Recursos de El tercer golpe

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
