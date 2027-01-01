import * as T from '../three.module.js'
import {azar,sat,suave} from './curvas.mjs'

// Cifras de nueve alturas. Las bombillas interiores recorren el contorno
// mientras las cuatro piezas del rótulo se asientan sobre el pueblo.
const cifras={
  2:['0111110','1111111','1100011','0000111','0011110','0111000','1110000','1111111','1111111'],
  0:['0111110','1111111','1100011','1100011','1100011','1100011','1100011','1111111','0111110'],
  7:['1111111','1111111','0000111','0000110','0001110','0011100','0011000','0111000','0111000']
}
function estrella(c,x,y,r,tono){
  c.save()
  c.fillStyle=tono;c.shadowBlur=r*.91;c.shadowColor='#ffb540'
  c.beginPath()
  for(let j=0;j<8;j++){
    const a=j*Math.PI/4
    c.lineTo(x+Math.cos(a)*r*(j%2?.24:.78),y+Math.sin(a)*r*(j%2?.24:1))
  }
  c.closePath()
  c.fill();c.restore()
}
function numero(c,n,x,y,u,t,k){
  const patron=cifras[n]
  const w=16
  const cubos=[]
  for(let j=0;j<9;j++)for(let i=0;i<7;i++)if(patron[j][i]==='1')cubos.push([i*w,j*w])
  c.save()
  c.translate(x,y+34*(1-u))
  c.rotate((1-u)*(k%2?.18:-.18))
  const escala=.43+.57*u+.087*Math.sin(u*Math.PI)
  c.scale(escala,escala)
  c.translate(-3.5*w,-4.5*w)
  c.globalAlpha=u
  for(const [borde,tono,z] of [[6,'#200f39',8],[5,'#2b183b',0],[3,'#974126',8],[2,'#bc5624',4],[2,'#fff6c2',0]]){
    c.fillStyle=tono
    for(const [a,b] of cubos)c.fillRect(a-borde,b-borde+z,w+2*borde,w+2*borde)
  }
  const oro=c.createLinearGradient(0,0,0,9*w)
  oro.addColorStop(0,'#ffffdf')
  oro.addColorStop(.23,'#ffea84')
  oro.addColorStop(.5,'#ffc13c')
  oro.addColorStop(.51,'#ffab26')
  oro.addColorStop(.9,'#ff9818')
  oro.addColorStop(1,'#ffe05b')
  for(const [a,b] of cubos){
    c.fillStyle=oro
    c.fillRect(a,b,w,w)
    c.fillStyle='#ffffe92d'
    c.fillRect(a,b,w,1)
    c.fillRect(a,b,1,w)
    if((a+b)%32===0){
      c.fillStyle='#fffbd3'
      c.globalAlpha=u*(.36+.64*(.5+.5*Math.cos(t*7+(a+b)/32+k)))
      c.fillRect(a+6,b+6,4,4)
      c.globalAlpha=u
    }
  }
  c.restore()
}

export function saludo(render,portada=false){
  const lienzo=document.createElement('canvas')
  lienzo.width=1440;lienzo.height=2560
  const c=lienzo.getContext('2d')
  c.scale(2,2)
  const textura=new T.CanvasTexture(lienzo)
  textura.colorSpace=T.SRGBColorSpace
  textura.generateMipmaps=false
  textura.minFilter=T.LinearFilter
  const plano=new T.Mesh(new T.PlaneGeometry(2,2),
    new T.MeshBasicMaterial({map:textura,transparent:true,depthTest:false,depthWrite:false}))
  const cam=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const rng=azar(19)
  const confeti=Array.from({length:112},(_,i)=>[rng(),rng(),rng(),i%2?1:-1])
  return t=>{
    if(t<114.91)return
    const d=t-114.91
    c.clearRect(0,0,720,1280)
    if(portada){
      c.save();c.translate(360,206);c.scale(.79,.72);c.translate(-360,0)
    }
    c.save()
    c.globalAlpha=suave(.08,.55,d)
    const fondo=c.createRadialGradient(360,250,62,360,250,350)
    fondo.addColorStop(0,'#200f43a8');fondo.addColorStop(1,'#200f4300')
    c.save();c.translate(0,109);c.scale(1,.58);c.fillStyle=fondo;c.fillRect(0,-188,720,940);c.restore()
    c.textAlign='center'
    c.font='bold 57px "Segoe Script", cursive'
    c.lineJoin='round'
    c.lineWidth=12
    c.strokeStyle='#241333'
    c.shadowOffsetY=6;c.shadowBlur=12;c.shadowColor='#361635'
    c.strokeText('¡Feliz Año Nuevo!',360,161,572)
    c.shadowOffsetY=0;c.shadowBlur=0
    c.fillStyle='#fffce7'
    c.fillText('¡Feliz Año Nuevo!',360,161,572)
    c.restore()
    for(let i=0;i<4;i++){
      const u=suave(.34+i*.116,.91+i*.116,d)
      numero(c,'2027'[i],360+(i-1.5)*132,279+Math.sin(t*2.6+i*.82)*3,u,t,i)
    }
    const brillo=suave(1.16,1.52,d)
    for(const [i,[x,y,r]] of [[94,228,20],[620,320,18],[196,334,14],[486,206,17],[64,165,14],[660,143,13]].entries())
      estrella(c,x,y,r*brillo*(.68+.36*Math.sin(d*4.6+i*1.27)),'#fffde5')
    if(portada)c.restore()
    const tonos=['#ffac31','#fff3a1','#ff5f77','#50ecf3','#fefaff']
    for(const [i,[a,b,z,signo]] of confeti.entries()){
      const u=(d-.34)*(167+121*a)-1304*b
      if(u<0||u>1280)continue
      let x=360+signo*(186+175*z+27*Math.sin(u*.011+a*9))
      c.save();c.translate(x,u);c.rotate(z*12+(.5+a)*d*4.12)
      c.fillStyle=tonos[i%5];c.fillRect(-5,-7,2+7*Math.abs(Math.sin(i+d*6)),9+6*z);c.restore()
    }
    textura.needsUpdate=true
    render.autoClear=false;render.render(plano,cam);render.autoClear=true
  }
}
