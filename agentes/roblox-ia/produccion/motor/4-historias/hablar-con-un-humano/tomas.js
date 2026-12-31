import {oficina,ventas,boxventas,salon} from './lugares.js';
import {accidente} from './desenlace.js';
import {subtitulos} from './subtitulos.js';
import {gadget,detalle} from "./pantalla.js";
// Historia de dos minutos. El estado de cada cuadro se evalúa en el tiempo absoluto.
import {Nucleo} from 'motor/nucleo.js';
import {actor,perform,pose,mixpose} from './elenco.js';
import {T,PI,V,box,cyl,group,ball,mat,glow,printed,text,rr,smooth,env,lerp,key,put} from './taller.js';
export async function montar(w,h){
 await document.fonts.load('44px "Lilita One"');
 const data=await (await fetch('/ritmo.json')).json();
 const n=window.nucleo=new Nucleo(document.getElementById('cine'));n.formato(w,h);
 const s=n.scene,camera=n.camera;
 n.scene.background=new T.Color('#a0d1dc');s.environmentIntensity=.47;
 n.renderer.toneMappingExposure=1.09;
 const sun=put(s,new T.DirectionalLight('#fff1d9',2.15),-5,9,6);
 sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-9,right:9,bottom:-8,top:8,near:.1,far:30});
 sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00012;sun.shadow.normalBias=.021;sun.shadow.radius=3;
 const rim=put(s,new T.DirectionalLight('#ffdbac',1.22),4,6,-4);
 const hemi=put(s,new T.HemisphereLight('#f5fcff','#f6d4b6',1.07),2,11,-1);
 n.bloom.strength=.19;n.grado.uniforms.vineta.value=.26;
 const artist=group(s),people=Array.from({length:10},(_,i)=>actor(artist,i));
 const [J,S,C]=people,M=people[9];
 const cam=([x,y,z],high,angle=0,tilt=0,ap=.009,roll=0,fov=36)=>{
   const d=high/(2*Math.tan(PI/360*fov));camera.fov=fov;camera.updateProjectionMatrix();
   camera.position.set(x+d*Math.sin(angle)*Math.cos(tilt),y+d*Math.sin(tilt),z+d*Math.cos(angle)*Math.cos(tilt));
   camera.lookAt(x,y,z);camera.rotateZ(roll);n.enfoque(d,ap);
 };
 const hide=()=>people.forEach(a=>{a.raiz.visible=a.device.visible=false;if(a.pie)a.pie.visible=false});
 s.add(camera);
 const O=oficina(s),L=ventas(s),A=boxventas(s),sal=salon(s),mobile=gadget(camera);
 detalle(O.cel,'grupo',18.845);detalle(sal.cel,'reinicio',89.8);
 detalle(C.device,'mapa',1.5);detalle(J.device,'llamar',71);detalle(S.device,'llamar',110);
 for(let a of people.slice(3,9))detalle(a.device,'mapa',66);
 const stage=(n)=>[O,L,A,sal].forEach((a,i)=>a.g.visible=n===i);
 const fx=accidente(s,J),caption=subtitulos(n,data);
 const folder=group(s);box(folder,'#e8a539',1.75,1.286,.14,.052,0,0,0);
 box(folder,'#edab42',.73,.204,.119,.034,-.47,.672,0);
 printed(folder,1.613,.52,0,0,.073,(c,w,h)=>{rr(c,0,0,w,h,11,'#fff5e6');text(c,'COMERCIAL',w*.5,h*.5,h*.505,'#21283c',w*.86)});
 const star=group(s);
 const intro=(t)=>env(t,7.58,7.73,7.98,8.12);
 function en(t){
  hide();stage(-1);mobile('',t);folder.visible=false;sal.macro.visible=false;
  O.work.visible=true;O.seat.visible=true;O.pie.visible=true;O.cel.visible=true;
  O.seat.position.set(0,0,0);O.seat.rotation.y=0;O.work.position.set(0,0,1.614);
  O.cel.position.set(.516,2.246,-.246);O.cel.rotation.set(-PI/2,0,.11);
  sal.cel.visible=true;sal.seat.visible=true;sal.table.visible=true;
  const hud={gps:[],vhs:intro(t)>.05};
  n.grado.uniforms.vhs.value=intro(t)*.58;
  const who=(a,opts)=>perform(a,t,data,opts);
  const pulse=(a,b)=>smooth(t,a,b),bump=(start,d=.32)=>env(t,start,start+d*.33,start+d*.43,start+d);
  const cut=(a,b,y,k,ang=.04,tilt=.04,x=0,z=.28,blur=.011,roll=0)=>{
    const u=pulse(a,b);cam([x,y,z],k*(1-.074*u),ang+.063*(u-.5),tilt,blur,roll)
  };
  const office=(opts={})=>{
    stage(0);O.seat.position.x=opts.x||0;O.seat.position.z=opts.z||0;O.seat.rotation.y=opts.ry||0;
    who(J,{seat:true,...opts});O.pie.visible=!opts.pie;O.cel.visible=!opts.device;
  };
  const tel=(mode,a)=>{
    hud.telefono=true;
    mobile(mode,t,pulse(a,a+.21));n.enfoque(2.26,.026)
  };
  const foco=(a,scale,dt=0,ang=.12,hi=.07)=>{
    const pos=a.cabeza.localToWorld(V(0,.562,.51));pos.y+=dt;cam(pos.toArray(),scale,ang,hi,.011)
  };
  const groupie=(rush,photo=false)=>{
   stage(1);
   const open=t<8?0:pulse(59.944,60.61);
   L.doors.forEach((d,i)=>d.position.x=(i?1:-1)*(1.478+3.28*open));
   for(let i=0;i<7;i++){
     const a=people[i+2],back=i>2,idx=i+2;
     const lane=[0,-2.463,2.463,-1.29,1.29,-3.834,3.834][i];
     const st=60.273+i*.044, u=smooth(t,st,62.011+i*.098);
     const x=lerp(lane*(back?.66:.795),lane,smooth(u,.23,.98)),z=lerp(back?-8.317:-6.472,back?-2.42:0,u);
     const side=lane>0, tTurn=97.08+i*.083,turn=smooth(t,tTurn,tTurn+.373);
     const look=key(t,[[61.94,0],[62.4,-.47],[62.81,-.42],[63.2,.55],[63.91,0]]);
     const run=photo?smooth(t,104.82+i*.036,105.68+i*.028):0;
     const act=photo?mixpose(a,pose(a,'movil',side),pose(a,'foto',side),smooth(t,97.56+i*.084,98.39+i*.062)):pose(a,'movil',side);
     let head=-x*.077+look,up=-.064,face=t<90?'enojado':'sorprendido';
     if(t>90){
      up=t<97?-.29+.44*bump(91.49,1.16):lerp(-.33,.055,turn);head+=side?.14:-.14;
      if(turn>.36){face=i%3===1?'enojado':i%3===2?'nervioso':'normal';head+=side?-.14:.14}
     }
     if(i===0&&t>63.99&&t<67)face='enojado';
     if(t>=103)face='enojado';
     const walk=rush&&u>0&&u<1?(t-st)*1.79:run>0?(t-104.8)*2.5:null;
     who(a,{x:x*(1-run*.35),z:z+run*3.72,y:back?.11:0,ry:-x*.06+look*.133,head,up,face,act,side,device:(photo&&t>98?'cam':'normal'),walk,step:2.18,strength:run>0?1:Math.sin(PI*u)**.6,
       roll:.049*Math.sin(i*2.1+t*2.35)+(i===0&&t>=64&&t<67?-.11:0),bend:.08*bump(97.22+i*.089)});
   }
  };
  // El corte al pasado regresa al mismo ascensor y al mismo desayuno.
  if(t<.887){
    office({act:mixpose(J,'movil','comer',pulse(.0,.6)),pie:true,head:.07-.32*pulse(.32,.68),up:-.22+.22*pulse(.31,.71),face:t<.34?'normal':'sorprendido'});
    cut(0,.89,3.48,6.19,-.091,.07)
  }else if(t<2.372){
    stage(1);L.doors.forEach((d,i)=>d.position.x=(i?1:-1)*1.48);
    who(C,{act:mixpose(C,'movil','mostrar',pulse(.95,1.74)),device:'show',face:'sorprendido',head:.143,up:-.139,roll:-.09});
    cut(.89,2.35,4.011,4.869,.187,.117,0,.45)
  }else if(t<3.502){
    office({act:mixpose(J,'comer','movil',pulse(2.2,3.365)),pie:true,face:'sorprendido',head:-.282,up:.097,roll:-.122*pulse(2.37,2.75)});
    foco(J,3.205-.29*pulse(2.35,3.2),-.06,-.194,-.044)
  }else if(t<6.42){
    office({face:'nervioso'});cut(3.48,6.37,3.2,6.877,.19);tel('mapa',3.501)
  }else if(t<8.006){
    office({face:t<6.962?'nervioso':'asustado',act:mixpose(J,'mesa','pasoAtras',pulse(6.671,7.48)),head:key(t,[[6.4,-.17],[6.65,-.16],[7.11,.286],[7.704,.02]]),up:.09,jitter:.01});
    foco(J,4.38-1.537*pulse(6.623,7.42),-.186,.062,-.054);hud.flash=.82*bump(7.87,.315)
  }else if(t<13.024){
    office({act:mixpose(J,'mesa','movil',pulse(8.013,8.657)),face:'normal',device:'normal',head:-.16,up:lerp(-.11,-.273,pulse(8,8.87)),roll:-.035,ry:-.11});
    cut(8,13,3.53,6.006,-.296,.176,-.068,.316)
  }else if(t<16.904){
    office({act:pose(J,'movil'),device:'normal',head:-.22+.41*pulse(14.21,15.002),up:-.23+.18*pulse(13.938,14.68),face:t<15.119?'normal':'contento',roll:-.09*pulse(15.18,16.557)});
    cut(13,16.86,3.906,4.086,.19,.02)
  }else if(t<18.129){
    office({act:mixpose(J,'mesa','comer',pulse(16.875,18.054)),face:'contento',pie:true,up:-.22});
    cut(16.9,18.14,3.347,5.331,-.041,.079)
  }else if(t<20.01){
    office({face:'sorprendido',act:'movil',pie:true,up:-.395});
    O.cel.position.x+=.034*Math.sin(75*t);O.cel.rotation.z+=.048*Math.sin(83*t);
    cam([.489,2.212,1.378],2.55,-.22,1.069,.004,.091);
    if(t>18.854)tel('grupo',18.854)
  }else if(t<23.52){
    stage(2);who(C,{face:'enojado',act:mixpose(C,'hablar','movil',pulse(22.33,23.406)),device:t<22.81?'ear':'normal',head:.102-.314*pulse(22.23,22.92),up:-.294*pulse(22.31,23.06),roll:.064});
    cut(20,23.5,3.823,5.87,.159,.084,.122)
  }else if(t<25.5||t>=29.947&&t<32.16){
    stage(2);who(C,{face:t<27?'normal':'apenado',act:'movil',device:'normal',head:-.218,up:-.179,roll:-.11*Math.sin(2.8*t)});
    cut(t<26?23.53:29.918,t<26?25.49:32.15,4.071,t<26?4.47:3.712,-.245,.106,-.09,.31)
  }else if(t<27.56||t>=32.16&&t<34.267){
    stage(2);cam([0,3.53,.43],5.41);tel('chat',t<29?25.5:32.155)
  }else if(t<29.947){
    office({act:'movil',device:'normal',face:'nervioso',head:-.123,roll:.098,up:-.25});
    cut(27.5,29.93,3.744,4.71,-.146,.13)
  }else if(t<36.779){
    office({act:'movil',device:'normal',face:t<34.946?'sorprendido':'apenado',up:-.116-.279*pulse(34.83,35.6),head:-.21,roll:.094});
    foco(J,3.71-.75*pulse(34.265,34.758),-.065,-.17,.036)
  }else if(t<37.864){
    office({act:'movil'});cam([0,3.62,.1],4.82);tel('llamar',36.85)
  }else if(t<42.947){
    office({face:t<40.22?'nervioso':'asustado',act:'hablar',device:'ear',head:.07,up:.01,roll:.094*Math.sin(.9*t)});
    if(t<40.26)cut(37.74,40.26,3.39,6.68,-.201,.021);
    else foco(J,3.69-.32*pulse(40.31,42.94),-.006,.084)
  }else if(t<48.606||t>=72.721&&t<76.78){
    stage(3);sal.table.visible=false;
    const first=t<55;
    who(S,{face:'normal',seat:true,head:.096*Math.sin(t*2.71),act:'hablar',device:'ear',up:-.101,roll:.076*Math.cos(t*2.4)});
    foco(S,first?2.49-.168*pulse(42.93,48.08):2.28+.17*pulse(72.75,76.66),-.018,first?-.155:.145,.02)
  }else if(t<52.179){
    office({act:mixpose(J,'hablar','movil',pulse(50.602,51.266)),face:t<50.566?'sorprendido':'apenado',device:t<50.99?'ear':'normal',head:-.191*pulse(50.53,51.092),up:-.333*pulse(50.571,51.26),roll:-.134});
    cut(48.57,52.184,3.862,4.517,.07,.063)
  }else if(t<55.391){
    office({act:'movil',face:'normal',device:'normal',head:-.173,ry:.23,up:-.184});
    cut(52.17,55.389,3.53,5.73,-.264,.127)
  }else if(t<58.738){
    stage(2);cam([0,3.58,.34],6.597);tel(t<56.208?'humano':'mapa',55.355)
  }else if(t<61.935){
    groupie(true);
    const u=pulse(59.688,61.928);cam([0,3.458,-4.671+3.339*u],10.592+2.624*u,.025-.062*u,.096+.114*u,.0018)
  }else if(t<64.097){
    const dx=key(t,[[61.88,0],[62.44,-1.055],[62.748,-1.055],[63.292,1.104],[63.618,1.013],[64.122,0]]);
    if(t<62.478||t>=62.882&&t<63.314){
      office({x:dx,ry:-dx*.257,head:dx*.13,face:'nervioso',act:'agarrarse'});
      cam([.16*dx,3.37,.118],7.672,.033,.103,.004)
    }else{
      groupie(true);cam([0,3.048,-.687],14.864,-.052,.24,.0019);
      camera.updateMatrixWorld();
      for(let a of people.slice(2,9)){
        let pos=a.cabeza.localToWorld(V(0,2.373,0)).project(camera);
        hud.gps.push([(pos.x+1)*540,(1-pos.y)*960,dx*.91])
      }
    }
  }else if(t<66.77){
    groupie(false);cut(64.08,66.748,4.019,5.627,.051,.048,.024,.52,.005)
  }else if(t<69.485){
    office({act:mixpose(J,'encoger','movil',pulse(68.226,68.979)),face:t<67.948?'enojado':'nervioso',head:-.307+.628*pulse(67,68.271)-.443*pulse(68.45,69.12),up:-.229*pulse(68.301,68.94),device:t>68.77?'normal':''});
    cut(66.735,69.432,3.629,5.223,-.016,.05)
  }else if(t<72.721){
    office({act:mixpose(J,'movil','mostrar',pulse(69.526,70.226)),face:'nervioso',device:'show',head:-.221,up:-.213});
    cam([-.283,3.48,.72],4.87-.51*pulse(69.46,72.62),-.412,.199,.0043)
  }else if(t<78.944){
    office({act:'movil',face:'normal',device:'normal',head:lerp(-.33,.307,pulse(76.95,78.442)),roll:.074});
    cut(76.69,78.87,3.714,4.521,.206,.01)
  }else if(t<80.055){
    groupie(false);foco(C,3.72-1.334*pulse(78.95,79.947),-.02,.079,.038)
  }else if(t<81.115||t>=84.566&&t<85.347||t>=88.129&&t<89.528){
    const view=sal.macro;view.visible=true;
    const a=t<83?80.047:t<86?84.54:88.109;
    const done=t>=87;sal.pen.visible=!done;
    sal.pen.position.set(.07+.169*Math.sin(14*t),1.139+.034*Math.cos(25*t),.33+.13*Math.sin(t*17));
    sal.pen.rotation.set(.283,.239,-1.06+Math.sin(t*3)*.07);
    sal.spin.rotation.y=t*67;sal.hand.rotation.z=done?.25*Math.sin(t*5):.025;
    sal.hand.rotation.x=done?.013+.17*Math.sin(t*6):0;
    cam([.025,1.029,.261],(done?3.856:3.329)-.25*pulse(a,a+1.13),-.21+.19*pulse(a,a+1.25),.88+.27*pulse(a,a+.877),.0025);
    hud.flash=.284*bump(88.124,.374)
  }else if(t<82.944||t>=85.347&&t<88.129){
    stage(3);
    const first=t<83;
    who(M,{face:first?'normal':t<86.356?'apenado':'contento',head:-.175,up:-.126,act:'mesa',seat:true,roll:first?-.112:.094});
    cut(first?81.113:85.359,first?82.936:88.126,3.68,first?5.66:4.758,-.231,.094,-.126,.23)
  }else if(t<89.528||t>=110.065&&t<112.587||t>=114.912&&t<116.235){
    stage(3);const late=t>110;
    who(S,{seat:true,face:t>114.95?'contento':late?'sorprendido':'normal',
     act:late?mixpose(S,'pintar','movil',pulse(110.28,110.89)):'pintar',device:late&&t>110.53?'normal':'',head:-.19+.135*Math.sin(t*2.2),up:-.182,roll:.09*Math.sin(t*2.8)});
    if(late)sal.cel.visible=t<110.53;
    cut(t<110?82.941:t<113?110.062:114.91,t<110?84.551:t<113?112.573:116.216,late?3.837:3.367,late?4.482:6.82,-.177,.195,-.042,.509)
  }else if(t<91.299){
    stage(3);sal.cel.visible=false;cam([0,3.38,.189],5.892,.152,.203);tel('reinicio',89.534)
  }else if(t<92.926){
    groupie(false);cut(91.328,92.93,3.813,6.077,.073,.103,0,.532,.004)
  }else if(t<96.778){
    stage(1);cam([.133,3.6,.126],5.642,-.174);tel('foto',92.927)
  }else if(t<99.412){
    groupie(false,true);const u=pulse(97.03,98.766);cam([.042,3.82-u*.514,.236],5.179+u*8.201,.073,.027+.164*u,.003);
    hud.panic=.34*pulse(97.534,98.91)
  }else if(t<102.768){
    office({face:'asustado',act:mixpose(J,'mesa','pasoAtras',pulse(99.437,100.36)),head:key(t,[[99.39,0],[99.899,-.38],[100.586,.294],[101.239,-.168],[102.738,0]]),jitter:.021});
    const u=pulse(99.51,102.62);foco(J,4.3-1.19*u,-.219,.061,-.023);hud.shutter=pulse(99.493,99.889);hud.panic=.433*u
  }else if(t<104.725){
    office({face:'asustado',act:'archivo',head:.16*Math.sin(t*11.06),seat:false,ry:-.066,up:.027,roll:.096,jitter:.027});
    O.seat.position.x=-1.266;O.seat.rotation.y=1.49;
    O.work.position.x=-3.966;
    folder.visible=true;folder.position.set(0,3.21+.116*Math.sin(t*9),1.421);folder.rotation.z=.156*Math.cos(t*8);
    cam([0,3.104,.078],7.069-.812*pulse(103.03,104.521),-.049,.028,.007,-.046);
    hud.shutter=.958;hud.panic=.56
  }else if(t<105.568){
    groupie(false,true);cam([0,3.999,.722],8.991-3.821*pulse(104.718,105.55),.056,.05,.004,-.068);
    hud.panic=.68;hud.flash=bump(105.16,.192)+bump(105.38,.341)
  }else if(t<110.065){
    stage(0);O.seat.visible=false;O.work.visible=false;
    if(t<108.91){
      for(let i=0;i<5;i++){
       let side=i%2?1:-1;who(people[i+2],{x:side*(1.39+Math.sin(t*7+i)*.56+(i>1?1.02:0)),z:-.21-1.3*(i>2),y:Math.abs(Math.sin(t*7.5+i))*.489,ry:-1.114*side,act:mixpose(people[i+2],'agarrarse','apuntar',.5+.5*Math.sin(17*t+i)),side:side<0,face:'enojado'})
      }
      const phase=t-105.566;
      cam([Math.sin(t*35)*.086,3.229+Math.cos(39*t)*.061,.439],10.682-.413*Math.cos(14*t),.109*Math.sin(t*6),.08,.004,Math.sin(phase*16)*.049);
      hud.impact=env(t,105.539,105.742,108.299,108.84);
      hud.flash=.644*(1-pulse(105.566,105.714))+.114*bump(106.195)+.168*bump(107.062);
    }else{cam([0,.191,.13],3.716-.672*pulse(108.912,109.77),-.18,.305,.008)}
  }else if(t<114.912){
    stage(0);O.seat.visible=false;O.work.visible=false;
    who(C,{act:'hablar',device:'ear',face:'normal',head:.047,up:-.245,roll:-.061});
    cut(112.59,114.91,4.13,4.53,-.13,.052)
  }else{
    stage(0);O.seat.visible=false;O.work.visible=false;
    const u=pulse(116.25,117.228),v=pulse(118.045,119.43);
    cam([0,1.656-.986*u,1.22+1.162*u],7.981-2.463*u-.624*v,-.207+.169*u,.415+.407*u,.003,-.048+.046*u);hud.stars=t>117.16
  }
  // Contraplano del escritorio. La altura deja ver a Julio entre los hombros de los vendedores.
  if(t>=66.77&&t<68.366){
   const u=pulse(66.77,68.366);
   for(const [i,x,z] of [[2,-2.38,3.43],[4,2.49,3.33],[5,-1.218,5.502],[6,1.448,5.458]]){
     const a=people[i],sign=Math.sign(x);
     who(a,{x:x+sign*(1-u)*.227,z:z-.23*u,ry:-sign*(i<5?2.389:2.895),act:'movil',side:sign<0,device:'normal',head:sign*.141,up:-.129,face:'enojado'})
   }
   cam([0,2.952,1.065],11.857-1.945*u,-.069+.088*u,.247-.05*u,.004)
  }
  fx(t);caption(t,hud);n.render()
 }
 window.pelicula={en};en(0)
}
