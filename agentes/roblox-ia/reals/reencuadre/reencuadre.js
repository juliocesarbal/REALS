// Se ejecuta dentro del reproductor del episodio, antes de pintar cada cuadro 3D.
// Las capas de rótulos mantienen su cámara ortográfica y su resolución original.
function combinar(tramos, cuadro) {
  const escena = {zoom: 1, x: 0, y: 0, luz: 1, caras: new Map()};
  for (const tramo of tramos) {
    const {ajuste: a, primero, limite} = tramo;
    if (cuadro < primero || cuadro >= limite) continue;
    const borde = Math.min(cuadro - primero + .5, limite - cuadro - .5) * 1000 / 30;
    const u = a.transicion_ms ? Math.min(1, borde / a.transicion_ms) : 1;
    const k = u * u * (3 - 2 * u);
    for (const campo of ['zoom', 'x', 'y', 'luz']) {
      const neutro = campo === 'x' || campo === 'y' ? 0 : 1;
      if (a[campo] !== neutro) escena[campo] += k * (a[campo] - escena[campo]);
    }
    if (a.personaje !== 'ninguno') {
      // Registrar también los ajustes anteriores que queden cubiertos por una revisión nueva.
      const anterior = escena.caras.get(a.personaje);
      escena.caras.set(a.personaje, {tramo, k, anterior});
    }
  }
  return escena;
}

function cara(original, actual) {
  for (let c = actual; c; c = c.anterior) c.tramo.aplicado = true;
  const nombre = actual.tramo.ajuste.expresion;
  if (actual.k === 1) return nombre;
  const previa = actual.anterior?.tramo.ajuste.expresion ??
    (Array.isArray(original) ? original[original[2] < .5 ? 0 : 1] : original);
  return [previa || 'normal', nombre, actual.k];
}

export function instalar(pelicula, nucleo, elenco, ajustes, cuadros) {
  if (!ajustes.length) return;
  const tramos = ajustes.map(ajuste => {
    // Un corte en 72,721 s no debe afectar al cuadro del plano anterior en 72,700 s.
    let primero = Math.ceil(ajuste.desde_ms * 30 / 1000);
    let limite = Math.min(cuadros, Math.ceil(ajuste.hasta_ms * 30 / 1000));
    if (ajuste.hasta_ms === ajuste.desde_ms + 1 || primero >= limite) {
      // Un instante señala el cuadro que se ve, incluso en 33–34 ms.
      primero = Math.floor(ajuste.desde_ms * 30 / 1000);
      limite = primero + 1;
    }
    return {ajuste, primero, limite, aplicado: ajuste.personaje === 'ninguno'};
  });
  let activo;
  for (const [nombre, actor] of Object.entries(elenco)) {
    const poner = actor.poner.bind(actor);
    actor.poner = opciones => {
      const cambio = activo?.caras.get(nombre);
      // La pose, la respiración, el parpadeo y la apertura de boca vienen del diálogo.
      if (!cambio || !actor.raiz.visible) return poner(opciones);
      return poner({...opciones, cara: cara(opciones.cara, cambio)});
    };
  }
  const pintar = nucleo.render.bind(nucleo);
  nucleo.render = () => {
    const r = nucleo.renderer;
    const exposicion = r.toneMappingExposure;
    try {
      // Las luces del aula ya aplicaron los destellos de esta toma.
      r.toneMappingExposure *= activo?.luz ?? 1;
      return pintar();
    } finally {
      r.toneMappingExposure = exposicion;
    }
  };
  const en = pelicula.en.bind(pelicula);
  pelicula.en = t => {
    const cuadro = Math.round(t * 30);
    activo = combinar(tramos, cuadro);
    const cam = nucleo.camera;
    const {zoom, aspect} = cam;
    const vista = cam.view ? {...cam.view} : null;
    const mover = activo.zoom !== 1 || activo.x !== 0 || activo.y !== 0;
    try {
      if (mover) {
        // El plano calcula su óptica normal sobre esta proyección. También los rótulos
        // sujetos al mundo (como las flechas sobre el grupo) usan la cámara ajustada.
        const w = nucleo.ancho, h = nucleo.alto;
        cam.zoom = zoom * activo.zoom;
        cam.setViewOffset(w, h, w * activo.x, -h * activo.y, w, h);
      }
      const resultado = en(t);
      if (tramos.some(a => !a.aplicado && cuadro + 1 >= a.limite)) {
        throw Error('El personaje no actúa en el tramo elegido.');
      }
      return resultado;
    } finally {
      activo = null;
      if (mover) {
        cam.zoom = zoom;
        cam.aspect = aspect;
        cam.view = vista;
        cam.updateProjectionMatrix();
      }
    }
  };
}
