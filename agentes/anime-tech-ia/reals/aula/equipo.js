// Geometría local de la habitación de Michi. Sin escena, reloj ni renderer globales.
// Frente +Z, eje vertical +Y. Animar dos veces el mismo instante conserva la pose.
const tinta = 0x281d47, crema = 0xfff2d7, luz = 0xfffdea, menta = 0x70ffde;
const pelo = 0xffab4e, rayas = 0xcf5e37, rosa = 0xff7691;
const limitar = n => Math.min(1, Math.max(0, n));
const {sin, cos, PI} = Math;
const lados = [-1, 1];

function grupo(T, padre, x=0, y=0, z=0) {
    const g = new T.Group();
    g.position.set(x,y,z);
    if (padre) padre.add(g);
    return g;
}

export function juguete(T) {
    const root=grupo(T);
    bloques(T,root,b=>{
        b(0xb73f78,0,.015,0,.7,.03,.284);
        b(0xb73f78,0,.015,0,.652,.03,.322);
        b(0xff7da5,0,.034,0,.691,.02,.275);
        b(0xff7da5,0,.034,0,.614,.02,.311);
        for(let i=0;i<3;i++) for(const s of lados) {
            const x=-.253+i*.122,z=.062*s;
            b(0xde547b,x,.046,z,.115,.035,.114);
            b((s===1)===(i===1)?0xffcd58:0xffe4be,x,.07,z,.097,.026,.096);
            b(0xf18871,x,.084,z,.024,.003,.024,.42);
        }
    });
    const boton=grupo(T,root,.19,0,0);
    bloques(T,boton,b=>{
        b(0xe68040,0,.047,0,.237,.056,.199);
        b(0xe68040,0,.047,0,.204,.056,.235);
        b(0xffca45,0,.071,0,.222,.019,.181);
        b(0xffca45,0,.071,0,.18,.019,.218);
        b(0xe6477c,0,.083,.033,.112,.005,.057);
        b(0xe6477c,0,.083,.011,.062,.005,.027);
        for(const s of lados) {
            b(0xe6477c,s*.024,.083,-.046,.036,.005,.049);
            b(0xe6477c,s*.067,.083,-.019,.031,.005,.037);
        }
    });
    function animar(t,{tecla=0}={}) {
        boton.position.y=-.03*limitar(tecla);
    }
    return {root,animar};
}

// Los puntos de uso y el pulso son ayudas visuales. El SSD conserva
// su inscripción incluso con el indicador de acceso apagado.
function rotulo(T,padre,palabra,color,ancho,x,y,z) {
    const placa=superficie(T,padre,19,9,ancho,ancho*9/19,x,y,z);
    placa.texto(color,palabra,1,1);
    placa.confirmar();
}

