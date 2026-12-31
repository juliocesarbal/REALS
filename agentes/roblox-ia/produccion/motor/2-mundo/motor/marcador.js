// Una ficha por letra. Cada hueco queda en el mismo sitio, incluso al perder la última.
export function pintarNombre(c, W, H, nombre) {
  if (!/^(NICO|NIC_|NI__|N___|____)$/.test(String(nombre))) return false;
  c.save();
  c.translate(W/2, H/2);
  c.scale(H, H);
  const caja = (x,y,w,h,r,color) => {
    c.beginPath();
    c.roundRect(x,y,w,h,r);
    c.fillStyle=color;
    c.fill();
  };
  caja(-1.57,-.408,3.14,.87,.19,'rgba(14,20,30,.45)');
  caja(-1.57,-.44,3.14,.85,.19,'#fff5da');
  caja(-1.54,-.415,3.08,.80,.17,'#15263a');
  c.textAlign='center';
  c.textBaseline='middle';
  c.font='900 52px Arial,sans-serif';
  for (let i=0; i<4; i++) {
    const x=(i-1.5)*.745, falta=nombre[i]==='_';
    const alerta=nombre==='N___' && i===0;
    caja(x-.34,-.342,.68,.662,.113,falta?'#324259':alerta?'#df6a2e':'#00858d');
    if (falta) {
      caja(x-.175,.105,.35,.057,.028,'#96a9c0');
    } else {
      caja(x-.34,-.342,.68,.586,.113,alerta?'#ffda55':'#69f2e9');
      caja(x-.237,-.31,.24,.024,.012,'#fff8d3');
      c.save();
      c.scale(.01,.01);
      c.fillStyle='#143047';
      c.fillText(nombre[i],x*100,-1);
      c.restore();
    }
  }
  c.restore();
  return true;
}
