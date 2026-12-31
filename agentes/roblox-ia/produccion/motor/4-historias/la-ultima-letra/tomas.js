// La última letra · edición vertical. El nombre visible se consume de derecha a izquierda.
// Cada ancla es una frase o una palabra de la grabación, salvo la primera y los silencios.
const det = (punto, alto, sube=0, giro=0, acerca=.06) =>
  ['cerca', [], { punto, alto, sube, giro, acerca, borroso:.001 }];
const rostro = (giro=0, alto=5.65, mira=.72, actor='nico', acerca=.06, sube=.15) =>
  ['cerca',[actor],{alto, giro, mira, sube, acerca, borroso:.014}];
const dos = (giro=0, alto=8.8, mira=.60) =>
  ['dos',['nico','lia'],{alto,giro,mira,borroso:.006,acerca:.055}];
const fx = (nombre, en=0, vol=.22) => ({nombre,en,vol});
const nombres = ['NICO','NIC_','NI__','N___','____'];
const tinta = i => [nombres[i].split('').join(' '),i>2?'rojo':undefined];
const nombre = i => ({piso:nombres[i],pantalla:tinta(i)});
const borra = (i, en) => ({
  piso:[[0,nombres[i-1]],[en,nombres[i]]],
  pantalla:[[0,tinta(i-1)],[en,tinta(i)]],
  sonidos:[fx('chispa',en,.34)]
});
const pulso = [[0,0],[.09,.48],[.31,0]];
const TABLA = [-1.3,6.63,-3.8];
const BANCO = [1.1,2.32,.12];
const MESA = [0,2.23,1.52];
const mesa = {pupitre:true,silla:true,pan:'ambos'};
const vacio = {...mesa,pan:false};
const papel = {...vacio,hoja:1};
const PAN = {x:-1.35,z:-.44,ry:.24};
const NICO = {x:-1.38,z:-.38,ry:.4};
const LIA = {x:1.38,z:-.32,ry:-.42};
const ENTRE = {x:-.04,z:0,ry:.04};
const tramo = (s,inicio,d) => Math.min(1, Math.max(0,(s-inicio)/d));
const curvar = k => k*k*(3-2*k);
const silla = s => ({...mesa,moverSilla:curvar(tramo(s,.17,.61))});
const reencuentro = (s,d,q) => {
  const mano = q.lia.manos[0].getWorldPosition(q.lia.raiz.position.clone()).toArray();
  return {...mesa,silla:false,pan:'izq',mano};
};
const toques = (golpes,lado) => ({
  util:{...vacio,golpes,lado},
  sonidos:golpes.map((g,i)=>fx('nudillo-'+lado,g,[.88,.75,.92][i]))
});
const planos = [
  // El principio muestra el problema antes de revelar el recreo.
  {desde:0, ...nombre(0), camara:rostro(-8,5.65,.72,'nico',.12),
    habla:'nico', nico:{...ENTRE, cara:'apenado',mira:'camara',
      luego:[{en:'cada',cara:'sorprendido',pose:'contar',sube:.22,giro:.12}]}},
  {desde:'1:borra-.07', ...borra(1,.19), camara:det(TABLA,6.85,.1,3,.115),
    falla:[[0,0],[.20,.36],[.33,0]]},
  {desde:'2', ...nombre(2), camara:rostro(14,5.5,.71),habla:[[0,'nico'],['único+.36',null]],
    nico:{...ENTRE,ry:.31,cara:'normal',mira:'camara',
      luego:[{en:'hijo',cara:'apenado',giro:.13,sube:-.09},{en:'único+.27',pose:'taparBoca',dura:.21}]}},
  {desde:'2:y-.12', ...borra(3,.27), luz:'fuerte',tiron:pulso,
    camara:rostro(-7,5.4,.71,'nico',.12,-.45),
    nico:{...ENTRE,cara:'asustado',pose:'pasoAtras',sube:.32,giro:-.08,
      luego:[{en:'sola',pose:'manosCabeza',sube:.04}]}},
  {desde:'3', ...borra(4,'última'), camara:det(TABLA,6.5,.3,-2,.07),
    falla:[[0,0],['última',.45],['última+.32',0]]},
  {desde:'3:todos', pantalla:['¿QUIÉN?','rojo'],camara:['lugar',[],{punto:[0,4,0],alto:9.8,giro:0,acerca:.04}],
    util:vacio,sonidos:[fx('error',0,.19)]},
  {desde:'4', piso:[[0,'____'],['recuerda','NICO']], luz:'calida',
    pantalla:[[0,['¿QUIÉN?']],['recuerda',['N I C O']]],
    camara:det(TABLA,7.15,-.1,0,.11),sonidos:[fx('brillo','recuerda',.24)]},
  // Regreso al principio del día. La primera mentira parece barata.
  {desde:'5', ...nombre(0), camara:rostro(7,6.2,.66), habla:'nico',
    nico:{...ENTRE,pose:'saludar',cara:'contento',mira:'camara',
      luego:[{en:'Nico',pose:'contar',dura:.4}]}},
  {desde:'6', ...borra(1,'o'),camara:rostro(-12,5.67,.71), habla:'nico',
    nico:{...ENTRE,ry:-.13, cara:'normal',sube:.24,
      luego:[{en:'fue',pose:'mirarPiso',cara:'apenado',giro:-.08,sube:-.10},
             {en:'bañado',pose:'parado',mira:'camara'}]}},
  {desde:'7', camara:rostro(16,5.7,.68,'nico',.10,.65),habla:'nico',
    nico:{...ENTRE,ry:.12,cara:'nervioso',mira:'camara',
      luego:[{en:'día',pose:'encoger',cara:'sorprendido'},{en:'agua',cara:'apenado'}]},
    sonidos:[fx('pop','agua',.27)]},
  // La cámara y la mirada dejan espacio para una persona que aún no conocemos.
  {desde:'8', util:mesa,camara:['lugar',['nico'],{alto:10,giro:-3,acerca:.06}],
    nico:{...PAN,mira:'camara',luego:[{en:'maestra',mira:BANCO,cara:'apenado'}]}},
  {desde:'8:silla-.15', util:mesa, camara:det(BANCO,4.55,3.3,-14,.105)},
  {desde:'9', util:mesa,camara:rostro(10,5.8,.71),
    nico:{...PAN,sube:.16,giro:-.31,cara:'sorprendido',
      luego:[{en:'quién',mira:MESA,cara:'apenado'}]}},
  {desde:'9:guardas', util:(s)=>({...mesa,deslizar:.75*curvar(tramo(s,.09,.70))}),
    camara:det(MESA,5.53,4.5,8,.075),sonidos:[fx('paso',.29,.16)]},
  {desde:'10-.1', util:mesa,camara:rostro(-5,5.28,.73,'nico',.04),habla:'nico',
    nico:{...PAN,ry:-.06,cara:'normal',mira:'camara',luego:[{en:'nadie',giro:-.31,sube:.06}]}},
  {desde:'11-.05', ...borra(2,'borró'),camara:det(TABLA,6.25,.05,0,.09),
    tiron:pulso,falla:[[0,0],[.25,.36],[.38,0]]},
  {desde:'12',util:mesa,camara:rostro(11,5.52,.71),habla:'nico',
    nico:{...PAN,cara:'asustado',sube:.22,giro:.08,luego:[{en:'para',mira:MESA,pose:'encoger'}]}},
  // El dibujo, primero entero. Solo después nos acercamos a la niña.
  {desde:'13', util:(s)=>({...vacio,abrir:curvar(tramo(s,.08,.74))}),
    camara:['cerca',[],{punto:[0,2.03,1.47],alto:4.27,fov:62,sube:5.05,giro:104,acerca:.10,borroso:.002}],
    sonidos:[fx('paso',.12,.25)]},
  {desde:'14', util:(s)=>({...vacio,abrir:1,hoja:curvar(tramo(s,.03,1))}),
    camara:det([0,2.78,1.47],5.35,3.85,5,.06),sonidos:[fx('pop',.56,.19)]},
  {desde:'15', util:papel,camara:det([0,3.07,1.55],4.43,.43,0,.04)},
  {desde:'15:y', util:papel,camara:det([.24,2.92,1.55],2.48,.25,-4,.08),
    sonidos:[fx('brillo','niña',.19)]},
  {desde:'16', util:papel,camara:rostro(-6,5.45,.72),habla:'nico',
    nico:{...PAN,cara:'apenado',mira:[0,3.07,1.55],luego:[{en:'mal',cara:'enojado',mira:'camara'}]}},
  {desde:'17', util:mesa,camara:rostro(-4,5.7,.68,'nico',.085,-.47),habla:'nico',
    nico:{...PAN,ry:-.12,cara:'enojado',pose:'contar',mira:'camara',
      luego:[{en:'único',cara:'apenado',pose:'parado',giro:.02,sube:.15}]}},
  {desde:'18', ...borra(3,'perdí'), luz:[[0,'calida'],['perdí','fuerte']],camara:det(TABLA,6.27,.08,-4,.10),
    tiron:[[0,0],[.31,.43],[.68,0]]},
  {desde:'19',util:mesa,camara:rostro(14,5.7,.70,'nico',.105),
    nico:{...PAN,pose:'taparBoca',cara:'asustado',sube:.27,luego:[{en:'ene',sube:.06,giro:-.12,cara:'triste'}]}},
  // Dos golpes llegan del asiento vacío. Tres contestan a la izquierda.
  {desde:'20', util:mesa, camara:rostro(-8,6.8,.63,'nico',.055,.4),
    nico:{...PAN,pose:'mirarPiso',cara:'triste',sube:-.18,giro:.1,
      luego:[{en:'oí',cara:'sorprendido',pose:'parado',mira:[.79,2.14,1.02]}]}},
  {desde:36.8, ...toques([.75,1.10],'der'),camara:det([.79,2.21,1.02],3.42,3.55,-3,.06)},
  {desde:'21', util:mesa,camara:rostro(12,6.28,.67),
    nico:{...PAN,cara:'sorprendido',mira:[.79,2.14,1.02],
      luego:[{en:'pensarlo',pose:'contar',mira:[-.79,2.14,1.02]}]}},
  {desde:39.53, ...toques([.61,.87,1.13],'izq'),camara:det([-.79,2.27,1.02],3.44,3.74,5,.045),
    nico:{x:-1.7,z:.27,ry:.08,cara:'sorprendido',mira:MESA,pose:'apuntar',espejo:true,
      toca:[-.79,2.51,1.02],
      luego:[.61,.87,1.13].flatMap(t=>[
        {en:t-.13,dura:.12,pose:'apuntar',espejo:true,toca:[-.79,2.17,1.02]},
        {en:t+.01,dura:.115,pose:'apuntar',espejo:true,toca:[-.79,2.56,1.02]}
      ])}},
  {desde:'22',util:mesa,camara:rostro(-11,5.45,.71,'nico',.125),
    nico:{...PAN,ry:.1,cara:'sorprendido',giro:.14,sube:-.28,luego:[{en:'nuestra',sube:.09,giro:.18,pose:'taparBoca'}]}},
  {desde:'23-.13',util:mesa,luz:[[0,'fuerte'],['Lía','calida']],
    pantalla:[[0,tinta(3)],['Lía',['L Í A']]],camara:rostro(19,5.46,.71),habla:'nico',
    nico:{...PAN,ry:.33, cara:'asustado',giro:.16,sube:0,luego:[{en:'Lía',cara:'sorprendido',pose:'contar',giro:.36} ]},
    sonidos:[fx('brillo','Lía',.26)]},
  {desde:'24-.12',util:silla,camara:det([1.58,2.22,-.24],5.14,3.06,-10,.06),
    sonidos:[fx('paso',.24,.32),fx('paso',.52,.22)]},
  // El público ve el pan que faltaba. La última letra sigue siendo una sola.
  {desde:'25-.14', util:reencuentro,camara:dos(2,8.46),
    nico:{...NICO,cara:'sorprendido',giro:.42,luego:[{en:'hermana',cara:'contento',mira:'lia'}]},
    lia:{...LIA,cara:'contento',pose:'contar',giro:-.31,luego:[{en:'ahí',giro:.1,sube:-.12}]}},
  {desde:'25:con',util:reencuentro,camara:['cerca',['lia'],{giro:-13,alto:6.10,mira:.61,aLado:-.28,acerca:.06,borroso:.012}],
    lia:{...LIA,pose:'contar',cara:'contento',sube:-.16,giro:.08,
      luego:[{en:'pan',giro:-.22,sube:.0}]}},
  {desde:'26-.12',util:reencuentro,camara:rostro(-24,5.52,.7,'lia'),habla:'lia',
    lia:{...LIA,cara:'apenado',pose:'contar',giro:-.01,sube:.035,
      luego:[{en:'extrañaste',giro:-.19,cara:'normal',sube:.11}]}},
  {desde:'27',util:{...mesa,silla:false,pan:'izq'},camara:rostro(18,5.6,.69),
    nico:{...NICO,cara:'nervioso',giro:.12,sube:.07,luego:[
      {en:'no',pose:'encoger',giro:-.13,sube:.04},{en:'fuerte',pose:'parado',cara:'apenado',sube:.27}]}},
  {desde:'28',pantalla:tinta(3), camara:rostro(-7,5.52,.70,'nico',.135,-.47),
    nico:{...PAN,ry:-.12,cara:'apenado',giro:.05,sube:.15,
      luego:[{en:'miré',sube:.36,giro:-.04,cara:'asustado'}]}},
  {desde:'28:letra',camara:det(TABLA,6.46,.1,0,.105)},
  {desde:'29-.17', util:reencuentro,camara:dos(-7,8.55),habla:'nico',
    nico:{...NICO,x:-1.51,pose:'contar',cara:'triste',giro:.28,sube:-.11,luego:[{en:'Sí',giro:.61,sube:.02}]},
    lia:{...LIA,cara:'normal',pose:'contar',giro:-.53,sube:.04,luego:[{en:'Lía',cara:'apenado'}]}},
  {desde:'30',camara:rostro(18,5.38,.72,'nico',.08),habla:'nico',
    nico:{...NICO,sube:-.17,giro:.3,cara:'triste',luego:[{en:'días',giro:.5,sube:.03}]}},
  {desde:'31-.05', util:reencuentro,camara:dos(2,8.36,.60),habla:[[0,'nico'],[1.88,null]],
    nico:{...NICO,x:-1.51,ry:.46,pose:'contar',cara:'triste',giro:.46,sube:.02,
      luego:[{en:'sabía',cara:'apenado',sube:-.1},{en:'quién+.46',pose:'parado',cara:'contento',sube:.05,giro:.48}]},
    lia:{...LIA,pose:'contar',ry:-.5,cara:'apenado',giro:-.50,sube:.10,
      luego:[{en:'quién',cara:'contento',sube:.01}]},
    sonidos:[fx('brillo','quién+.24',.14)]}
];

export default {
  letra:true, lugar:'salon', personajes:{nico:'nico', lia:'lia'}, cola:.72,
  clave:['mentira','borra','letra','última','olvidan','recuerda','Nico','o','agua',
    'vacía','mitad','nadie','ce','pupitre','dibujo','niña','sonrisa','único','i',
    'ene','dos','tres','contraseña','Lía','hermana','extrañaste','sí','días','quién'],
  tomas:planos.map((plano,i)=>({id:i+1,altura:.737,...plano}))
};