export function ram(T) {
    const root=grupo(T);
    const verde=0x137974, oscuro=0x0f4356;
    const luces=[];
    bloques(T,root,b=>{
        b(oscuro,0,.04,0,2.5,.8,.052);
        b(verde,0,.04,.021,2.488,.77,.02);
        b(0x29c2ac,0,.409,.033,2.43,.023,.013);
        for(let i=0;i<50;i++) {
            const x=(i-24.5)*.048;
            if(i===21) continue;
            b(oscuro,x,-.38,0,.049,.115,.05);
            b(0xf7b04a,x,-.378,.015,.032,.115,.038);
            b(0xffdb83,x,-.365,.034,.033,.019,.005);
            b(0x41c6b1,x,-.274,.032,.009,.087,.006);
        }
        for(const s of lados) for(let i=0;i<3;i++) {
            const x=s*(.421+i*.309);
            b(0x0d3044,x,.046,.045,.269,.496,.037);
            b(tinta,x,.058,.069,.234,.418,.023);
            b(0x494168,x,.257,.081,.213,.012,.006);
            b(0x1c1634,x,.052,.08,.193,.317,.004);
            for(let j=-2;j<=2;j++) {
                b(0xb6eddf,x+j*.046,.318,.041,.029,.043,.021);
                b(0x368f91,x+j*.046,-.218,.042,.028,.025,.021);
            }
        }
        b(oscuro,0,.062,.038,.545,.357,.023);
        b(0x212142,0,.064,.056,.511,.305,.019);
        for(const s of lados) {
            b(0x76c6a1,s*1.207,.086,.031,.017,.434,.008);
            for(let i=0;i<4;i++) b(0xf3b14d,s*1.207,.16-i*.095,.032,.039,.04,.015);
            for(let i=0;i<3;i++) b(0xe6c16b,s*(.064+i*.056),.322,.039,.031,.048,.016);
        }
    });
    rotulo(T,root,'RAM',menta,.465,0,.064,.068);
    for(let i=0;i<6;i++){
        const x=(i<3?-1:1)*(.421+(i<3?2-i:i-3)*.309);
        const luzChip=bloques(T,root,b=>{
            for(let r=-1;r<=1;r++) for(let c=-1;c<=1;c++)
                b(menta,x+.061*c,.061+r*.088,.086,.034,.043,.007);
        },true);
        luces.push(luzChip);
    }
    const pulso=indicador(T,root,menta,0,.36,.044,.118,.016,.006);
    function animar(t,{energia=true,uso=1}={}) {
        luces.forEach((m,i)=>{
            const fraccion=limitar(6*uso-i);
            m.visible=Boolean(energia && fraccion>0);
            m.material.color.setScalar(fraccion*(.8+.2*sin(7*t+i)));
        });
        pulso.visible=!!energia;
        pulso.position.x=(t*1.25%2.26)-1.13;
    }
    animar(0);
    return {root,animar};
}

export function ssd(T) {
    const root=grupo(T);
    bloques(T,root,b=>{
        b(0x653b66,0,0,0,1.46,.968,.152);
        b(0x653b66,0,0,0,1.32,1.1,.152);
        b(0xc3766c,0,0,.042,1.395,1.045,.078);
        b(0xffc667,0,0,.062,1.416,.97,.052);
        b(0xffc667,0,.015,.062,1.329,1.018,.049);
        b(0xffe0a2,0,.012,.079,1.285,.906,.031);
        b(0x8e5372,0,.019,.091,1.059,.618,.028);
        b(0x312345,0,.019,.105,1.008,.565,.016);
        for(const s of lados) for(const a of lados) {
            b(0x965f69,.573*s,.383*a,.099,.073,.073,.017);
            b(0xfff2cb,.573*s,.383*a,.107,.044,.044,.009);
            b(0xbc7d6b,.573*s,.383*a,.113,.045,.011,.005,.7);
        }
        for(let i=0;i<14;i++){
            if(i===9) continue;
            b(0xbf7e41,-.365+i*.055,-.481,.091,.033,.109,.013);
            b(0xffdd74,-.365+i*.055,-.501,.1,.03,.067,.007);
        }
        for(let i=0;i<4;i++) b(0xf6a861,-.27+i*.072,.41,.098,.042,.048,.011);
    });
    rotulo(T,root,'SSD',0xffd388,.806,0,.025,.117);
    const led=indicador(T,root,menta,.28,.409,.1,.142,.045,.011);
    function animar(t,{energia=true,uso=1}={}) {
        led.visible=!!energia;
        led.material.color.setHex(menta).multiplyScalar(.14+.86*limitar(uso)*(.71+.29*sin(t*14)));
    }
    animar(0);
    return {root,animar};
}

