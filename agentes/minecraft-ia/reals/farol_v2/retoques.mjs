import * as T from '../three.module.js';

// Cada paleta usa la geometría original como máscara. Las sombras internas
// se mantienen aplicando la intensidad propia de cada capa en espacio lineal.
const capas = {
  'nara.pelo': {
    piezas:['cabeza-volumen','ceja-volumen'],
    tonos:{322039:.64, '502b48':1, '72384b':1.34}
  },
  'nara.abrigo': {
    piezas:['torso-volumen','muslo-volumen','hombro-volumen','codo-volumen'],
    tonos:{'15506b':.43,139791:1,'168385':.79,'117b86':.7,'6ee6c3':1.49}
  },
  'nara.bufanda': {
    piezas:['torso-volumen','bufanda-volumen'],
    tonos:{'9a2347':.54,e1304e:1,ff6748:1.34}
  },
  'zorro.pelaje': {tonos:{'ac3325':.5,ea551f:1,'ff8d2e':1.34}},
  'cria.pelaje': {tonos:{c05324:.5,'ef8c39':1,ffbc58:1.34}},
  'farol.luz': {tonos:{ffae38:.7,fff39f:1.4}},
};

function indicesDeColor(objeto,{piezas,tonos}) {
  const piezasColoreadas=[];
  const color=new T.Color();
  objeto.traverse(m=>{
    if(!m.isMesh || (piezas && !piezas.includes(m.name)))return;
    const atributo=m.isInstancedMesh?m.instanceColor:m.geometry.attributes.color;
    if(!atributo)return;
    const registros=[];
    for(let i=0;i<atributo.count;i++){
      color.fromBufferAttribute(atributo,i);
      const factor=tonos[color.getHexString()];
      if(factor!==undefined) registros.push({i,factor,base:color.clone()});
    }
    if(registros.length)piezasColoreadas.push({atributo,registros});
  });
  return piezasColoreadas;
}

function prepararMaterial(objetivo,equipos,decorado) {
  const material=capas[objetivo], superficies=[], emisores=[];
  const guardar=base=>emisores.push({base,original:base.clone()});
  for(const equipo of equipos) {
    if(objetivo==='farol.luz'){
      // El robado, el de la estrella y los tres del sendero son modelos separados.
      for(const farol of equipo.scene.children.filter(n=>n.name==='farol')) {
        superficies.push(...indicesDeColor(farol,material));
        farol.traverse(o=>{
          if(o.isPointLight)guardar(o.color);
          if(o.isSprite)guardar(o.material.color);
        });
      }
    } else {
      const actor=equipo[objetivo.split('.')[0]];
      superficies.push(...indicesDeColor(actor.grupo,material));
    }
  }
  if(objetivo==='farol.luz'){
    for(const {grupo,llama,halo} of decorado.lamparas) {
      superficies.push(...indicesDeColor(grupo,material));
      guardar(llama.color);
      guardar(halo.material.color);
    }
  }
  if(!superficies.length)throw Error('No se encontró el material de '+objetivo);
  let anterior=null;
  return color=>{
    if(color===anterior)return;
    anterior=color;
    const nuevo=color===null?null:new T.Color(color);
    for(const {atributo,registros} of superficies){
      for(const {i,factor,base} of registros){
        if(nuevo)atributo.setXYZ(i,nuevo.r*factor,nuevo.g*factor,nuevo.b*factor);
        else atributo.setXYZ(i,base.r,base.g,base.b);
      }
      atributo.needsUpdate=true;
    }
    for(const {base,original} of emisores)base.copy(nuevo??original);
  };
}

export function clima(nivel,opcion){
  if(!nivel || !opcion || opcion==='original')return nivel;
  return {ninguna:0,suave:.19,fuerte:1}[opcion];
}

export function prepararRetoques(plan,equipos,decorado) {
  const editores=new Map();
  for(const {objetivo} of plan){
    if(objetivo!=='lluvia.intensidad'&&!editores.has(objetivo)){
      editores.set(objetivo,prepararMaterial(objetivo,equipos,decorado));
    }
  }
  return t=>{
    const cuadro=Math.round(t*30);
    const estado=new Map();
    for(const cambio of plan){
      if(cuadro>=cambio.inicio && cuadro<cambio.fin)estado.set(cambio.objetivo,cambio);
    }
    for(const [id,editar] of editores)editar(estado.get(id)?.color??null);
    return estado.get('lluvia.intensidad')?.valor;
  };
}
