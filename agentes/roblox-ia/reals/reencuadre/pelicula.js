// Adaptador del aula. El texto nuevo guía la boca y los subtítulos, incluso cuando
// deja de contener una palabra que en el guion original marcaba un cambio de plano.
import {Pelicula as Base} from './pelicula-base.js';
import {instalar} from './reencuadre.js';

export class Pelicula extends Base {
  constructor(mundo, guion, voz) {
    super(mundo, guion, voz);
    if (Math.round(this.dura * 30) !== voz.cuadros) throw Error('Cambió la duración del episodio.');
    instalar(this, mundo.nucleo, mundo.quien, voz.ajustes, voz.cuadros);
  }

  _conAnclas(metodo, q, x) {
    const actuales = this.palabras;
    try {
      this.palabras = this.voz.anclas;
      return metodo.call(this, q, x);
    } finally {
      this.palabras = actuales;
    }
  }

  _cuando(q, x) { return this._conAnclas(super._cuando, q, x); }
  _en(q, x) { return this._conAnclas(super._en, q, x); }
}
