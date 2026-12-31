import * as T from './three.module.js';
import {personaje} from './reparto.js';
import {michi,equipo,ram,ssd,juguete} from './equipo.js';
import {cuarto,torre,biblioteca,universo,consola,aura,grupo} from './escenario.js';
import {casilleros,postal,libro,pixeles,procesador,aplicaciones,impulso,sat,mez,suave} from './utileria.js';
import {tipografia} from './rotulos.js';

const {min,max,cos,sin,PI}=Math;
const oro=0xffca4b, crema=0xfff6d9, menta=0x72ffdc, rosa=0xff829f;
const vocal={6:2,11:1,16:3,20:4};
const limpiar=txt=>txt.toLowerCase().replace(/[^a-záéíóúñ]/g,'');

export function marcas(timing){
  if(timing.frases.length!==24)throw Error('La secuencia del aula necesita 24 intervenciones.');
  const f=[null,...timing.frases];
  const lista=f.map((frase,n)=>{
    if(!n)return [];
    const corte=f[n+1]?.inicio??timing.duracion;
    return timing.palabras.filter(p=>p.start>=frase.inicio-.025&&p.start<corte-.025);
  });
  return t=>{
    const n=f.findLastIndex((a,i)=>i===1||i>1&&t>=a.inicio);
    const {inicio,fin}=f[n];
    const p=sat((t-inicio)/(fin-inicio));
    const palabra=(texto,i=0)=>{
      const r=lista[n].filter(w=>limpiar(w.text)===texto)[i];
      if(!r)throw Error('Falta el anclaje '+texto+' en la frase '+n);
      return r.start;
    };
    const habla=lista[n].some(w=>t>=w.start-.025&&t<w.end+.016);
    return {n,p,palabra,habla,inicio,fin};
  };
}

function iluminacion(scene){
  const cielo=new T.HemisphereLight(0xffedfc,0xe3a8b4,1.62);
  const clave=new T.DirectionalLight(0xfff0d5,1.93);
  const rebote=new T.DirectionalLight(0xffb876,1.65);
  const relleno=new T.DirectionalLight(0x96c8ff,.86);
  clave.position.set(-3.5,6.4,4.5);
  rebote.position.set(2.6,3.1,-3);
  relleno.position.set(3,.7,2);
  clave.castShadow=true;
  clave.shadow.mapSize.set(1024,1024);
  Object.assign(clave.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.1,far:19});
  clave.shadow.normalBias=.013;
  clave.shadow.bias=-.00035;
  clave.shadow.radius=1.2;
  const pc=new T.PointLight(0x94edff,.56,1.86,1.5);
  pc.position.set(.38,1.52,.19);
  scene.add(cielo,clave,rebote,relleno,pc);
  return (digital,encendida)=>{
    cielo.color.set(digital?0xe6ddff:0xfff3f7);
    cielo.groundColor.set(digital?0xc597de:0xffb49b);
    clave.color.set(digital?0xe2eeff:0xfff0d5);
    rebote.color.set(digital?0x74fafa:0xffad6b);
    rebote.intensity=digital?2.46:1.67;
    pc.intensity=encendida?.56:0;
    scene.background.set(digital?0x261c52:0xbc7fa0);
    scene.fog.color.set(digital?0x372667:0xeaadab);
    scene.fog.near=digital?3.9:5.5;
    scene.fog.far=digital?20:27;
  };
}

function ruta(root){
  const g=grupo(root);
  const material=new T.MeshBasicMaterial({color:menta});
  const destellos=Array.from({length:16},()=>{
    const m=new T.Mesh(new T.BoxGeometry(.06,.06,.06),material);g.add(m);return m;
  });
  return {root:g,animar(t,{de,a,vel=1}){
    destellos.forEach((d,i)=>{
      const u=(i/16+t*vel)%1;
      d.position.set(...de.map((v,k)=>mez(v,a[k],u)));
      d.scale.setScalar(.23+.9*u);
      d.rotation.set(t*2,t*4,t);
    });
  }};
}

