# El cielo a sus pies · Cómo mostrar lo que ve el gigante

[Guion](../produccion/el-cielo-a-sus-pies/v01/guion.md) · [Animación](../reals/cielo/escena.mjs) · Consulta del 1 de enero de 2027 UTC.

## La idea

Un guardián de piedra lleva cien años con la mirada fija en el suelo. Lía le describe los fuegos de Año Nuevo hasta que una gota le muestra el cielo en un charco. La fuente que tiene delante el gigante puede hacer lo mismo a otra escala.

- En [El último farol](../produccion/el-ultimo-farol/v02/guion.md) la estrella del vidrio permite reconocer la luz cuando vuelve. Acá la pista es la luna, con tres manchas y la misma orientación invertida cada vez que aparece en el agua. Los cuadros de continuidad de la V3 sirvieron para comparar la escala de personajes y objetos.
- La [ficha portuguesa sobre una familia que no ve el cielo](roblox/fichas/tiktok/pt/07-faz-300-anos-que-ninguem-da-minha-familia-ve-o-ceu.md) aporta la pregunta de escala. La [ficha de la bicicleta](roblox/fichas/youtube/es/03-nadie-tira-su-bici-vieja.md) aporta una limitación que acaba siendo útil. Se consultaron las fichas del catálogo, incluidas sus limitaciones de evidencia.
- Entre las ideas de Año Nuevo se estudiaron un siete desmontable, una foto de familia y la plaza con la fuente. La última permite que el público reconozca la solución antes de que hable el gigante. La primera palabra del guardián demuestra que la promesa de Lía se cumplió.

## Qué se verificó en la web

| Autor y fuente | Evidencia consultada | Decisión de este episodio |
|---|---|---|
| Alex Dudok de Wit, [entrevistas a realizadores de cortos de animación](https://www.cartoonbrew.com/interviews/oscar-animated-shorts-nominees-how-each-film-was-developed-narratively-185074.html), Cartoon Brew, 28 de enero de 2020 | Entrevistas escritas sobre relaciones entre dos personajes, desarrollo del relato y gestos. | Al comienzo Lía le cuenta los colores. Al final él le pide que cierre los ojos y le devuelve el gesto. |
| Walt Disney Animation Studios, [puesta en escena](https://www.disneyanimation.com/process/layout/) | Explicación del proceso de probar lentes, movimientos y continuidad en la escena tridimensional. | Revisar el empuje desde el costado y seguir la caída de la gota antes del cambio al charco. |
| Walt Disney Animation Studios, [iluminación](https://www.disneyanimation.com/process/lighting/) | Texto sobre luz, paleta y contraste para guiar la mirada y acompañar el ánimo. | Separar los azules de la noche y el hielo del rojo del abrigo. Recuperar el dorado del colgante en los ojos del gigante. |
| Nikon, [Taking Pictures of Fireworks](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/taking-pictures-of-fireworks) | Guía escrita y pies de foto que describen referencias de escala y espacio para reflejos. | Reservar el tercio superior para los fuegos y el saludo. Dejar a la vista la torre y los personajes al volver al plano general. |

Las fuentes externas describen métodos y ejemplos. No se usaron sus escenas, modelos, imágenes ni grabaciones. Los tiempos corresponden a la animación de REALS.

## Geometría de la pista

Para un ojo en (0, 5,32, −2,25) y un estallido en (0, 16, 21), reflejar el centro del fuego bajo el agua a y = −16,144. La recta desde el ojo hasta ese punto cruza la superficie a y = −0,072 y z ≈ 3,59. Está dentro del vaso de la fuente. La [cámara del agua](../reals/cielo/fuente.mjs) recalcula el reflejo con el nivel de cada cuadro. Las ondas deforman la imagen hasta la cuenta atrás. El plano de medianoche arranca a los 97,82 s y termina a los 100,09 s.