// El mismo patrón de 43 × 37 que cabeza(False,True,True) en reals/pixel.py.
// El lazo solo existe en la ilustración. Los bigotes son dos trazos editables.
const cara = [
    '...........................................',
    '.....###...........................###.....',
    '....#####.........................#####....',
    '....##5###.......................###5###...',
    '...###55###.....................###555###..',
    '...##5555###.............#.....###55555##..',
    '...##55555####...........###.####555##5##..',
    '...##500555####..........#11####5###1#5##..',
    '...##50005555###.........#1111###1111#5##..',
    '...##500005555############1111#6#1111#5##..',
    '...##5030005555###########1111#6#1111#5##..',
    '..###50330005770007700077#1111###1111#5##..',
    '..##550333000770007700077#1111###1111#5##..',
    '..##550333300055055500055#1###000###1#5##..',
    '..##550333335555055550555##555553333##5##..',
    '..##55030555555555555055555555555503055##..',
    '..##55055555555555555055555555555555055##..',
    '..##55555555555555555855555555555555555##..',
    '.##0555555###555555588855555###55555505###.',
    '.##000055#99##5555588885555#99##555550000#.',
    '###555055#99##5555888888555#99##555555550##',
    '##5555555#####5558888888855#####555555555##',
    '##5000055###=#5588888888855###=#555550000##',
    '##55555555###558888888888855###5555555555##',
    '##555585555555888800008888885555555855555##',
    '##888884444488888888888884444488888888888##',
    '##588884444488888#8##88#84444488888888885##',
    '.##588888888888888#####88888888888888885##.',
    '..##88888888888888#####8888888888888888##..',
    '..###888888888888882228888888888888888###..',
    '...###8888888888888###888888888888888###...',
    '.....###888888888888888888888888888###.....',
    '......#####888888888888888888888#####......',
    '........#####88888888888888888#####........',
    '...........#####################...........',
    '.............#################.............',
    '...........................................',
];
const paleta = {'#':tinta,'=':menta,0:0xc85f4f,1:0xff557c,2:0xff7090,3:0xff9396,
    4:0xff9f96,5:0xffac54,6:0xffbf58,7:0xffd67e,8:0xfff1cf,9:0xffffe8};
const letras = {
    A:'0e11111f111111',C:'0f10101010100f',D:'1e11111111111e',G:'0f10101711110f',
    H:'1111111f111111',I:'0e04040404040e',M:'111b1515111111',O:'0e11111111110e',
    P:'1e11111e101010',R:'1e11111e141211',S:'0f10100e01011e',U:'1111111111110e',
    X:'11110a040a1111','.':'00000000000c0c',
};

function superficie(T, padre, w, h, ancho, alto, x,y,z) {
    const rgba = new Uint8Array(4*w*h);
    const textura = new T.DataTexture(rgba,w,h);
    textura.colorSpace=T.SRGBColorSpace;
    textura.magFilter=textura.minFilter=T.NearestFilter;
    const material=new T.MeshBasicMaterial({map:textura,alphaTest:.5});
    const plano=new T.Mesh(new T.PlaneGeometry(ancho,alto),material);
    plano.position.set(x,y,z);
    padre.add(plano);
    function rect(c,xi,yi,a=1,b=1) {
        for(let i=yi;i<yi+b;i++) for(let j=xi;j<xi+a;j++) {
            if(j<0||j>=w||i<0||i>=h) continue;
            const k=4*((h-1-i)*w+j);
            rgba[k]=c>>16; rgba[k+1]=c>>8; rgba[k+2]=c; rgba[k+3]=255;
        }
    }
    function texto(c, palabra, x,y, s=1) {
        for(const letra of palabra) {
            for(let j=0;j<7;j++) {
                const linea=parseInt(letras[letra].slice(j*2,j*2+2),16);
                for(let i=0;i<5;i++) if(linea & (16>>i)) rect(c,x+i*s,y+j*s,s,s);
            }
            x+=6*s;
        }
    }
    function imprimir(cx,cy, n, s) {
        cara.forEach((fila,y)=>{
            for(let x=0;x<fila.length;x++) if(fila[x]!=='.')
                rect(paleta[fila[x]],cx+(x-21)*s,cy+(y-18)*s,s,s);
        });
        for (let i=0; i<2; i++){
            if(n<=i) break;
            for(let k=0;k<=Math.round(14*limitar(n-i));k++) for(const signo of lados)
                rect(tinta,cx+s*lados[i]*(15+k),cy+s*(8+Math.round(k*.3)*signo),2*s,2*s);
        }
    }
    return {rect,texto,imprimir,limpiar(){rgba.fill(0)},confirmar(){textura.needsUpdate=true}};
}