export function crear({width,height,timing,letras,retoques}){
  const renderer=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setSize(width,height,false);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.autoClear=false;
  const escena=new T.Scene();
  escena.fog=new T.Fog(0,5,20);
  escena.background=new T.Color();
  const cam=new T.PerspectiveCamera(46,width/height,.028,65);
  const luz=iluminacion(escena);
  const fondos=[cuarto(escena),torre(escena),biblioteca(escena),universo(escena),consola(escena)];
  const elenco=Array.from({length:5},(_,i)=>personaje(T,i,retoques));
  const tip=tipografia(letras);
  const gato=michi(T), pc=equipo(T), tecla=juguete(T);
  const disco=ssd(T), memoria=ram(T);
  const tarjetas=[postal(escena),postal(escena)];
  const estante=libro(escena), cuadro=pixeles(escena), cajones=casilleros(escena,tip);
  const cpu=procesador(escena,tip), programas=aplicaciones(escena);
  const golpe=impulso(escena), puntos=ruta(escena);
  const todos=[...elenco,gato,pc,tecla,disco,memoria,...tarjetas,estante,cuadro,cajones,cpu,programas,golpe,puntos];
  todos.forEach(o=>escena.add(o.root));
  const reloj=marcas(timing);
  const titulo=tip.titulo;
  const eqX=.27,eqY=.85,eqZ=-.145;
  const brillo=aura(escena,0,0,0,1,menta,.48);

  function frame(t){
    const {n,p,palabra,habla,inicio,fin}=reloj(t);
    const desde=texto=>t-palabra(texto);
    const rango=(a,b)=>suave(t,a,b);
    const voz=vocal[n]??0;
    const ambiente=n<=3||n===4&&desde('entrar')<0||n>=22?0:
      n===9?2:n>=10&&n<=14?3:n>=15&&n<=18?4:1;
    let pantalla=false;
    for(const o of todos)o.root.visible=false;
    fondos.forEach((f,i)=>{f.root.visible=i===ambiente;if(f.root.visible)f.animar(t);});
    tip.iniciar();
    brillo.visible=false;
    function poner(o,x,y,z,tam=1,giro=0,op={},inclinacion=0){
      o.root.visible=true;
      o.root.position.set(x,y,z);
      o.root.scale.setScalar(tam);
      o.root.rotation.set(inclinacion,giro,0);
      o.animar(t,op);
      return o.root;
    }
    function actriz(i,x,z,pose='habla',giro=0,mirada=0,inclina=0,extra={}){
      return poner(elenco[i],x,ambiente===1||ambiente>2?-.021:.019,z,1,giro,
        {pose,habla:i===voz&&habla,mirada,inclina,...extra});
    }
    function gesto(umbral,a,b){
      return t<umbral?{pose:a}:{pose:b,poseAnterior:a,pesoPose:sat((t-umbral)/.16)};
    }
    function monitor(bigotes,energia=true,op={}){
      poner(pc,eqX,eqY,eqZ,1,0,{bigotes,energia,...op});pantalla=energia;
    }
    function luzPunto(x,y,z,tam,c=menta){
      brillo.visible=true;
      brillo.position.set(x,y,z);
      brillo.scale.setScalar(tam);
      brillo.material.color.set(c);
    }
    function chispa(x,y,z,delta,tam=1){
      if(delta>=0&&delta<.49)poner(golpe,x,y,z,tam,0,{p:delta/.49});
    }
    function plano(x,y,z,distancia,ang=0,picado=0,fov=46,roll=0){
      const d=distancia*cos(picado);
      cam.position.set(x+d*sin(ang),y+distancia*sin(picado),z+d*cos(ang));
      cam.lookAt(x,y,z);
      cam.rotateZ(roll);
      cam.fov=fov;
      cam.updateProjectionMatrix();
    }
    function primerPlano(indice,offset=0,angulo=0){
      const o=elenco[indice].root.position;
      plano(o.x+offset,1.22,o.z+.15,2.81-.22*p,angulo+.075*(p-.5),.025,48);
    }
    function paneles(bigotes,energia=true){
      poner(disco,-.607,.93,.29,.70,.075,{energia});
      poner(memoria,.607,.94,.29,.451,-.075,{energia});
      poner(tarjetas[0],-.615,1.54,.35,1.06,.08,{bigotes:0});
      if(energia)poner(tarjetas[1],.615,1.54,.35,1.06,-.08,{bigotes});
    }
    function damas(fase){
      for(let k=0;k<5;k++){
        const slot=[0,1,-1,2,-2][k];
        const h=slot<0?-.015:.015;
        actriz(k,1.0*slot,2.2-Math.abs(slot)*.43,k===0?'explica':fase>.42?'saluda':'feliz',
          -slot*.112,.02+.14*sin(t+k),h);
      }
    }

    if(n===1){
      monitor(0);
      actriz(0,-.53,1.25,'sorpresa',.21,.18,-.015);
      poner(gato,.98,.85,.45,1,-.31,{pose:'maulla'});
      if(t<timing.palabras[0].end){
        plano(-.52,1.33,1.37,2.6-.52*p,-.11+.23*p,.052,48,-.025);
      }else{
        plano(.98,1.22,.52,1.9-.31*p,.32-.48*p,.065,46);
      }
      titulo('¿MIS BIGOTES?',oro);
    }else if(n===2){
      const pata=desde('pata'),apaga=desde('apagó'),boton=desde('botón');
      const q=suave(apaga,-.115,0);
      monitor(2,apaga<0,{tecla:q});
      const avance=suave(pata,-.77,-.24);
      poner(gato,eqX+.806+.51*(1-avance),.85+.19*sin(avance*PI),eqZ+.295,1,0,
        {pose:pata<-.48?'salta':'pisa',presion:q});
      if(pata<-.72){
        plano(.29,1.52,-.08,4.17-.48*p,-.31+.37*p,.065);
        titulo('EL DIBUJO',crema);
      }else if(boton<-.18){
        plano(1.027,1.137,.309,1.71-.39*suave(pata,-.74,.72),-.51+.08*sin(t),.44);
        titulo('LA PATA',oro);
      }else if(apaga<.23){
        plano(.81,.948,.361,.65+.29*suave(apaga,-.23,.19),-.32,.65,50);
        chispa(.793,.94,.347,apaga,.39);
        titulo('EL BOTÓN',rosa);
      }else{
        plano(.4,1.496,.01,4.15,-.19,.078);
        titulo('APAGADA',rosa);
      }
    }else if(n===3){
      const arranca=desde('prendí'),falta=desde('bigotes');
      monitor(0,arranca>=0);
      poner(gato,1.45,.85,.179,1,-.47,{pose:'reposo'});
      const q=suave(falta,-.36,.16);
      if(falta<.71){
        plano(.31,1.529,-.056,4.09-.79*q,.15-.225*p,.015);
        titulo(falta>=0?'NI UNO':'MICHI.PIX',falta>=0?rosa:crema);
        chispa(.35,1.34,.028,falta,1.37);
      }else{
        actriz(0,-.35,1.38,'triste',-.1,.03);
        primerPlano(0,0,.08);
      }
    }else if(n===4){
      const via=desde('entrar');
      if(via<0){
        damas(p);
        monitor(0);
        plano(0,1.24,1.9,8.92-.52*p,-.105+.21*p,.115,59);
        titulo('EL TALLER',oro);
      }else{
        const q=suave(via,0,fin-palabra('entrar'));
        plano(.29*sin(q*PI),1.4,-2-13*q,2.34,0,.009,66,-.21*sin(q*PI));
        titulo('ADENTRO',menta);
      }
    }else if(n===5){
      const clic=desde('abrí');
      actriz(0,-.59,.2,'senala',.22,.24);
      actriz(2,.59,.04,'teclea',-.16,-.16);
      poner(disco,.57,.76,.64,.68,-.12,{});
      chispa(.57,.94,.714,clic,.85);
      plano(-.091+.17*p,1.23,.31,5.28-.29*p,.06-.13*p,.053,50);
      titulo('EL ARCHIVO',crema);
    }else if(n===6){
      const abre=desde('disco'),q=suave(abre,-.07,.61);
      actriz(2,-.532,.12,'explica',.09,.11);
      poner(disco,.55,.84,.272,.697,-.18+.09*sin(t),{});
      if(q>0)poner(tarjetas[0],.56,.88+.78*q,.34,q*.94,-.09,{});
      chispa(.54,.93,.48,abre);
      if(abre<-.28){disco.root.visible=false;primerPlano(2);}
      else plano(0,1.25,.28,5.25-.32*p,-.124+.19*p,.058);
      titulo('DISCO',oro);
    }else if(n===7){
      const datos=desde('datos'),viaje=suave(datos,-.16,1.12);
      if(datos<-2.02){
        actriz(0,-.12,.18,'explica');
        primerPlano(0,.03,.19);
      }else{
        poner(disco,0,.64,.12,.92,0,{});
        poner(tarjetas[0],-.7,.87,.32,.59,.15,{});
        poner(memoria,0,2.47,.14,.79,0,{uso:.22+.78*viaje});
        if(datos>-.17){
          poner(tarjetas[1],mez(-.7,.45,viaje),mez(.87,2.435,viaje),.4+.34*sin(PI*viaje),.59,.14-.24*viaje,{});
          poner(puntos,0,0,0,1,0,{de:[-.42,1.06,.3],a:[.24,2.19,.3]});
        }
        plano(0,1.53,.2,5.19-.19*p,-.28+.39*p,.019);
        chispa(.45,2.39,.5,datos-1.11);
      }
      titulo(datos<0?'LEER EL DISCO':'DATOS A RAM',datos<0?oro:menta);
    }else if(n===8){
      actriz(0,0,.2,'sorpresa',-.104,.1);
      primerPlano(0,0,-.15);
      titulo('¿PARA QUÉ?',oro);
    }else if(n===9){
      const estantes=desde('estantes'),mesa=desde('mesa');
      const q=suave(mesa,-1.08,.07);
      const a=suave(estantes,-.11,.4);
      if(mesa<-1.05)actriz(0,-.71,-1.19,'senala',.19,.17,q*.31);
      poner(estante,.69-.11*q,1.46-.527*q+.326*sin(q*PI),-1.88+2.09*q,.76,.09-.06*q,
        {abierto:suave(mesa,-.4,.62)},q*(-PI/2));
      if(estantes<-.9){
        plano(-.28,1.14,-.64,4.94-.18*p,-.29+.36*p,.126);
        titulo('BIBLIOTECA',crema);
      }else if(mesa<-.55){
        plano(.64,1.46,-1.89,2.72-.06*a,-.14+.13*a,.018);
        titulo('DISCO',oro);
      }else{
        plano(.14,1.02,.11,4.14-.32*q,-.11+.16*q,1.05+.31*q);
        titulo('MESA DE RAM',menta);
      }
    }


    else if(n===10){
      const lupa=desde('lupa'),cerca=desde('más');
      const q=suave(lupa,-.11,.47),r=suave(cerca,-.08,.33);
      actriz(1,-.59,.01,'senala',.04,-.12,.008,{lupa:true});
      if(lupa<-.12) actriz(0,.69,-.06,'explica',-.21,-.03);
      if(lupa>=-.12)poner(tarjetas[0],.259,1.25,-.18,.677,.03,{bigotes:0});
      plano(.19*r,1.26,.167,4.8-2.48*q-1.76*r,.076-.17*p,.015);
      titulo('LA LUPA',crema);
    }else if(n===11){
      const pinta=desde('negro'),v=suave(pinta,-1.13,-.49);
      if(pinta<-1.2)actriz(1,-.731,.04,'senala',.09,.04);
      poner(cuadro,.629,1.28,.33,1,-.142+.086*v,{pinta});
      if(pinta<-1.2){
        plano(.019,1.203,.222,6.07-.37*p,.115-.189*p,.071);
        titulo('PÍXELES',menta);
      }else{
        plano(.603-.19*v,1.24,.351,2.97-.61*v,-.248+.104*v,.055);
        chispa(.29,1.013,.59,pinta,.392);
        titulo('UN PÍXEL',oro);
      }
    }else if(n===12){
      const direccion=desde('dirección'),cajon=desde('casillero');
      if(direccion<-.56){
        actriz(0,-.51,.07,'senala',.094,.04);
        poner(cpu,.556,1.27+.04*sin(t*3),.214,.748,-.219+.157*sin(t*2));
        plano(.019,1.16,.17,5.04-.33*p,-.124+.18*p,.026);
        titulo('PROCESADOR',crema);
      }else{
        poner(cajones,0,1.28,.2,1,-.17+.26*p,{abre:1-suave(cajon,-.24,.073)});
        plano(0,1.19,.21,5.93-.56*p,.46-.47*p,.11);
        chispa(.31,1.36,.38,cajon,.79);
        titulo('DIRECCIÓN 07',oro);
      }
    }else if(n===13){
      const directo=desde('directo'),q=suave(directo,-.06,.53);
      if(directo<2){
        poner(cajones,0,1.28,.2,1,.097,{abre:q});
        plano(.036+.26*q,1.236,.211,5.53-2.44*q,.42-.09*p,.089);
        chispa(.32,1.353,.81,directo-.44,.63);
        titulo('DIRECTO AL 07',menta);
      }else{
        actriz(0,-.16,.13,'explica',.089,-.043);
        poner(memoria,.168,2.31,.35,.75,.13-.26*p,{uso:p});
        plano(.01,1.51,.133,4.78-.21*p,-.044+.09*p,.041);
        titulo('ACCESO',crema,48);
        titulo('ALEATORIO',menta,84,4,1);
      }
    }else if(n===14){
      const aparece=desde('caché'),q=suave(aparece,-.37,.31);
      poner(cpu,.08,1.36,.38,1+.184*q,-.29+.35*p,{cache:aparece>0});
      poner(memoria,0,2.65,.14,.747,.09,{uso:.71});
      poner(puntos,0,0,0,1,0,{de:[.31,2.56,.34],a:[.11,1.59,.59],vel:1.55});
      if(aparece>-.12){
        poner(tarjetas[0],-.267,.969,.963,.321,.024,{bigotes:1});
        chispa(.081,.912,1.02,aparece,.79);
        luzPunto(.25,.922,.981,1.14,oro);
      }
      plano(.014,1.56,.36,5.23-.58*q,.245-.43*p,.117-.13*p);
      titulo(aparece<0?'MUY CERCA':'CACHÉ',oro);
    }else if(n===15){
      actriz(0,-.576,.168,'sorpresa',.281,.228);
      actriz(3,.55,.092,'teclea',-.178,-.1);
      poner(programas,.66,.515,.59,.37,-.256,{cantidad:3});
      plano(-.068+.13*p,1.19,.137,5.19-.18*p,.093-.16*p,.062);
      titulo('¿TODO ESO?',rosa);
    }else if(n===16){
      const treinta=desde('treinta');
      const i=desde('juego')<0?0:desde('editor')<0?1:desde('música')<0?2:3;
      const cantidad=i+Math.floor(30*suave(treinta,-.097,.81));
      if(treinta<-1.01){
        actriz(3,.12,.12,'teclea');
        poner(programas,.1,.483,.708,.584,.015,{cantidad});
        plano(.127,1.199,.19,3.6-.16*p,.078-.11*p,.05);
        titulo('SOL',rosa);
      }else{
        actriz(3,-.72,.19,'sorpresa',.127,.113);
        poner(programas,.558,1.46,.447,.676,-.251+.11*p,{cantidad});
        plano(.081,1.22,.291,5.82-.37*p,.23-.24*p,.042);
        if(treinta>0)titulo('30 PESTAÑAS',oro);
      }
    }else if(n===17||n===18){
      const envio=n===17, punto=envio?desde('mover'):desde('traerlas');
      const q=envio?suave(punto,-.16,.511):1-suave(punto,-.171,1.25);
      const cargando=!envio&&desde('pensando')>-.92;
      if((envio&&punto<-1.279)||(!envio&&punto>1.58)){
        actriz(0,-.075,.019,'explica',-.02,.09,0,envio?{}:gesto(palabra('pensando')-.92,'explica','triste'));
        poner(memoria,.024,2.32,.283,.677,-.105+.21*p,{uso:.91+.08*cos(4*t)});
        plano(0,1.52,.1,4.64-.149*p,.13-.19*p,.04);
        if(cargando){
          titulo('ESPERANDO'+'.'.repeat(1+Math.floor(t*4)%3),rosa);
        }else titulo(envio?'RAM LLENA':'RECUPERAR',menta);
      }else{
        poner(memoria,0,2.625,.02,.79,-.052,{uso:1-q*.21});
        poner(programas,-.076,1.705,.031,.695,-.049,{cantidad:33,viaje:q});
        poner(disco,.363,.67,.174,.747,.043,{});
        poner(puntos,0,0,0,1,0,{de:envio?[.66,1.246,.55]:[.647,.913,.441],
          a:envio?[.647,.913,.441]:[.66,1.246,.55],vel:envio?1.4:.67});
        plano(-.018,1.474,.314,5.25-.139*p,.189-.273*p,.051);
        titulo(envio?'AL DISCO':'DE VUELTA',envio?oro:menta);
      }
    }else if(n===19){
      const aparece=desde('iris'),q=suave(aparece,-.48,.196);
      actriz(0,-.581,.19,'explica',.073+.129*q,.128*q);
      actriz(4,.74-.165*q,.146,'saluda',-.19,.111);
      if(aparece<-.51)primerPlano(0);
      else plano(.031,1.21,.197,5.202-.173*p,-.181+.29*p,.054);
      titulo(aparece<0?'SIN GUARDAR':'IRIS',aparece<0?rosa:menta);
    }else if(n===20){
      const guarda=desde('guardamos'),trazo=desde('bigotes');
      const dibuja=suave(trazo,-.14,.131)+suave(trazo,.14,.413);
      if(trazo<-.68){
        actriz(4,-.529,.101,'explica',.107,.082);
        poner(disco,.55,.861,.272,.714,-.107,{});
        poner(tarjetas[0],.562,1.58,.342,.932,-.119,{bigotes:0});
        chispa(.536,1.525,.431,guarda,.92);
        plano(.018,1.25,.245,5.05-.28*p,.163-.251*p,.071);
        titulo('GUARDADO',oro);
      }else{
        paneles(dibuja);
        plano(.021,1.297,.336,5.563-.48*p,-.126+.16*p,.046);
        titulo('EN EDICIÓN',menta,76);
        titulo('DISCO    RAM',crema,154,3,1);
        chispa(.679,1.422,.582,trazo,.593);
      }
    }else if(n===21){
      const corta=desde('corta'),q=suave(corta,.543,1.29);
      paneles(2,corta<0);
      plano(-.062*q,1.287,.328,5.61-.13*q,.152-.184*p,.063);
      if(corta<0){
        luzPunto(.77,1.07,.514,1.18,menta);
        titulo('CON ENERGÍA',menta);
      }else{
        chispa(.579,1.45,.49,corta,.955);
        titulo('SIN ENERGÍA',rosa);
      }
      titulo('DISCO    RAM',crema,154,3,1);
    }else if(n===22){
      const aviso=desde('autoguardado');
      monitor(0);
      if(aviso<-.57)actriz(0,-.84,1.31,'triste',.155,.153);
      poner(gato,1.36,.85,.32,1,-.39,{pose:'reposo'});
      if(aviso<-.57)primerPlano(0,.017,.2);
      else plano(.26,1.39,-.013,4.037-.333*p,.092-.14*p,.101);
      titulo('AUTOGUARDADO',crema,54);
      titulo('DESACTIVADO',rosa,91,4,1);
    }else if(n===23){
      const a=desde('bigote'),b=t-palabra('bigote',1);
      const g=desde('guardo'),h=t-palabra('guardo',1);
      const c=desde('cerramos'),d=desde('abrimos'),final=desde('ahí');
      const trazos=suave(a,-.098,.22)+suave(b,-.101,.22);
      const salva=(g>=0&&g<.55)||(h>=0&&h<.55);
      monitor(trazos,c<0||d>=0,{guardando:salva,dibujando:!salva&&c<0,
        tecla:salva?1:0});
      poner(gato,1.53,.85,.03,1,-.235,{pose:'feliz'});
      plano(.276,1.524,-.044,4.179-.39*p,.132-.233*p,.045);
      if(salva)chispa(.29,1.587,.062,h>=0?h:g,1.19);
      if(final>=0)chispa(.29,1.52,.062,final,1.571);
      titulo(final>=0?'¡AHÍ ESTÁN!':c>=0&&d<0?'CERRAR':d>=0?'ABRIR':salva?'GUARDAR':'DIBUJAR',
        salva||final>=0?menta:oro);
    }else if(n===24){
      const regalo=desde('teclado'),v=suave(regalo,-.55,.04);
      const presion=(.5+.5*cos(regalo*12))*v;
      monitor(2,true,{ocultar:1});
      poner(tecla,mez(-.52,.487,v),.855,.623,1,0,{tecla:presion});
      poner(gato,.96,.855,.444,1,0,{pose:regalo<-.34?'maulla':regalo>.68?'feliz':'pisa',presion});
      actriz(0,-.572,1.212,'guino',.28,.175);
      if(regalo<-.651){
        plano(.052,1.319,.791,5.19-.25*p,-.161+.142*p,.071);
        titulo('PARA MICHI',crema);
      }else{
        plano(.704,1.142,.59,2.92-.2*v,.123-.26*v,.312);
        titulo('SU TECLADO',oro);
        chispa(.672,.941,.628,regalo,.77);
      }
    }
    luz(ambiente===1||ambiente>2,pantalla);
    renderer.clear();
    renderer.render(escena,cam);
    tip.pintar(renderer);
  }
  return {canvas:renderer.domElement,frame};
}
