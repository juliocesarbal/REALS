import {T,group,phone,box,PI,glossy,glow,key,textura,printed,text,rr,ball,env,clamp,smooth} from './taller.js';
const ink='#102738',mint='#078981',ivory='#fffae8',yellow='#ffcc27';
const barra=(c,x1,y1,x2,y2,r,col)=>{c.lineWidth=r;c.strokeStyle=col;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke()};
function avatar(c,x,y,s,bot){
 c.save();c.translate(x,y);c.scale(s,s);
 rr(c,-80,-80,160,160,80,bot?'#2ae3cc':'#f43b49');
 if(bot){
  rr(c,-55,-42,110,91,26,ink);barra(c,0,-40,0,-64,7,ink);rr(c,-11,-72,22,22,11,ink);
  for(let i of [-1,1])rr(c,24*i-6,-15,12,23,6,'#4de6dd');
  barra(c,-18,24,18,24,6,'#4de6dd')
 }else{
  rr(c,-55,-54,110,107,16,'#fbc08f');rr(c,-57,-61,114,34,12,'#51251c');
  for(let i of [-1,1]){rr(c,23*i-12,-7,24,28,11,'white');rr(c,23*i-8,-3,16,21,8,ink)}
  c.strokeStyle=ink;c.lineWidth=5;c.beginPath();c.arc(0,22,12,.1*PI,.9*PI);c.stroke()
 }
 c.restore()
}
function screen(c,w,h,t,mode){
 c.fillStyle='#e8f0ec';c.fillRect(0,0,w,h);
 const title=mode==='grupo'?'Sofía · Ventas':mode==='llamar'?'Sheyla':mode==='mapa'?'Cómo llegar':mode==='reinicio'?'Ajustes':'Sofía · Reclamos';
 c.lineCap='round';c.lineJoin='round';
 rr(c,0,0,w,210,0,ink);text(c,'08:15',98,38,32,'#fff');rr(c,603,21,58,27,7,'#f1fffe');
 rr(c,608,26,37,17,4,ink);text(c,'‹',54,129,91,ivory);avatar(c,145,127,.694,mode!=='llamar'&&mode!=='mapa');
 text(c,title,430,113,53,ivory,407);text(c,mode==='mapa'?'Ruta en vivo':mode==='grupo'?'Mensajes del equipo':'En línea',430,166,28,'#a1ebdd',426,'Arial','bold');
 const bubble=(y,lines,side,sc=1)=>{
  const h=51*lines.length+61, x=side?104:30;
  c.save();c.translate(x,y);c.scale(sc,sc);
  rr(c,0,5,580,h,34,'#a3c6c633');rr(c,0,0,580,h,34,side?'#a9ead2':'#fff');
  lines.forEach((l,i)=>text(c,l,290,48+51*i,45,ink,550));text(c,side?'✓✓':'•••',532,h-18,24,mint);
  c.restore()
 };
 function button(y,label,color=mint,k=1){c.save();c.translate(360,y);c.scale(k,k);rr(c,-304,6,608,111,48,'#12324843');rr(c,-304,0,608,111,48,color);text(c,label,0,58,50,ivory,555);c.restore()}
 const pop=at=>.865+.135*smooth(t,at,at+.15)+.08*env(t,at,at+.12,at+.13,at+.264);
 if(mode==='mapa'){
  rr(c,0,210,w,h-210,0,'#bbddc6');
  for(let j=0;j<4;j++)for(let l=0;l<6;l++)rr(c,-144+235*j,233+172*l,201,140,21,(l+j)%5===2?'#8fc4b2':'#f7eed5');
  for(let i=0;i<=2;i++)barra(c,76+235*i,210,76+235*i,1050,26,'#fff');
  for(let i=0;i<4;i++)barra(c,0,386+i*172,720,386+i*172,26,'#fff');
  c.strokeStyle='#2455a3';c.lineWidth=24;c.beginPath();c.moveTo(77,987);c.lineTo(77,732);c.lineTo(547,732);c.lineTo(547,558);c.lineTo(360,558);c.lineTo(360,505);c.stroke();
  let up=Math.sin(t*7);rr(c,43,933,68,68,34,'white');rr(c,54,944,46,46,23,'#2753af');
  c.fillStyle='#d72d40';c.beginPath();c.moveTo(297,422);c.lineTo(365,556);c.lineTo(425,422);c.fill();
  avatar(c,360,399+up*5,1.31,false);rr(c,178,575,364,104,32,ink);text(c,'JULIO',360,629,70,ivory);
  rr(c,44,844,632,283,39,'#fffeeb');text(c,'Comercial',360,920,72,ink);
  text(c,'Escritorio de Julio',360,1013,55,mint);text(c,'A 3 metros',360,1080,40,'#52768e')
 }else if(mode==='grupo'){
  let items=['¿A quién le respondió?','A mí me dejó en visto.','A mí tampoco.','¿Julio?','¡Julio!'];
  items.forEach((x,i)=>{let a=18.09+.343*i;if(t>a)bubble(249+i*146,[x],false,pop(a))})
 }else if(mode==='llamar'){
  rr(c,0,200,w,h,0,ink);text(c,'S',360,511,177,'#ffbabe');text(c,'Sheyla',360,714,96,ivory);
  text(c,'Especialista',360,814,57,'#8fead9');
  button(1000,t>69?'En altavoz':'Llamando…','#237d76')
 }else if(mode==='reinicio'){
  avatar(c,360,480,1.73,true);text(c,'Bot de reclamos',360,725,71,ink,640);
  const done=t>90.36;button(882,done?'¡En línea!':'Reiniciar bot',done?mint:'#dc4261',1-.088*env(t,90.26,90.36,90.37,90.5))
 }else if(mode==='humano'){
  bubble(278,['¿En qué te podemos','ayudar?'],false);
  button(573,'Hacer un reclamo','#3b596e');button(726,'Hablar con un humano',mint,1-.08*env(t,55.66,55.85,55.89,56.04))
 }else if(mode==='foto'){
  avatar(c,360,425,1.35,true);bubble(625,['Para completar tu','reclamo, adjuntá una','foto del problema.'],false);
  if(t>95.13)button(907,'Abrir cámara',mint,pop(95.13))
 }else{
  const item=(at,y,l,who)=>{if(t>at)bubble(y,[l],who,pop(at))};
  item(23.76,265,'Me faltan dos cajas.',1);item(25.66,408,'Me faltan dos cajas.',0);
  item(30.05,589,'Julio no sabe lo que hace.',1);item(32.16,731,'Julio no sabe lo que hace.',0);
  for(let u of [24.27,30.6])if(t>u&&t<u+1.33)text(c,'Escribiendo…',244,u<25?490:804,42,mint)
 }
 rr(c,252,h-39,216,10,5,mode==='llamar'?'#fff':ink)
}
// Mismo diseño en las manos de los actores y en los insertos que llenan el cuadro.
export function detalle(p,mode,t){
 return printed(p,.55,.974,0,-.006,.071,(c,w,h)=>screen(c,w,h,t,mode),720,1280,true)
}
export function gadget(cam){
 const root=group(cam);const p=phone(root,'#e34926');
 const panel=printed(p,.55,.974,0,-.006,.071,()=>{},720,1280,true);
 const clicker=group(root);box(clicker,'#e5a56a',.251,.36,.217,.06,0,0,0);
 box(clicker,'#ed285f',.13,.135,.045,.018,.014,-.03,.096);
 const grip=group(root);box(grip,'#dd925e',.271,.416,.238,.078,-.343,-.284,-.027,0,.18,-.23);
 box(grip,'#fff0cd',.342,.551,.321,.049,-.395,-.625,-.048,0,0,-.25);
 return (mode,t,k=0)=>{
  root.visible=!!mode;if(!mode)return;
  root.position.set(.016*Math.sin(t*3),.093+.01*Math.cos(t*4)-.194*(1-k),-2.351-.193*(1-k));
  root.rotation.set(.017,-.079+.057*Math.sin(t*2),.034*Math.sin(2.7*t));
  const nail=mode==='reinicio',tap=nail?90.37:55.84;
  p.children[0].material=glossy(nail?'#f57ab6':'#132945');
  grip.visible=!nail;clicker.visible=nail||mode==='humano';clicker.children[1].visible=nail;
  const j=env(t,tap-.56,tap-.025,tap+.023,tap+.344);
  clicker.position.set(.58-.396*j,-.676+(nail?.264:.39)*j,.25-.065*j);clicker.rotation.z=.545;
  panel.material.map.volverADibujar((c,w,h)=>screen(c,w,h,t,mode))
 }
}