export function dibujo(T, bigotes=2) {
    const root=grupo(T);
    const papel=superficie(T,root,64,48,1,.75,0,0,0);
    let anterior = -1;
    root.userData.actualizar = n => {
        if(anterior===n) return;
        papel.limpiar();
        papel.imprimir(31,23,n,1);
        papel.confirmar();
        anterior=n;
    };
    root.userData.actualizar(bigotes);
    return root;
}

function editor(pantalla, n, energia, guardando, dibujando) {
    const {rect,texto,imprimir} = pantalla;
    if(!energia) {
        rect(0x181329,0,0,160,96);
        for(let y=0;y<96;y++) {
            rect(0x261f3b,0,y,85-Math.round(y*.8),1);
            rect(0x302344,98-Math.round(y*.8),y,10,1);
        }
    } else {
        for(let y=0;y<96;y+=8) for(let x=0;x<160;x+=8)
            rect((x+y)%16?0xc9e7ee:0xdff5ee,x,y,8,8);
        [tinta,crema,0xffb755,rosa,0xc93e58,menta].forEach((c,i)=>{
            rect(tinta,4,18+i*13,11,11);
            rect(c,5,19+i*13,9,9);
        });
        imprimir(85,57,n,2);
        if(guardando) {
            rect(tinta,0,0,160,20);
            rect(menta,0,0,160,18);
            for(let i=0;i<12;i++) rect(tinta,22+i,9+(i<4?i:8-i),3,3);
            texto(tinta,'GUARDADO',43,2,2);
        } else {
            rect(0x584278,0,0,160,17);
            rect(0x2c1d4b,0,17,160,1);
            [rosa,0xffca61,menta].forEach((c,i)=>rect(c,4+7*i,6,4,4));
            texto(luz,'MICHI.PIX',59,5);
        }
        if(dibujando && !guardando) {
            const k=14*limitar(n<=1?n:n-1);
            const x=85+(n<=1?-1:1)*(15+Math.round(k))*2;
            const y=73-Math.round(k*.6);
            const dir = n<=1 ? -1:1;
            for(let j=0;j<=16;j++) rect(tinta,x+dir*j-3,y-j-3,8,8);
            for(let j=2;j<=16;j++) rect(j<13?0xffbd48:rosa,x+dir*j-2,y-j-2,6,6);
            for(let j=4;j<=11;j++) rect(luz,x+dir*j,y-j-2,2,2);
        }
    }
    pantalla.confirmar();
}

export function equipo(T) {
    const root=grupo(T);
    const lavanda=0xb78bd2;
    bloques(T,root,b=>{
        b(0x5f4a84,0,.024,-.005,.81,.048,.38);
        b(lavanda,0,.054,-.01,.76,.017,.334);
        b(0x775784,0,.182,-.055,.32,.274,.14);
        b(0xe3a7b5,0,.092,.015,.29,.008,.009);
        b(0x6e548e,0,.72,-.014,1.8,1.14,.143);
        b(0x825f9e,0,.72,-.012,1.72,1.22,.135);
        b(0x3d305e,0,.72,.026,1.77,1.17,.08);
        b(lavanda,0,1.291,.064,1.69,.014,.008);
        b(tinta,0,.742,.067,1.711,1.042,.022);
        b(0xba8cc1,0,.17,.069,.124,.016,.01);
        for(let i=0;i<7;i++) for(const s of lados)
            b(tinta,s*(.25+i*.031),.172,.067,.013,.021,.012);
    });
    const pantalla=superficie(T,root,160,96,1.67,1.002,0,.742,.079);
    const led=indicador(T,root,menta,.777,.169,.071,.064,.025,.012);
    const teclado=grupo(T,root);
    bloques(T,teclado,b=>{
        b(0x6e4879,0,.019,0,1.2,.038,.383);
        b(0xeaa7b4,0,.034,0,1.214,.022,.373);
        b(0xa56589,0,.046,0,1.174,.007,.349);
        for(let j=0;j<4;j++) for(let i=0;i<14;i++){
            if((j===0 && i>11)||(j===3 && i>2 && i<11)) continue;
            const x=(i-6.5)*.082, z=(j-1.5)*.083;
            b(i===0?0x7edace:j===0?0xffbd98:crema,x,.06,z,.072,.025,.072);
            b(0xd4979f,x-.013,.073,z-.012,.022,.002,.009);
        }
        b(0xfbe1cb,0,.061,.1245,.647,.026,.072);
    });
    const tecla=grupo(T,teclado,.523,0,-.116);
    bloques(T,tecla,b=>{
        b(0xb91b53,0,.05,0,.125,.035,.105);
        b(0xff4062,0,.066,0,.117,.014,.101);
        for(let i=0;i<11;i++) {
            const a=.78+i*.475;
            b(luz,.026*sin(a),.074,-.026*cos(a),.013,.002,.013);
        }
        b(luz,0,.074,-.017,.011,.002,.034);
    },true);
    let estado='';
    function animar(t,{bigotes=2,energia=true,guardando=false,dibujando=false,tecla:valor=0,ocultar=0}={}) {
        const nuevo=[bigotes,energia,guardando,dibujando].join('/');
        if(nuevo!==estado) {
            editor(pantalla,bigotes,energia,guardando,dibujando);
            led.material.color.setHex(energia?menta:0x573655);
            estado=nuevo;
        }
        tecla.position.y=-.018*limitar(valor);
        const k=limitar(ocultar);
        teclado.position.set(-1.65*k,-.19*k*k,.59+k*.21);
        teclado.visible=k<1;
    }
    animar(0);
    return {root,animar};
}

