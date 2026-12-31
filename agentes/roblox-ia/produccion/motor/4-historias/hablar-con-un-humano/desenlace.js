const ice='#f5f9eb';
import {T,PI,box,ball,group,put,mat,ring,glow,printed,text,rr,phone,badge,azar,smooth,clamp,lerp,key,env,chair,cord,saltena} from './taller.js';
import {dibujarCara} from 'motor/caras.js';
// Accesorios de la avalancha y el plano final. Ningún movimiento depende del cuadro anterior.
export function accidente(p,J){
 const fx=group(p),storm=group(fx),end=group(fx),splat=group(fx);
 const ran=azar(420);
 const dust=[];
 for(let i=0;i<19;i++){
  const g=ball(storm,i%3?'#fffbeb':'#efefe6',1,1,1,0,0,0);
  const angle=i*2.4, size=.62+ran()*.66;
  dust.push({g,angle,size})
 }
 const scraps=[];
 for(let j=0;j<43;j++){
  const g=group(storm);
  box(g,j%7===0?'#ffe27d':'#fffcee',.57,.786,.014,.006,0,0,0);
  box(g,j%3?'#da453b':'#127970',.386,.096,.012,.004,0,.241,.01);
  for(let i=0;i<4;i++)box(g,'#8b9894',.38-i%2*.062,.016,.006,0,0,.102-.088*i,.011);
  scraps.push({g,x:ran()*8-4,z:ran()*4-2,y:2+ran()*3,a:2+ran()*5,delay:ran()*1.79})
 }
 const shoe=(g)=>{const k=group(g);box(k,'#583828',.676,.353,1.024,.127,0,0,0);box(k,'#241c21',.686,.082,1.048,.036,0,-.153,.01);return k};
 const parts=[shoe(fx),shoe(fx),group(fx),saltena(fx)];
 box(parts[2],'#d31b39',.248,1.251,.092,.031,0,0,0);box(parts[2],'#a61d36',.278,.293,.127,.042,0,.671,0,0,0,.737);
 const cloudSeat=chair(storm);
 const head=group(end);
 const skull=J.cabeza.clone();head.add(skull);skull.position.set(0,-.65,0);skull.rotation.set(0,0,0);
 const skin=skull.children[0].material.slice();const page=document.createElement('canvas');page.width=1024;page.height=992;
 dibujarCara(page,'apenado',{piel:J.piel,cejas:'#44251e',iris:'#212535'});
 const ink=page.getContext('2d');ink.setTransform(1,0,0,1,0,0);
 for(let cx of [318,706]){
   ink.fillStyle='#fffdf3';ink.strokeStyle='#291a2b';ink.lineWidth=21;ink.beginPath();ink.arc(cx,519,156,0,2*PI);ink.fill();ink.stroke();
   ink.beginPath();for(let i=0;i<162;i++){let a=i*.089;ink.lineTo(cx+(i*.817)*Math.cos(a),519+i*.817*Math.sin(a))}ink.stroke()
 }
 let map=new T.CanvasTexture(page);map.colorSpace=T.SRGBColorSpace;
 skin[4]=skin[4].clone();skin[4].map=map;skull.children[0].material=skin;
 head.position.set(.062,.708,2.297);head.rotation.set(-.67,-.047,.142,'YXZ');
 const torso=group(end,-1.054,.493,1.258,-1.354,-.37,.35);
 box(torso,'#c5e3f9',1.476,2.206,.911,.114,0,0,0);box(torso,'#cc2146',.217,1.414,.081,.027,0,.078,.496);
 for(let side of [-1,1])box(torso,ice,.441,.35,.098,.045,side*.23,.902,.48,.043,0,side*.54);
 for(let i=0;i<2;i++){
  const leg=group(end,1.62+.644*i,.394,1.201+i*.48,-1.56,0,.786+.27*i);
  box(leg,'#213755',.652,1.736,.748,.082,0,0,0);const bot=shoe(leg);bot.position.set(0,-1.026,.112)
 }
 for(let i=0;i<2;i++){
  const arm=group(end,i?-1.82:1.672,.369,2.819-.123*i,-1.505,.08,i?-1.238:1.116);
  box(arm,'#badbfc',.669,1.437,.688,.116,0,0,0);box(arm,ice,.72,.213,.711,.048,0,-.593,0);
  box(arm,J.piel,.554,.514,.584,.068,0,-.918,.003)
 }
 for(let i=0;i<27;i++){
  let x=ran()*7-3.5,z=ran()*4.5;
  let page=group(end,x,.024+i*.002,z,-PI/2,0,ran()*PI);
  box(page,'#fffcf4',.788,1.079,.017,0,0,0,0);box(page,'#538383',.56,.141,.019,0,0,.305,.008)
 }
 const cel=phone(end,'#174677');cel.position.set(-1.331,.19,3.073);cel.rotation.set(-PI/2,0,.36);
 const label=badge(end,'JULIO','COMERCIAL','#12537a',1.41);
 const tray=group(splat);box(tray,'#e1ac62',7,.22,5,.048,0,-.177,0);
 ball(tray,ice,.904,.105,.713,0,-.087,0);const pastry=saltena(tray);
 const blink=group(splat);for(let i of [-1,1]){box(blink,glow('#fff29a'),.07,.48,.05,.021,.63,.56,0,0,0,i*PI/4)}
 function render(t){
  const fight=t>=105.37&&t<108.91;
  storm.visible=fight;end.visible=t>=116.235;splat.visible=t>=108.91&&t<110.06;
  for(let [i,o] of parts.entries()){
    let v=t-[105.74,106.41,107.11,108.01][i];o.visible=fight&&v>0&&v<1.38;if(!o.visible)continue;
    o.position.set((i%2?-1:1)*(v*2.69-.36),2.59+v*(i===3?10.65:11.84)-8.61*v*v,2.69+.3*v);
    o.rotation.set(v*10,0,v*5)
  }
  if(fight){
   const u=t-105.37;
   const k=env(u,0,.36,2.84,3.85);
   cloudSeat.position.set(Math.sin(u*7)*1.8,1.55*Math.sin(u*2.4)**2,.168);cloudSeat.rotation.set(.39*u,6*u,.5*u);
   dust.forEach(({g,angle,size},j)=>{let q=angle+(1.64+j*.041)*u;
    g.scale.setScalar((.018+k)*size*(.95+Math.sin(u*15+j)*.209));
    g.position.set(Math.sin(q)*(1.23+.44*Math.sin(u*7))+.35*Math.sin(u*5),3.045+Math.cos(q)*1.24+Math.sin(10*u+j)*.368,1.703+.424*Math.sin(q*3+j))
   });
   for(const {g,delay,x,y,z,a} of scraps){
    const v=u-delay;g.visible=v>=0;if(v<0)continue;
    g.position.set(Math.sin(v*4)*.568+x*Math.min(v*1.7,1.12),Math.max(.073,2.778+v*y*2-5.62*v*v),1.93+z*.44+v*.61);g.rotation.set(v*a,x+v*4,z-v*a)
   }
  }
  if(splat.visible){const v=t-109.312;pastry.position.y=.204+(v<0?-v*6+3*v*v:Math.max(0,.137*Math.sin(v*17))*Math.exp(-v*7));pastry.rotation.set(0,.02,.128+Math.min(0,v)*9);blink.scale.setScalar(env(t,109.33,109.46,109.52,109.76))}
  if(end.visible){
    let u=t-119.49;const d=Math.max(0,-u)*6.28;
    label.position.set(-.17,1.485+d+(u>0?.107*Math.abs(Math.sin(24*u))*Math.exp(-u*6):0),2.604+.05*d);
    label.rotation.set(-.78-1.8*d,.12,.089+d,'YXZ')
  }
 }
 return render
}
