// Primitivas, rotulación pintada y objetos cotidianos del episodio.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {textura, azar} from 'motor/piezas.js';
export {T,textura,azar};
export const PI=Math.PI,V=(...v)=>new T.Vector3(...v),clamp=v=>Math.max(0,Math.min(1,v));
export const smooth=(x,a=0,b=1)=>{const q=clamp((x-a)/(b-a));return q*q*(3-2*q)};
export const lerp=(a,b,k)=>a+(b-a)*k;
export const env=(t,a,b,c,d)=>smooth(t,a,b)*(1-smooth(t,c,d));
export function key(t,pts){
 if(t<=pts[0][0])return pts[0][1];
 for(let j=1;j<pts.length;j++)if(t<=pts[j][0])return lerp(pts[j-1][1],pts[j][1],smooth(t,pts[j-1][0],pts[j][0]));
 return pts.at(-1)[1]
}
const geometries=new Map(),materials=new Map();
function once(dict,k,f){if(!dict.has(k))dict.set(k,f());return dict.get(k)}
export const mat=(c,p={})=>typeof c==='object'?c:once(materials,c+JSON.stringify(p),()=>new T.MeshStandardMaterial({color:c,roughness:.59,...p}));
export const glow=c=>once(materials,'glow'+c,()=>new T.MeshBasicMaterial({color:c,toneMapped:false}));
export const glossy=c=>mat(c,{roughness:.22,metalness:.08});
export const gold=mat('#edb34b',{metalness:.51,roughness:.24});
export function put(p,o,x,y,z,rx=0,ry=0,rz=0){o.position.set(x,y,z);o.rotation.set(rx,ry,rz);p.add(o);return o}
export const group=(p,x=0,y=0,z=0,...r)=>put(p,new T.Group(),x,y,z,...r);
export function mesh(p,g,c,...loc){let o=new T.Mesh(g,mat(c));o.receiveShadow=true;o.castShadow=true;return put(p,o,...loc)}
export const box=(p,c,w,h,d,r,...loc)=>mesh(p,once(geometries,['b',w,h,d,r].join(),()=>r?new RoundedBoxGeometry(w,h,d,2,Math.min(r,w*.49,h*.49,d*.49)):new T.BoxGeometry(w,h,d)),c,...loc);
export function ball(p,c,w,h,d,...loc){
 const o=mesh(p,once(geometries,'s',()=>new T.SphereGeometry(1,20,14)),c,...loc);o.scale.set(w,h,d);return o
}
export function cyl(p,c,r,h,...loc){return mesh(p,once(geometries,['c',r,h].join(),()=>new T.CylinderGeometry(r,r,h,32)),c,...loc)}
export function ring(p,c,r,t,...loc){return mesh(p,once(geometries,['r',r,t].join(),()=>new T.TorusGeometry(r,t,10,36)),c,...loc)}
export function cord(p,c,pts,r=.02){return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(v=>V(...v))),24,r,8,false),c,0,0,0)}
export function rr(c,x,y,w,h,r,f){c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=f;c.fill()}
export function text(c,msg,x,y,sz,col='#fff',max=9999,face='"Lilita One",sans-serif',weight='normal'){
 c.textBaseline='middle';c.textAlign='center';c.fillStyle=col;c.font=weight+' '+sz+'px '+face;c.fillText(msg,x,y,max)
}
export function printed(p,w,h,x,y,z,draw,W=512,H=Math.max(48,Math.round(W*h/w)),light=false){
 const map=textura(W,H,draw);
 const m=light?new T.MeshBasicMaterial({map,transparent:true,toneMapped:false}):new T.MeshStandardMaterial({map,transparent:true,roughness:.66,alphaTest:.2});
 const o=mesh(p,new T.PlaneGeometry(w,h),m,x,y,z);o.castShadow=false;return o
}
export function sign(p,msg,w,h,x,y,z,bg,fg='#fff',sz=.75){
 const a=group(p,x,y,z);box(a,bg,w,h,.115,.055,0,0,0);
 printed(a,w*.94,h*.95,0,0,.059,(c,W,H)=>text(c,msg,W/2,H*.52,H*sz,fg,W*.96),768);
 return a
}
export function saltena(p,x=0,y=0,z=0){
 const g=group(p,x,y,z);ball(g,glossy('#e18726'),.49,.235,.26,0,0,0);
 for(let i=0;i<=13;i++){
  const a=i/13*Math.PI;
  ball(g,'#b9591d',.072,.06,.049,.448*Math.cos(a),.217*Math.sin(a),.038,.01,-.35,a-1);
  ball(g,'#ffc857',.061,.038,.051,.442*Math.cos(a),.24*Math.sin(a),.053,0,0,a+.45)
 }
 const ran=azar(11);
 for(let i=0;i<27;i++){let u=ran()*1.85-.92,v=(ran()-.46)*1.52;if(u*u+v*v>.92)continue;
 ball(g,'#b2692c',.018,.013,.006,.48*u,.231*v,.26*Math.sqrt(1-u*u-v*v))}
 return g
}
export function badge(p,nombre,role,c,scale=1){
 const g=group(p);
 box(g,c,.62,.42,.049,.02,0,0,0);box(g,'#f9faf9',.58,.35,.032,.014,0,-.018,.022);
 box(g,'#4b5a68',.13,.082,.074,.015,0,.20,0);
 printed(g,.56,.319,0,-.018,.04,(ctx,w,h)=>{
  text(ctx,nombre,w/2,h*.36,h*.54,'#102742',w*.93);
  rr(ctx,4,.66*h,w-8,h*.32,.05*h,c);text(ctx,role,w/2,h*.83,h*.285,'#fff',w*.94)
 },320);g.scale.setScalar(scale);return g
}
export function phone(p,color='#19334a'){
 const g=group(p);box(g,glossy(color),.628,1.088,.101,.05,0,0,0);
 box(g,'#12182c',.591,1.052,.047,.023,0,0,.038);
 const screen=box(g,glow('#e5fbf9'),.547,.968,.014,.006,0,-.006,.061);
 box(g,'#091422',.173,.037,.021,.01,0,.458,.066);
 box(g,glossy('#202535'),.307,.29,.048,.024,-.117,.339,-.059);
 for(let i=0;i<3;i++){let a=i*PI*2/3;let x=-.117+.086*Math.cos(a), y=.339+.086*Math.sin(a);cyl(g,'#0b1524',.066,.026,x,y,-.095,PI/2);cyl(g,glossy('#345983'),.039,.034,x,y,-.098,PI/2)}
 ball(g,glow('#fbf1d8'),.025,.025,.025,.09,.4,-.058);
 ring(g,mat('#cddeeb',{metalness:.43}),.078,.012,0,-.115,-.057);
 g.userData.screen=screen;
 return g
}
export function chair(p,color='#284462',trim='#192939'){
 const g=group(p);box(g,trim,2.22,.23,1.73,.11,0,1.02,.03);box(g,color,2.18,.26,1.75,.13,0,1.2,.04);
 box(g,trim,1.96,2.1,.27,.13,0,2.06,-.75,-.13);box(g,color,1.91,2,.28,.139,0,2.06,-.65,-.13);
 cyl(g,trim,.137,1,0,.64,0);
 for(let i=0;i<5;i++){let a=group(g,0,.22,0,0,i*PI*2/5,0);box(a,trim,.129,.123,.945,.043,0,0,.48);cyl(a,'#101b29',.13,.139,0,-.08,.91,0,0,PI/2)}
 return g
}
export function palm(p,x,y,z,k=1,c='#ffdfba'){
 const g=group(p,x,y,z);g.scale.setScalar(k);cyl(g,c,.37,.78,0,.39,0);cyl(g,'#71432e',.35,.027,0,.782,0);cyl(g,gold,.385,.04,0,.65,0);
 const ran=azar(42);
 for(let i=0;i<12;i++){let a=group(g,0,.7,0,0,2.399*i,0);let h=.75+ran()*1.2;
 ball(a,['#21846e','#239a63','#82be5f','#168172'][i%4],.19,h*.55,.068,0,h*.48,.38,.23+ran()*.51)}
 return g
}