// Las piezas que se mueven juntas comparten una sola llamada de dibujo por material.
function bloques(T, padre, construir, brillo=false) {
    const lista = [];
    const matriz = new T.Object3D();
    construir((color, x,y,z, w,h,d, giro=0) => {
        matriz.position.set(x,y,z);
        matriz.scale.set(w,h,d);
        matriz.rotation.z = giro;
        matriz.updateMatrix();
        lista.push([matriz.matrix.clone(), color]);
    });
    const mat = brillo ? new T.MeshBasicMaterial() : new T.MeshLambertMaterial();
    const m = new T.InstancedMesh(new T.BoxGeometry(), mat, lista.length);
    lista.forEach(([transformacion, color], i) => {
        m.setMatrixAt(i, transformacion);
        m.setColorAt(i, new T.Color(color));
    });
    m.castShadow = m.receiveShadow = !brillo;
    padre.add(m);
    return m;
}

function indicador(T, padre, color, x,y,z, w,h,d) {
    const m = new T.Mesh(new T.BoxGeometry(w,h,d), new T.MeshBasicMaterial({color}));
    m.position.set(x,y,z);
    padre.add(m);
    return m;
}

function cabeza(T, pivote) {
    // El volumen cambia por franjas tanto de frente como de perfil.
    bloques(T, pivote, b => {
        b(pelo,0,.010,0,.415,.254,.292);
        b(pelo,0,.013,.004,.474,.196,.248);
        b(0xffbf61,0,.127,-.005,.35,.075,.256);
        b(pelo,0,.095,.107,.386,.106,.071);
        b(crema,0,-.085,.009,.428,.087,.293);
        b(crema,0,-.121,.021,.345,.078,.24);
        b(crema,0,-.149,.024,.265,.039,.219);
        b(crema,0,-.059,.124,.16,.104,.078);
        b(crema,0,-.030,.120,.098,.11,.075);
        b(crema,0,-.008,.123,.053,.106,.06);
        for (const s of lados) {
            b(pelo,.21*s,-.023,.119,.066,.084,.055);
            b(crema,.182*s,-.088,.1,.094,.062,.096);
            b(rayas,.19*s,.034,.145,.043,.022,.011);
            b(rayas,.204*s,.022,.10,.067,.024,.066);
            b(rayas,.215*s,-.015,.121,.05,.018,.054);
            b(rayas,.084*s,.132,.109,.036,.049,.076);
            b(0xff9585,.134*s,-.065,.155,.062,.022,.013);
            b(0xffb6a4,.131*s,-.061,.161,.024,.011,.006);
            b(crema,.042*s,-.079,.158,.082,.058,.044);
            b(0x6a3447,.025*s,-.092,.181,.028,.009,.006);
            b(0x6a3447,.013*s,-.086,.181,.013,.01,.006);
            b(0x6a3447,.04*s,-.087,.181,.011,.011,.006);
            for (const y of [-.078, -.098]) {
                b(0x855255,.219*s,y,.158,.116,.006,.008,s*(y>-.09?.15:-.20));
            }
        }
        b(rayas,0,.136,.041,.034,.059,.216);
        b(rayas,0,.094,.138,.022,.049,.021);
        b(0x9e4041,0,-.059,.177,.044,.017,.014);
        b(0xf37868,0,-.055,.183,.027,.011,.009);
        b(0x913e46,0,-.071,.178,.02,.015,.012);
    });
    const orejas = [], ojos = [], pestanas = [];
    for (const s of lados) {
        const oreja = grupo(T,pivote,.148*s,.084,-.023);
        orejas.push(oreja);
        bloques(T,oreja,b=>{
            for (let i=0; i<6; i++) {
                const x = s*i*.011, y = i*.029;
                b(i===5 ? 0xffc673 : pelo,x,y,0,.145-i*.021,.032,.143-i*.014);
                if(i>0 && i<5) b(i<3?0xff9390:0xdd6349,x,y,.076-i*.007,.123-i*.024,.034,.019);
            }
        });
        const ojo = grupo(T,pivote,.098*s,.001,.151);
        ojos.push(ojo);
        bloques(T,ojo,b=>{
            b(tinta,0,0,0,.064,.071,.016);
            b(tinta,0,0,0,.045,.088,.015);
            b(0x17132d,0,.002,.008,.046,.051,.009);
            b(0x3c7693,.003,-.026,.009,.033,.012,.01);
            b(luz,-.013,.017,.016,.022,.023,.006);
            b(menta,.012,-.019,.016,.012,.012,.005);
        },true);
        const pestana = grupo(T,pivote,.098*s,0,.158);
        pestanas.push(pestana);
        bloques(T,pestana,b=>{
            b(tinta,0,0,0,.044,.014,.01);
            for(const a of lados) b(tinta,.028*a,-.011,0,.023,.014,.01,-a*.65);
        },true);
    }
    const boca = grupo(T,pivote,0,-.094,.173);
    bloques(T,boca,b=>{
        b(tinta,0,-.011,0,.05,.035,.009);
        b(tinta,0,-.03,0,.034,.015,.009);
        b(0xff6587,0,-.026,.006,.03,.015,.006);
    },true);
    return (t, pose) => {
        const parpadeo = limitar(1-Math.abs(((t+.38)%2.47)-.13)/.08);
        const feliz = pose==='feliz';
        for (let i=0; i<2; i++) {
            orejas[i].rotation.z = -lados[i]*(.09+.085*sin(t*3+i)+.15*Math.pow(Math.max(0,sin(4*t+i)),14));
            ojos[i].scale.y = Math.max(.05, 1-parpadeo);
            ojos[i].visible = !feliz && parpadeo<.81;
            pestanas[i].visible = !ojos[i].visible;
        }
        boca.visible = feliz || pose==='maulla';
        boca.scale.y = feliz?.58:.7+.42*sin(15*t);
    };
}

