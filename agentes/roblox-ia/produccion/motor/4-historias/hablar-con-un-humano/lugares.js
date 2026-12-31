// Cuatro ángulos del mismo edificio y un único corte al salón de uñas.
import {T,PI,box,ball,cyl,group,cord,put,ring,gold,printed,text,rr,mat,glossy,glow,chair,palm,phone,saltena,sign,azar,smooth} from './taller.js';
const dark='#1e3949',teal='#017f83',mint='#b4e1df',ice='#ebf8f4',wood='#c27842',cedar='#a65b35',navy='#14334d',coral='#dd3b2a',steel='#73919e',wall='#dbe5df';
function room(p,col,tiles,back=-5.4){
 const g=group(p);
 box(g,col,32,15,.24,0,0,6.5,back);
 box(g,tiles,31,.28,32,.035,0,-.15,4);
 for(let i=-5;i<=5;i++){
   box(g,'#72909b',.015,.007,24,0,i*2.65,-.008,4);
   box(g,'#72909b',30,.007,.015,0,0,-.008,3+i*2.65)
 }
 box(g,ice,30,.29,.13,0,0,.185,back+.15);
 box(g,ice,30,.21,20,0,0,13.8,1);
 for(let i=-1;i<=1;i++)for(let j=0;j<3;j++){
  box(g,glow('#ffffe8'),3.26,.085,.89,.027,i*5,8.135,j*5-3);
  box(g,'#ccced2',3.39,.079,1,.015,i*5,8.184,j*5-3);
  for(let k of [-1,1])box(g,'#acbdbb',.026,5.57,.026,0,i*5+k*1.321,10.968,j*5-3)
 }
 for(let s of [-1,1])box(g,col,.34,12,22,.01,s*10.7,5,2);
 return g
}
function windows(p,x,y,z,w,h){
 const g=group(p,x,y,z);box(g,navy,w+.18,h+.18,.16,.046,0,0,0);
 printed(g,w,h,0,0,.095,(c,W,H)=>{
  const grad=c.createLinearGradient(0,0,0,H);grad.addColorStop(0,'#64c5f2');grad.addColorStop(.66,'#fef8dc');grad.addColorStop(1,'#8ec8e1');
  c.fillStyle=grad;c.fillRect(0,0,W,H);const r=azar(13);c.fillStyle='#fff8dd';c.beginPath();c.arc(.78*W,.21*H,.112*H,0,2*PI);c.fill();
  for(let i=0;i<10;i++){let x=r()*W,y=r()*H*.41;rr(c,x,y,190,28,14,'#ffffff96');rr(c,x+32,y-20,115,43,21,'#ffffff96')}
  for(let j=0;j<2;j++)for(let i=-1;i<18;i++){
   let x=i*W/16,y=H*(.27+.42*r()+.22*j),ww=58+74*r();
   rr(c,x,y,ww,H,2,j===1?'#72a7b9':'#98bfd0');
   rr(c,x+ww*.76,y,ww*.25,H,1,'#729fb1');
   for(let f=0;f<7;f++)rr(c,x+7,y+11+f*28,ww*.56,10,1,'#d0e5ec')
  }
  c.fillStyle='#ffffff44';c.beginPath();c.moveTo(.15*W,0);c.lineTo(.34*W,0);c.lineTo(.16*W,H);c.lineTo(-.02*W,H);c.fill()
 },1408,640,true);
 for(let i=1;i<4;i++)box(g,dark,.086,h,.13,.011,-w/2+w*i/4,0,.15);
 box(g,dark,w,.075,.123,.012,0,-.88,.146);
 for(let i=0;i<5;i++)box(g,'#e3f2eb',w+.2,.089,.18,.014,0,h/2-i*.166,.215,-.28);
 return g
}
function shelving(g,x,z,col=teal){
 const u=group(g,x,0,z);
 box(u,dark,3.12,4.6,.18,.028,0,2.3,-.41);
 for(let a of [-1,1])box(u,col,.132,4.65,.99,.021,a*1.52,2.32,0);
 for(let i=0;i<5;i++){box(u,wood,3.04,.129,.993,.026,0,i*1.12+.11,0)}
 for(let f=0;f<4;f++){
  if(f===2){box(u,'#e0ac6c',1.65,.78,.8,.05,-.52,2.83,0);box(u,ice,.61,.25,.025,.01,-.53,2.92,.411);continue}
  for(let i=0;i<(f===1?6:9);i++){
   const b=group(u,-1.27+i*.308,f*1.12+.16,0,0,0,i>6?-.11:0),h=.84+.1*Math.cos(2*i+f);
   box(b,[teal,ice,coral,'#e8a23d','#466395',ice][(i+f)%6],.276,h,.695,.018,0,h/2,0);
   box(b,'#fef1d8',.159,.258,.018,.008,0,h*.63,.35);cyl(b,dark,.045,.03,0,.183,.353,PI/2)
  }
 }
 palm(u,-.64,4.68,0,.78,'#eff4e0');return u
}
function logo(p,x,y,z){
 const a=group(p,x,y,z);
 // Rótulo de ficción del área comercial.
 printed(a,3.35,1.44,0,0,.13,(c,w,h)=>{
  text(c,'Sofía',.5*w,.35*h,.838*h,'#fff4e5',.98*w);
  text(c,'C O M E R C I A L',.5*w,.86*h,.176*h,'#a9f5e7',.95*w,'Arial','900')
 },776,336);
 return a
}
function board(p,x,y,z){
 const g=group(p,x,y,z);box(g,dark,3.7,2.45,.18,.082,0,0,0);
 printed(g,3.56,2.31,0,0,.102,(c,w,h)=>{
  rr(c,0,0,w,h,18,'#faf6e8');text(c,'VENTAS',w/2,44,43,'#184963',w*.92);
  for(let i=0;i<7;i++){
   const hh=67+29*i+53*Math.sin(i*1.55);
   rr(c,51+92*i,h-44-hh,69,hh,8,i===6?'#f47942':'#42bcb0')
  }rr(c,29,h-45,w-58,5,2,'#123655')
 },738,465);
 for(let i=0;i<3;i++)box(g,['#fdd34c','#eca089','#8fdec3'][i],.364,.36,.02,.009,-1.46+i*.43,.61,.145,0,0,.09*i);
 return g
}
function desk(p,x,y,z,w=5.86){
 const a=group(p,x,y,z);
 box(a,wood,w,.214,1.77,.069,0,2.064,0);
 box(a,'#e9b06a',w-.039,.06,1.755,.023,0,2.147,0);
 box(a,'#274858',w-.44,1.49,.14,.045,0,1.197,.648);
 for(let q of [-1,1])box(a,dark,.212,1.957,1.51,.05,q*(w/2-.26),.976,0);
 return a
}
function monitor(p,x,y,z,side=0){
 const g=group(p,x,y,z,0,side);
 box(g,dark,.84,.059,.48,.025,0,.035,0);box(g,steel,.19,.47,.116,.012,0,.264,0);
 box(g,'#152c43',1.993,1.24,.14,.055,0,.95,0);
 box(g,glow('#285c70'),1.9,1.13,.066,.022,0,.951,-.055);
 box(g,steel,.52,.099,.011,.005,0,.96,.071);
 return g
}
function mug(p,x,z,col=teal){
 const u=group(p,x,2.434,z);cyl(u,glossy(col),.234,.506,0,0,0);cyl(u,'#4a2820',.202,.019,0,.252,0);ring(u,col,.129,.043,-.226,.01,0);return u
}
function notebook(p,x,z,col){
 const g=group(p,x,2.206,z,0,-.14);
 box(g,col,.85,.068,.99,.025,0,.013,0);
 for(let i=0;i<4;i++)box(g,ice,.789,.006,.92,.002,0,.05+i*.007,0,0,.02*i,0);
 for(let i=0;i<4;i++)box(g,steel,.523,.006,.017,0,0,.081,-.3+.087*i);
 box(g,navy,.065,.065,.763,.024,.21,.12,.087,0,.25,0)
}
export function oficina(p){
 const g=group(p);room(g,'#c0d9d8','#9dbbc2');
 windows(g,-3.7,4.22,-5.17,8.6,6.38);
 box(g,teal,5.1,8.9,.154,.027,2.75,4.1,-5.12);
 logo(g,2.26,5.57,-5);
 for(let i=0;i<13;i++)box(g,wood,.155,8.1,.25,.022,5.15+i*.296,4,-4.83);
 shelving(g,4.29,-3.61);palm(g,-3.35,0,-1.202,1.87);board(g,-5.8,3.95,-3.73);
 const work=desk(g,0,0,1.614),seat=chair(g);monitor(work,-2.06,2.19,-.099,.448);
 box(work,'#3b5063',1.149,.073,.455,.029,-1.386,2.212,-.043,0,.13);
 notebook(work,1.97,.025,teal);mug(work,1.233,-.173,'#277881');
 const label=sign(work,'JULIO',1.54,.373,.142,2.361,.645,navy,ice,.82);
 printed(work,2.48,.483,0,1.637,.736,(c,w,h)=>text(c,'COMERCIAL',w/2,h/2,h*.87,ice,w*.92),768);
 cyl(work,'#e2eff5',.65,.051,-.57,2.211,-.114);
 cyl(work,'#fff6e9',.55,.04,-.57,2.231,-.114);
 const pie=saltena(work,-.57,2.48,-.114);pie.rotation.y=.29;
 const cel=phone(work,'#114975');cel.rotation.set(-PI/2,0,.11);cel.position.set(.516,2.246,-.246);
 const caja=group(work,2.532,2.164,-.34);
 cyl(caja,teal,.223,.487,0,.252,0);
 for(let j=0;j<4;j++)cyl(caja,['#e33531','#e6ad37',navy,ice][j],.039,.799,-.117+.081*j,.572,0,0,0,(1.65-j)*.19);
 return {g,seat,work,pie,cel,label}
}
export function ventas(p){
 const g=group(p);room(g,'#dee7db','#abc1c4',-11);
 box(g,teal,8,2,.19,.034,0,7.235,-5.41);
 for(let sign of [-1,1]){
  box(g,teal,1.365,6.48,.2,.022,sign*3.677,3.16,-5.41);
  box(g,'#557484',.14,6.49,4.5,.011,sign*3.052,3.22,-7.26);
 }
 for(let side of [-1,1]){
  windows(g,side*7,4.1,-5.7,5.5,6.31);
  palm(g,side*4.41,.03,-3.349,1.45,'#e7a954');
  box(g,navy,.338,6.47,.66,.042,side*3.109,3.236,-4.88);
  box(g,steel,.163,6.44,.72,.032,side*2.986,3.22,-4.78);
 }
 box(g,dark,6.5,.29,.656,.033,0,6.464,-4.82);
 sign(g,'VENTAS   •   SOFÍA',4.689,.861,0,7.162,-5.118,'#124b5e','#fff4ca',.76);
 box(g,'#516575',5.86,6.397,.14,.011,0,3.18,-9.54);
 for(let i=-4;i<=4;i++)box(g,'#4a616d',.026,6,.089,.012,i*.63,3.067,-9.432);
 const doors=[-1,1].map(sign=>{
   const d=group(g,sign*1.483,3.17,-4.756);
   box(d,'#a2b9c5',2.966,6.349,.158,.022,0,0,0);
   for(let j=-1;j<2;j++)box(d,'#b3c9ce',.063,6.302,.043,.021,.823*j,0,.075);
   box(d,steel,2.938,.105,.111,.019,0,-1.167,.055);return d
 });
 const control=sign(g,'▲ 3',.592,1.11,3.59,3.068,-5.241,dark,'#90ffe6',.362);
 return {g,doors}
}
export function boxventas(p){
 const g=group(p);room(g,'#c6e8e6','#97aeaa');
 windows(g,3.79,4.4,-5.01,8.267,6.302);
 box(g,teal,6.9,8.3,.194,.02,-3.765,4,-5.067);board(g,-2.099,4.958,-4.882);
 shelving(g,3.18,-3.04);
 const table=desk(g,.876,0,-1.68,5.24);monitor(table,1.04,2.18,0,-.24);
 for(let i=0;i<2;i++) {
  const pack=group(g,-1.637,1.063+1.06*i,.015,0,i*.15);
  box(pack,'#cb9054',1.723,1.056,1.395,.037,0,0,0);
  box(pack,'#ffdb92',.192,1.079,1.41,.014,0,0,0);
  printed(pack,1.1,.468,-.115,.07,.71,(c,w,h)=>{rr(c,0,0,w,h,12,'#fcf8e9');text(c,'SOFÍA',w/2,h*.53,h*.72,'#93492b',w*.78)})
 }
 palm(g,-2.735,0,-2.882,1.32);palm(g,2.73,2.166,-1.69,.8);
 return {g}
}
const pink='#e56888',peach='#f8bcaf',rouge='#9f244e',orchid='#db669e',pale='#ffeddc',gum='#ff9ca2';
function bottle(p,x,y,z,tone,scale=1){
 const g=group(p,x,y,z);g.scale.setScalar(scale);
 box(g,glossy(tone),.312,.354,.302,.069,0,.181,0);
 cyl(g,gold,.105,.07,0,.371,0);cyl(g,'#371c34',.087,.304,0,.54,0);
 box(g,ice,.172,.114,.015,.007,0,.174,.15);
 ring(g,gold,.039,.008,0,.176,.169);return g
}
export function salon(p){
 const g=group(p);room(g,'#f4ab9e','#ffe5ce');
 const tones=['#cc1043','#d66499','#bd0b4c','#f4b225','#fb8872','#bd225a','#b9a2fe','#ea2253'];
 for(let i=0;i<16;i++)box(g,'#fbc8b9',.078,8.33,.137,.037,-.732+i*.305,4.031,-5.221);
 for(let side of [-1,1]){
  const c=group(g,side*3.68,0,-4.71);
  box(c,'#c95471',3.646,5.223,.32,.14,0,2.631,0);
  cyl(c,'#c95471',1.82,.33,0,5.099,0,PI/2);
  for(let j=0;j<4;j++){
   box(c,gold,3.29,.118,.55,.045,0,1.167+j*1.087,.297);
   for(let b=0;b<7;b++)bottle(c,(b-3)*.426,1.226+j*1.087,.373,tones[(b+j*3+(side+1))%8],1.03)
  }
  ring(c,glow('#ffeca6'),.675,.062,0,5.928,.226);
  for(let i=0;i<6;i++)ball(c,glow('#fff7e0'),.091,.091,.091,side*1.742,1.306+i*.81,.322)
 }
 const disk=cyl(g,'#d55774',1.682,.29,0,5.09,-4.83,PI/2);
 ring(g,gold,1.664,.067,0,5.09,-4.662);
 printed(g,2.945,1.79,0,5.09,-4.613,(c,w,h)=>{
   c.shadowBlur=17;c.shadowColor='#ffdaab';text(c,'Luna',w*.5,h*.39,h*.71,'#fff9d8',w*.94);
   text(c,'U Ñ A S',w*.50,h*.82,h*.205,'#ffedd1',w*.96,'Arial','bold')
 },726,431,true);
 for(let i of [-1,1]){
  cyl(g,gold,.03,2.492,2.04*i,7.05,-2.746);
  ball(g,glow('#fff4c4'),.342,.37,.35,2.04*i,5.83,-2.746);
  cyl(g,gold,.169,.211,2.04*i,6.156,-2.746)
 }
 palm(g,-3.23,.04,-2.26,1.72,pale);palm(g,4.874,.03,-2.182,1.63,peach);
 const seat=chair(g,'#ec7993',rouge);
 box(seat,pink,2.48,2.96,.527,.249,0,2.496,-.987,-.16);
 for(let i=-3;i<=3;i++)box(seat,'#f68499',.31,2.93,.467,.136,i*.332,2.526,-.878,-.16);
 const table=group(g,0,0,1.604);box(table,pale,5.72,.176,2.128,.082,0,2.167,0);
 box(table,gold,5.684,.09,2.121,.039,0,2.055,0);
 for(let q of [-1,1])cyl(table,gold,.091,2.077,q*2.33,1.029,0);
 box(table,'#d36684',2.92,.365,.84,.172,-.132,2.43,-.31);
 for(let k=0;k<5;k++)bottle(table,-2.443+.394*k,2.253,.69,tones[k],.85+.19*(k%2));
 const cel=phone(table,'#e0447b');cel.rotation.set(-PI/2,0,.21);cel.position.set(.64,2.319,.535);
 for(let j=0;j<2;j++)bottle(table,2.39-j*.44,2.267,.28,tones[j+3],.95);
 const macro=group(p,0,0,0);
 // Primer plano independiente de la misma mano y la lima giratoria.
 box(macro,peach,8,.19,8,.087,0,-.12,0);box(macro,'#e8839a',2.637,.389,1.076,.175,0,.18,-.195);
 const hand=group(macro,-.16,.737,-.011);
 box(hand,'#e94780',1.29,.79,2.788,.179,0,0,-2.152);box(hand,gold,1.38,.871,.143,.058,0,0,-.872);
 box(hand,'#f4bd94',1.433,.728,1.476,.184,0,0,-.115);
 for(let j=0;j<4;j++){
  const x=(j-1.5)*.321;
  box(hand,glossy(j===2?'#ffb8cb':'#dc1952'),.287,.136,.584,.068,x,.34,.382);
  box(hand,j===2?gold:'#ffc8df',.279,.124,.085,.036,x,.347,.643);
  box(hand,'#ffebf3',.036,.024,.299,.011,x-.076,.407,.324);
 }
 const pen=group(macro);const spin=group(pen);
 cyl(spin,steel,.079,.433,0,.218,0);cyl(spin,'#dfc0ab',.103,.227,0,.103,0);
 for(let i=0;i<3;i++)box(spin,'#bb947d',.015,.21,.045,.003,[.083,0,-.083][i],.102,[.038,.089,.038][i]);
 cyl(pen,glossy('#faf7fc'),.144,1.58,0,1.116,0);cyl(pen,gold,.149,.129,0,.577,0);
 box(pen,'#e9ad88',.74,.93,.79,.125,.128,1.35,.173);
 box(pen,'#ffd3db',.8,1.62,.854,.151,.193,2.44,.176);
 for(let k=0;k<4;k++)bottle(macro,-1.577+k*.465,.052,-1.775,tones[k],1.09);
 return {g,table,seat,macro,pen,hand,spin,cel}
}
