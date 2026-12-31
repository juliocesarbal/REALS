import {modeloSaltena} from './saltena.js';

const avatares = new Map();
const contactos = {mapa: 'julio.pelo', llamar: 'sheyla.pelo'};
export const colorAvatar = modo => avatares.get(contactos[modo]) || '#51251c';

function tintes(T, raiz, original, nombre) {
  const base = new T.Color(original);
  const tonos = new Map([[base.getHexString(), 0],
    [base.clone().lerp(new T.Color('#fff'), .045).getHexString(), .17]]);
  // Los mechones agregados por la historia usan otros tonos que los del cuerpo.
  if (nombre === 'julio') {
    tonos.set('49291f', .14);
    tonos.set('40211a', .075);
  }
  if (nombre === 'sheyla') {
    for (const [c, v] of [['9e6c44', .2], ['70432a', 0], ['5a3324', -.1], ['744532', .03],
        ['875534', .14], ['c78c52', .4], ['59321e', -.14], ['78432b', .04],
        ['95613f', .18], ['835036', .1]]) tonos.set(c, v);
  }
  const piezas = new Map();
  raiz.traverse(o => {
    const m = o.material;
    if (!o.isMesh || o.userData.bigote || !m?.color || m.map || !tonos.has(m.color.getHexString())) return;
    if (!piezas.has(m)) {
      // Nunca alterar el material compartido por otras cabezas u objetos del kit.
      piezas.set(m, {material: m.clone(), brillo: tonos.get(m.color.getHexString())});
    }
    o.material = piezas.get(m).material;
  });
  if (!piezas.size) throw Error('No se reconocieron las piezas de pelo del personaje.');
  return color => {
    for (const [enEscena, {material, brillo}] of piezas) {
      if (!color) material.color.copy(enEscena.color);
      else {
        material.color.set(color);
        const hsl = material.color.getHSL({});
        material.color.offsetHSL(0, 0, brillo * Math.max(.018, Math.min(.24, hsl.l + .046)));
      }
    }
  };
}

function visible(o) {
  for (; o; o = o.parent) if (!o.visible) return false;
  return true;
}

export function prepararAspecto(T, escena, ajustes, colores) {
  avatares.clear();
  const objetivos = new Set(ajustes.flatMap(a => (a.aspecto || []).map(x => x.objetivo)));
  if (!objetivos.size) return null;
  const elementos = new Map([...objetivos].map(k => [k, []]));
  const saltenas = [], telefonos = [], insertos = [];
  escena.traverse(o => {
    if (o.userData.saltena) saltenas.push(o);
    if (o.userData.contacto) telefonos.push(o);
    if (o.userData.inserto) insertos.push(o);
    const info = o.userData.cabello;
    if (!info) return;
    const clave = info.nombre + '.pelo';
    if (elementos.has(clave)) {
      const pintar = tintes(T, o, info.base, info.nombre);
      elementos.get(clave).push({o, poner: valor => pintar(colores[valor])});
    }
  });
  if (elementos.has('saltenas')) {
    if (saltenas.length !== 4) throw Error('Cambió la cantidad de salteñas del episodio.');
    const modelo = modeloSaltena(T);
    for (const o of saltenas) {
      const original = o.children.slice();
      const nueva = modelo.clone();
      nueva.visible = false;
      o.add(nueva);
      elementos.get('saltenas').push({o, poner: valor => {
        nueva.visible = valor === 'horneadas';
        for (const parte of original) parte.visible = !nueva.visible;
      }});
    }
  }
  for (const [clave, partes] of elementos) {
    if (!partes.length || (clave === 'julio.pelo' && partes.length !== 2))
      throw Error('No se reconocieron todas las apariciones del elemento solicitado.');
  }
  const previo = new Map();
  return {
    aplicar(valores) {
      for (const [clave, partes] of elementos) {
        const valor = valores.get(clave) || 'original';
        if (previo.get(clave) === valor) continue;
        previo.set(clave, valor);
        for (const parte of partes) parte.poner(valor);
        if (clave === 'julio.pelo' || clave === 'sheyla.pelo') {
          avatares.set(clave, colores[valor]);
          for (const panel of telefonos) {
            if (contactos[panel.userData.contacto] === clave) panel.redibujarContacto();
          }
        }
      }
    },
    visible(clave) {
      return elementos.get(clave).some(parte => visible(parte.o)) ||
        insertos.some(o => contactos[o.userData.modo] === clave && visible(o)) ||
        telefonos.some(o => contactos[o.userData.contacto] === clave && visible(o));
    }
  };
}