export function michi(T) {
    const root = grupo(T);
    const cuerpo = grupo(T,root,0,.202,-.041);
    bloques(T,cuerpo,b=>{
        b(pelo,0,.007,-.011,.305,.252,.345);
        b(pelo,0,.003,-.015,.35,.192,.29);
        b(pelo,0,.021,-.012,.253,.267,.391);
        b(crema,0,.009,.12,.239,.211,.124);
        b(crema,0,-.058,.008,.224,.132,.322);
        b(0xffc16c,0,.114,-.039,.218,.078,.256);
        for(const s of lados) {
            b(pelo,.121*s,-.028,-.124,.131,.181,.169);
            for(let i=0;i<3;i++) b(rayas,.165*s,.045-i*.009,-.122+.073*i,.028,.089,.025);
            b(0x138d91,.128*s,.078,.105,.092,.047,.158);
        }
        b(0x0abfae,0,.076,.158,.252,.044,.083);
        b(0x6bf0cd,0,.079,.199,.234,.015,.009);
    });
    const cascabel = grupo(T,cuerpo,0,.077,.203);
    bloques(T,cascabel,b=>{
        b(0x7a402f,0,-.041,0,.069,.057,.029);
        b(0xffad26,0,-.036,.012,.058,.059,.027);
        b(0xffda60,0,-.033,.024,.063,.027,.018);
        b(luz,-.013,-.029,.035,.017,.013,.006);
        b(0x8d3428,0,-.057,.026,.014,.014,.01);
    });
    const cabezaG = grupo(T,root);
    const gesto = cabeza(T,cabezaG);
    const cola = grupo(T,cuerpo,.10,-.052,-.165);
    const tramos = [];
    let eslabon=cola;
    for (let i=0;i<8;i++){
        const parte = grupo(T,eslabon, i===0 ? 0:.069,0,0);
        const ancho = .080-i*.003;
        bloques(T,parte,b=>b(i>=6?crema:i===2||i===5?rayas:pelo,.034,0,0,.09,ancho,ancho));
        tramos.push(parte);
        eslabon=parte;
    }
    const patas = [];
    for(const frente of [true,false]) for(const s of lados) {
        const pata = grupo(T,root);
        const brazo = grupo(T,root);
        const x=s*(frente?.093:.137), z=frente?.135:-.134;
        bloques(T,pata,b=>{
            b(crema,0,0,0,.112,.069,.109);
            b(crema,0,-.006,.028,.089,.053,.091);
            for (const k of lados) b(0xc88b78,k*.018,-.019,.074,.006,.022,.003);
            b(0xff9d91,0,-.035,.021,.045,.003,.038);
        });
        bloques(T,brazo,b=>{
            b(crema,0,.28,0,.082,.56,.083);
            b(pelo,0,.759,0,.09,.485,.09);
        });
        patas.push({pata,brazo,x,z,frente,s});
    }
    const arriba = new T.Vector3(0,1,0), direccion = new T.Vector3();
    function animar(t,{pose='reposo',presion=1}={}) {
        const pisa=pose==='pisa', salta=pose==='salta', camina=pose==='camina';
        const paso = t*14;
        cuerpo.position.y = .202+.006*sin(t*4)+(camina?.012*sin(2*paso):0);
        cuerpo.rotation.z = pisa?.105:.025*sin(4*t);
        cascabel.rotation.z = (camina?.23:.083)*sin(t*8);
        cabezaG.position.set(pisa?-.044:0,.487+.009*sin(t*4)+(pisa?-.041:0),.072+(pisa?.052:0));
        cabezaG.rotation.set(pisa?.33:salta?-.14:.053*sin(3.1*t),pisa?-.27:.11*sin(2.8*t),pose==='feliz'?.14:.045*sin(3*t));
        gesto(t,pose);
        cola.rotation.y = .36+.3*sin(4*t);
        tramos.forEach((parte,i) => {
            parte.rotation.z = (i===0?-.19:i===1?.18:i===7?.55:.28)+.075*sin(5*t-.59*i);
        });
        for(const {pata,brazo,x,z,frente,s} of patas) {
            const fase = paso+(frente=== (s===1) ? 0:PI);
            const toca = pisa && frente && s===-1;
            const altura = toca ? .055+.15*(1-limitar(presion)) : camina?.054*Math.max(0,sin(fase)):salta?.057:0;
            pata.position.set(toca?-.283:x,.035+altura,toca?.179:z+(camina?.078*cos(fase):salta?(frente?.075:-.068):0));
            brazo.position.copy(pata.position);
            direccion.set(x,cuerpo.position.y+.016,z*.72).sub(pata.position);
            brazo.scale.y=direccion.length();
            brazo.quaternion.setFromUnitVectors(arriba,direccion.normalize());
        }
    }
    animar(0);
    return {root,animar};
}
