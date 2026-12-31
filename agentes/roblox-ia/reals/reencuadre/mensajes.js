// El teléfono y los subtítulos de la oficina comparten las palabras de cada intervención.
const textos = new Map();
const grupos = new Map();

export function registrarMensajes(dialogos) {
  textos.clear();
  grupos.clear();
  for (const d of dialogos) {
    if ([5, 6, 8, 9, 24].includes(d.id)) {
      textos.set(d.id, d.words.map(p => p[0]).join(' '));
    }
  }
}

export function globo(c, id, original) {
  const texto = textos.get(id);
  if (!texto || texto === original.join(' ')) return original;
  if (grupos.has(id)) return grupos.get(id);

  // La burbuja de la cámara admite tres líneas. Cada mensaje de la conversación
  // admite dos. Repartir por anchura conserva las palabras y evita tapar el botón.
  c.save();
  c.font = 'normal 45px "Lilita One",sans-serif';
  const palabras = texto.split(' ');
  const espacio = c.measureText(' ').width;
  const anchos = palabras.map(p => c.measureText(p).width + espacio);
  c.restore();

  let ancho = anchos.reduce((a, b) => a + b, 0);
  let filas = Math.min(id === 24 ? 3 : 2, palabras.length, Math.ceil((ancho - espacio) / 550));
  const lineas = [];
  let inicio = 0;
  while (filas > 1) {
    const meta = ancho / filas;
    let fin = inicio + 1, suma = anchos[inicio];
    while (fin <= palabras.length - filas &&
           Math.abs(suma + anchos[fin] - meta) < Math.abs(suma - meta)) {
      suma += anchos[fin++];
    }
    lineas.push(palabras.slice(inicio, fin).join(' '));
    inicio = fin;
    ancho -= suma;
    filas--;
  }
  lineas.push(palabras.slice(inicio).join(' '));
  grupos.set(id, lineas);
  return lineas;
}
