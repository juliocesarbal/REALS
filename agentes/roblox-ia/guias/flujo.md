# Flujo de Roblox IA

[Guía narrativa](guia-serie.md) · [Índice técnico](README.md) · [Piloto elegido](../produccion/la-ultima-letra/README.md) · [Flujo común](../../../guias/flujo.md)

1. **Elegir la premisa.** Comparar las [fichas](../fichas/README.md) por red e idioma. Atribuir cada desenlace a la versión donde se comprobó.
2. **Escribir y diseñar.** Preparar guion, reglas, personajes propios y pistas visibles en [producción](../produccion/README.md). Mantener el formato vertical y la legibilidad de los rótulos.
3. **Fijar las voces.** Registrar tomas y marcas de tiempo. Ordenar la cámara y las acciones alrededor de las pausas del diálogo.
4. **Montar la escena.** El [adaptador](../reals/motor.py) trabaja sobre una copia aislada del [kit local](../recursos/README.md). Conservar la exportación limpia.
5. **Mezclar y verificar.** Adaptar la intensidad del fondo al nuevo guion. Revisar el video vertical completo y la inteligibilidad de la voz sin perder las señales sonoras.
6. **Revisar en privado.** Una nueva versión solicitada se conserva en [resultados](../resultados/README.md). Cuando sea la mezcla final autorizada, añadir `--finalizar "Nombre del episodio · V2"` a `python -m reals.mezcla`. Tras superar los controles se envía por el [módulo común](../../../envios/telegram/README.md). Omitir esa opción en los borradores. Para la base limpia, `python -m reals.entrega preparar` trabaja en local y `cerrar` solicita la entrega. La publicación está aplazada.

Los ejemplos del motor se ejecutan desde `agentes/roblox-ia/`. Las órdenes del bot se documentan desde la raíz del repositorio. La [lista de pendientes](../PENDIENTES.md) distingue lo realizado de las pruebas futuras.
