# Flujo específico

[Volver al agente](../README.md) · [Etapas compartidas](../../../guias/flujo.md)

Completá esta tabla con el método propio de la línea. Usá criterios que otra persona pueda comprobar.

| Paso | Qué decidir | Evidencia de que se completó |
|---|---|---|
| Referencias | Qué fuentes sirven y qué se descarta | Registro con enlaces, fecha y límites |
| Guion | Qué cambia en cada plano y cuánto debe durar | Guion y lista de planos |
| Producción | Qué técnica, entradas, herramientas y costes intervienen | Receta reproducible de una muestra |
| Calidad | Qué defecto impediría entregar el video | Resultado de la revisión y versión corregida |
| Revisión | Qué copia queda disponible y para quién | Versión, huella e historial de decisiones |

Para la [entrega privada por Telegram](../../../envios/telegram/README.md), el futuro motor llamará a `finalizar(agente, archivo, titulo)` de `envios.telegram` solo al marcar como terminada una revisión autorizada que haya superado todos sus controles. Los borradores nunca generan envíos.

Si se desarrolla código, documentá en qué carpeta ejecutar cada comando, sus requisitos locales y qué acciones consumen créditos o contactan a terceros.
