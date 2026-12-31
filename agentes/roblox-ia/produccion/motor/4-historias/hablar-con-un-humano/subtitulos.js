import {T,PI,text,rr,key,lerp,env,smooth,clamp} from "./taller.js";
// Segmentos pensados para una pantalla de teléfono. El color sigue la palabra real.
const longitudes=[
 [1,4],[2],[1,4,3,3],[3,2,3,4,2,2,2,2,2,2],
 [1,3,3,2],[2,2],[2,2],[3,3],[1,2,3],[1,2,3],[2,1],
 [1,2,2,2,2,2,1,4],[2,3,2,3,4],[3,3],[1,3,2,2,2],[4,3],
 [3,2,2,2],[2,1,1,3,2,1,2],[2,3,2,3],[1,3,2],[2,2,1],[2],[2,4,2],[2],[2,2,3,2],[1,3,3],[3,1,3],[1,1,2],[1,2,2],[1,2],[2,3,2]
];
function rotulo(c,msg,x,y,size,col,max){
 c.font=size+'px "Lilita One"'; c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
 c.strokeStyle='#11131c';c.fillStyle=col;c.lineWidth=size*.164;
 c.strokeText(msg,x,y+size*.045,max);c.strokeText(msg,x,y,max);c.fillText(msg,x,y,max)
}
export function subtitulos(n,datos){
 const cv=document.createElement('canvas');cv.width=1080;cv.height=1920;
 const c=cv.getContext('2d'),tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;
 tx.minFilter=T.LinearFilter;tx.generateMipmaps=false;
 const m=new T.Mesh(new T.PlaneGeometry(n.ancho,n.alto),
  new T.MeshBasicMaterial({map:tx,transparent:true,toneMapped:false,depthTest:false,depthWrite:false}));
 m.position.z=-1;n.hud.add(m);
 const frases=[];
 for(const d of datos.dialogos){
  let a=0;
  for(let len of longitudes[d.id]){
   const b=a+len;
   if(b>d.words.length)throw Error('Texto de más '+d.id);
   let from=d.words[a][1],to=d.words[b]?.[1]??d.end+.16;
   if(b<d.words.length&&to-d.words[b-1][2]>.38)to=d.words[b-1][2]+.23;
   frases.push({from,to,ws:d.words.slice(a,b),id:d.id,role:d.speaker});a=b;
  }
  if(a!==d.words.length)throw Error('Largo de frase '+d.id+' '+a+' vs '+d.words.length)
 }
 return (t,{telefono=false,flash=0,vhs=false,gps=[],panic=0,shutter=0,impact=0,stars=0}={})=>{
  c.clearRect(0,0,1080,1920);
  if(panic>0){
   let a=c.createRadialGradient(540,900,310,540,900,1140);
   a.addColorStop(0,'#ed242400');a.addColorStop(1,'rgba(238,29,42,'+(.74*panic)+')');c.fillStyle=a;c.fillRect(0,0,1080,1920)
  }
  if(shutter>0){
   c.save();c.globalAlpha=shutter;c.lineWidth=10;c.strokeStyle='white';c.lineCap='round';
   for(let x of [-1,1])for(let y of [-1,1]){c.beginPath();c.moveTo(540+x*287,857+y*405);c.lineTo(540+x*397,857+y*405);c.lineTo(540+x*397,857+y*280);c.stroke()}
   rr(c,143,347,202,62,30,'#08092b99');rr(c,163,360,35,35,20,'#ff3344');text(c,'FOTO',270,379,46,'white');
   c.restore()
  }
  if(impact>0){
   const ran=q=>Math.abs(Math.sin(467.123*q)*100)%1;
   c.save();c.translate(540,910);c.globalAlpha=.9*impact;
   for(let j=0;j<76;j++){
    const angle=j*2*PI/76+Math.sin(t*33+j)*.026;
    c.save();c.rotate(angle);c.fillStyle=j%4?'#ffffe5':'#14233e';c.beginPath();c.moveTo(310+ran(j+Math.floor(t*13))*.56*890,0);c.lineTo(1500,-9);c.lineTo(1500,11);c.fill();c.restore()
   }
   c.restore();
   const v=Math.floor((t-105.5)/.62);
   if(v>=0&&v<=4){const a=(t-105.5)-v*.62;c.save();c.translate(540+Math.sin(v*4.5)*121,501+Math.sin(v*6)*210);c.rotate(v%2?.14:-.14);const z=env(a,0,.067,.36,.56);c.scale(z,z);rotulo(c,['¡PUM!','¡PAF!','¡PUM!','¡TAC!','¡PLOP!'][v],0,0,217,v%2?'#fff1ca':'#ffd337',790);c.restore()}
  }
  for(const [x,y,an] of gps){
   c.save();c.translate(x,y);c.rotate(an);c.lineJoin='round';c.strokeStyle='#15334c';c.lineWidth=9;c.fillStyle='#ffcf29';
   c.beginPath();c.moveTo(0,-49);c.lineTo(37,34);c.lineTo(0,20);c.lineTo(-37,34);c.closePath();c.stroke();c.fill();c.restore()
  }
  if(stars){
   for(let i=0;i<3;i++){
    const angle=t*4.3+2*PI*i/3;
    c.save();c.translate(537+Math.cos(angle)*321,391+Math.sin(angle)*66);c.rotate(t*4.7);c.strokeStyle='#593416';c.lineWidth=7;c.fillStyle='#ffdd24';c.beginPath();
    for(let q=0;q<10;q++){let b=q*PI/5;let radius=q%2?26:56;c.lineTo(radius*Math.cos(b),radius*Math.sin(b))}
    c.closePath();c.stroke();c.fill();c.restore()
   }
  }
  if(flash>0){c.fillStyle='rgba(255,251,229,'+clamp(flash)+')';c.fillRect(0,0,1080,1920)}
  if(vhs){c.save();c.translate(540,784);c.rotate(-.094);rotulo(c,'◀◀',0,0,242,'#fff',464);c.restore()}
  if(t>=8&&t<10.42){
   const a=env(t,8,8.19,10.19,10.41);
   c.save();c.translate(540,275);c.scale(a,a);c.rotate(-.036);
   rr(c,-364,-75,728,157,32,'#142237');rr(c,-350,-61,700,121,21,'#ffda49');text(c,'15 MINUTOS ANTES',0,1,77,'#142237',651);c.restore()
  }
  const f=frases.find(q=>q.from-.012<=t&&t<q.to-.01);
  if(f){
   const idx=Math.max(0,f.ws.findLastIndex(q=>t>=q[1]-.022));
   const words=f.ws.map(x=>x[0].replace(/[«»]/g,''));
   const size=words.length===1?132:110;c.font=size+'px "Lilita One"';
   const widths=words.map(x=>c.measureText(x).width);
   let ancho=widths.reduce((a,b)=>a+b,0)+(words.length-1)*31;
   const k=Math.min(1,889/ancho)*(.91+.09*smooth(t-f.from,-.01,.07)+.033*env(t-f.from,0,.06,.07,.14));
   const y=telefono?1502:t>116?1412:1380;
   c.save();c.translate(527,y);c.scale(k,k);
   let x=-ancho/2;
   for(let j=0;j<words.length;j++){
    const active=j===idx;
    const color=active?(f.role==='Bot'?'#74f5ea':f.role==='Sheyla'?'#ffabc8':'#ffdc42'):'#fff';
    const a=env(t-f.ws[j][1],-.029,.056,.065,.149);
    rotulo(c,words[j],x+widths[j]/2,-5*a,size*(1+.048*a),color,1.07*widths[j]);x+=widths[j]+31
   }
   c.restore()
  }
  tx.needsUpdate=true
 }
}
