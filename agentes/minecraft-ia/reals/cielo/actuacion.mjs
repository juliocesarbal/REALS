import {mix,sat,suave} from './curvas.mjs'
const {sin,cos,PI,max,min}=Math

// Los pasos, el salto y las dos manoplas se calculan en tiempo absoluto.
// La manopla del lado +X de Lía es la izquierda al mirarla de frente.
export function actuar(l,g,t,m,v1,v2){
  const e=(a,b)=>suave(a,b,t)
  const tramo=(a,b,c,d)=>e(a,b)-e(c,d)
  const campana=m.medianoche
  const asombro=tramo(40,41,44,46)*.38+tramo(97.99,98.47,101.5,104)*.96
  const guiño=tramo(22.48,22.69,22.98,23.23)+tramo(114.38,114.56,114.71,115)+tramo(118.28,118.49,118.71,118.93)
  const ternura=e(98.98,101.65)
  g.posar(t,{habla:v2,sonrisa:.08+.68*tramo(13,17,26,29)+.91*ternura,
    tristeza:.72*(1-e(12.6,16))+.4*tramo(36,39,50,52)+.41*tramo(77,82,95,98),
    asombro,guino:guiño,luz:e(campana,campana+.24)*(.84+.16*cos(t*5)),
    miraX:tramo(12,15,29,32)*.86-.48*tramo(32,35,53,56)+.81*tramo(56,59,85,87)+.55*tramo(103,104,109,110),
    miraY:-.6+.44*sin(t*.84)+.72*tramo(4,5,7.7,9.6),emocion:e(103.5,109.1)})
  let x=1.16,y=.052,z=-1.955,ry=.36,rx=0,rz=0
  const p={habla:v1,asombro:0,sonrisa:0,brazoIzq:0,brazoDer:0}
  if(t<30.85){
    const explica=tramo(14.4,16.68,20.53,21.25)
    const señala=tramo(16.47,16.88,17.8,18.24)+tramo(18.27,18.91,20.1,20.94)
    const promete=tramo(25.44,27.59,30.16,30.8)
    ry=.16+.18*sin(t*1.4)-1.48*e(20.31,21.34)
    Object.assign(p,{agacha:.82*(1-e(23.35,24.24)),sonrisa:.57+.36*explica-.4*promete,
      cabezaX:.42+.32*explica+.11*e(20.3,21.1)+.059*sin(2.7*t)+.104*sin(7*t)*v1,
      cabezaY:.25*sin(2.1*t)-.53*e(20.44,21.3),miraY:.8,miraX:.56*sin(3*t),
      brazoIzq:.13+2.52*señala+.28*promete,abreIzq:.17+.65*señala,codoIzq:.28,
      brazoDer:.18+.32*explica+.6*promete,abreDer:.15+.11*explica-.63*promete,codoDer:.22+1.42*promete})
  }else if(t<56.18){
    // Cinco posiciones de apoyo y empuje bajo la barbilla.
    let avance=0,subida=0
    for(const s of m.trepada){
      const f=sat((t-s+.355)/.355)
      avance+=suave(0,1,f);subida+=.654*(f+.45*sin(f*PI))
    }
    y=.044+subida-.044*e(32.62,33)
    x=-4.225+avance*.705
    z=-1.64-.085*max(0,avance-1)
    const giro=e(34,34.72),presion=tramo(34.32,35,39.58,40.42)
    const impulso=presion*(.68+.16*sin(8*t)+.12*cos(11*t))
    const volver=e(45.82,47.54)
    ry=PI/2+PI/2*giro-(PI-.53)*volver-2.84*tramo(54.18,54.93,55.64,56.48)
    z+=.05*(1-giro)-.30*presion-.041*impulso
    const ve=tramo(47.1,47.83,52.54,53.37)
    Object.assign(p,{
      paso:.78*tramo(32.3,32.67,34.22,34.52),fase:(t-32.625)*PI/.34,
      brazoIzq:.14+1.5*tramo(31.03,31.83,32.44,32.79)+1.63*presion,
      brazoDer:.1+1.67*presion+.67*ve,abreDer:.12-.04*presion,abreIzq:.18-.1*presion,
      codoIzq:.15+.39*presion,codoDer:.13+.41*presion+.85*ve,
      cabezaX:.32+.04*presion+.124*sin(t*6.5)*presion+.4*tramo(39.8,41.69,45.7,46.86)-.79*ve+.28*tramo(52.79,53.18,54.16,54.5),
      cabezaY:-.09+.061*sin(t*2.6)+.63*tramo(36.54,37.08,39.33,39.93)+.26*e(50.12,51.8),
      agacha:.39*presion-.38*impulso+.74*ve,inclina:.07-.28*presion+.09*impulso+.119*ve,
      tristeza:.68*presion,asombro:.66*tramo(40.23,41.24,52,53.89),sonrisa:.82*e(52.05,53.94),
      miraY:.61-1.56*ve,miraX:.39*cos(3*t),cerrar:presion*tramo(38.11,38.63,39.48,39.85)})
  }else if(t<77.21){
    const va=sat((t-m.carrera[0])/(m.carrera[1]-m.carrera[0]))
    const salto=sat((t-56.21)/1.15)
    const yFinal=.082
    // Un salto en diagonal lleva de la escalera al borde oriental de la plaza.
    x=mix(-.7,4.63,1-(1-salto)**1.13)
    x+=2.27*suave(58.56,59.62,t)
    z=mix(-2.035,3.6,sat((t-57.27)/1.42))+.91*tramo(56.45,57.21,57.24,57.68)
    y=mix(3.27,.046,salto*salto)+.72*sin(salto*PI)+.036*e(58.42,59.19)+.38*tramo(58.47,58.87,58.87,59.23)
    ry=PI/2-PI/2*tramo(57.13,57.63,58.33,58.93)
    const coge=tramo(61.1,62.25,63.66,64.08)
    const jala=tramo(64.32,64.91,65.66,66.51)
    const falla=tramo(65.02,65.35,65.51,65.96)
    const frunce=tramo(65.22,66.21,68.16,69.7)
    const sienta=tramo(69.07,70.45,73.77,74.69)
    const tensa=tramo(71.06,73.71,73.72,74.13)
    const sale=e(73.72,74.58)
    const agarra=tramo(69.47,70.86,73.73,74.21)
    if(t>=59.62){
      x=6.90+.053*coge-.18*tramo(63.51,63.88,64.05,64.52)+.051*jala-.04*falla+.416*sienta-1.21*sale
      y=yFinal+.059*sienta+.62*sin(sale*PI)-.081*sale
      z-=1.33*sale
      rx=-1.12*sienta-.24*tramo(73.77,74.23,74.3,74.75)
      ry+=-.86*frunce-2.36*sale
      rz=.04*falla-.11*sin(sale*PI)
    }
    Object.assign(p,{
      paso:.97*tramo(56.16,56.48,59.27,59.67),fase:va*PI*11,
      cabezaX:.028+.26*coge-.33*jala-.08*frunce-.05*sienta+.1*tensa-.35*sale,
      cabezaY:-.44*frunce-.46*sale+.09*sin(2*t),
      inclina:.116+.17*jala-.122*falla-.09*frunce+1.214*sienta-.14*tensa,
      agacha:.42*tramo(57.27,57.35,57.41,57.55)+.75*jala+.85*sale,
      brazoIzq:2.83*sin(salto*PI)+.1+2.02*coge+1.44*jala+.63*frunce+1.46*agarra-.13*tensa+.64*sale,
      brazoDer:2.55*sin(salto*PI)+.12+2.01*coge+1.43*jala+.41*frunce+1.44*agarra-.13*tensa+1.09*sale,
      abreIzq:1.12*sin(salto*PI)+.07+.13*coge+.68*frunce+.62*sale,abreDer:1.16*sin(salto*PI)+.09+.11*coge+.67*frunce+.42*sale,
      codoIzq:.06+.35*frunce+.03*tensa,codoDer:.07+.58*frunce+.01*tensa,
      tristeza:.4*jala+.81*frunce+.67*tensa,asombro:.54*sale+.31*falla,sonrisa:.38*tramo(56.2,57,60,61),
      cerrar:.84*falla+.89*tensa,miraY:-.41+.75*coge-.32*jala})
  }else{
    // Vuelve al borde antes de que el reloj marque los diez segundos finales.
    x=4.12-2.96*suave(81.46,83.59,t);y=.058;z=-1.935+.83*(1-suave(77.21,80.64,t))
    const hacia=e(100.87,101.48)
    const susurra=tramo(89.56,90.21,92.9,94.31)
    const ojos=tramo(107.02,107.56,110.15,110.78)
    const postal=e(115.8,116.73)
    const saluda=tramo(110.41,110.94,112.61,113.2)+tramo(116.51,117.07,119.04,119.81)
    ry=-1.54*(1-e(83.2,83.9))+.17-1.62*hacia+1.42*postal+.16*sin(1.5*t)
    Object.assign(p,{paso:.94*tramo(81.5,81.9,83.36,83.68),agacha:.71*e(83.48,84.47) *(1-e(96.7,98.83)),inclina:.21*susurra,
      cabezaX:-.38+.18*susurra+.93*e(97.69,99.72)-.24*ojos-.52*postal+.05*sin(5*t),
      cabezaY:-.31*hacia+.29*postal+.14*cos(2*t),miraY:-.82+1.6*e(98.6,100.1)-.74*postal,miraX:-.3,
      brazoIzq:.13+.61*susurra+.87*ojos+2.36*saluda,brazoDer:.24+.67*susurra+.86*ojos,
      codoIzq:.08+1.19*susurra+1.06*ojos,codoDer:.1+1.01*susurra+1.11*ojos,
      abreIzq:.08+(.69+.39*postal*sin(11*t))*saluda-.48*ojos,abreDer:.1-.42*ojos,
      tristeza:.74*(1-e(95.66,98.38)),asombro:.65*tramo(98.01,98.64,103.46,104.64),
      sonrisa:.93*e(100.67,103.68),cerrar:ojos})
  }
  l.grupo.position.set(x,y,z);l.grupo.rotation.set(rx,ry,rz,'YXZ')
  l.posar(t,p)
}
