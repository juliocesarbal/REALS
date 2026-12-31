import * as T from './three.module.js';

// El mismo alfabeto de píxeles se imprime en los objetos del aula y en los títulos.
export function tipografia(letras) {
  const texturas=new Map();
  function rotulo(texto,color){
    const key=texto+'/'+color;
    if (texturas.has(key)) return texturas.get(key);
    const w=texto.length*6+3,h=14;
    const datos=new Uint8Array(4*w*h);
    function punto(x,y,c){
      let i=(x+w*(h-1-y))*4;
      datos[i]=c>>16;datos[i+1]=c>>8;datos[i+2]=c;datos[i+3]=255;
    }
    const puntos=[];
    Array.from(texto).forEach((a,i)=>{
      const b=a.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
      const signo=letras[a]||letras[b];
      if(!signo) throw new Error('Falta el signo '+a);
      const filas=(letras[a]?'0000':'0204')+signo;
      for(let y=0;y<9;y++){
        const bits=parseInt(filas.slice(y*2,y*2+2),16);
        for(let k=0;k<5;k++) if(bits&(16>>k)) puntos.push([2+i*6+k,2+y]);
      }
    });
    for(const [x,y] of puntos)for(let i=-1;i<=1;i++)for(let j=-1;j<=2;j++)punto(x+i,y+j,0x221939);
    for(const [x,y] of puntos)punto(x,y,color);
    const mapa=new T.DataTexture(datos,w,h);
    mapa.colorSpace=T.SRGBColorSpace;
    mapa.minFilter=mapa.magFilter=T.NearestFilter;
    mapa.needsUpdate=true;
    texturas.set(key,mapa);
    return mapa;
  }

  const plano=new T.PlaneGeometry(1,1);
  function placa(padre,x,y,z,texto,escala,color=0xffedba){
    const mapa=rotulo(texto,color);
    const m=new T.Mesh(plano,new T.MeshBasicMaterial({map:mapa,alphaTest:.5}));
    m.position.set(x,y,z);
    m.scale.set(mapa.image.width*escala,mapa.image.height*escala,1);
    padre.add(m);
    return m;
  }
  const overlay=new T.Scene(), visor=new T.OrthographicCamera(0,360,640,0,.1,100);
  visor.position.set(0,0,10);
  const lineas=[0,1].map(()=>{
    const m=new T.Mesh(plano,new T.MeshBasicMaterial({alphaTest:.5}));
    overlay.add(m);
    m.visible=false;
    return m;
  });
  function iniciar(){for(const l of lineas)l.visible=false;}
  function titulo(txt,color=0xffca55,y=65,escala=4,k=0){
    const l=lineas[k],mapa=rotulo(txt,color);
    const s=Math.min(escala,Math.floor(344/mapa.image.width));
    const w=mapa.image.width*s,h=mapa.image.height*s;
    l.visible=true;l.material.map=mapa;
    l.position.set(180+w%2*.5,640-Math.round(y),.1*k);
    l.scale.set(w,h,1);
  }
  function pintar(renderer){
    renderer.clearDepth();
    renderer.render(overlay,visor);
  }
  return {placa,iniciar,titulo,pintar};
}
