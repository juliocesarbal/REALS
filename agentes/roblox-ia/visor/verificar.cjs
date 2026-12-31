// Verificación opcional. Necesita Chrome y las dependencias locales del motor.
const fs = require('node:fs');
const {join, resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const raiz = resolve(__dirname,'..');
const puppeteer = require(join(raiz,'.local/motor/2-mundo/node_modules/puppeteer-core'));
const navegador = [process.env.REALS_BROWSER,'/usr/bin/chromium','/usr/bin/google-chrome',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  process.env.ProgramFiles && join(process.env.ProgramFiles,'Google/Chrome/Application/chrome.exe'),
  process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA,'Google/Chrome/Application/chrome.exe')
].find(f=>f&&fs.existsSync(f));

async function verificar(){
  const browser = await puppeteer.launch({executablePath:navegador,headless:true,args:['--disable-gpu']});
  try {
    const p=await browser.newPage();
    const errores=[],externos=[];
    p.on('pageerror',e=>errores.push(String(e)));
    p.on('request',r=>{ if (/^https?:/.test(r.url())) externos.push(r.url()); });
    await p.setOfflineMode(true);
    await p.setViewport({width:1380,height:948});
    await p.goto(pathToFileURL(join(raiz,'index.html')).href);
    const revisarFichas=()=>p.evaluate(()=>{
      const $=s=>document.querySelector(s);
      const datos=JSON.parse($('#archivo').textContent).videos;
      const fallos=[];
      for(const b of document.querySelectorAll('#resultados button.fila')){
        const f=datos.find(x=>x.plataforma+'/'+x.id===b.dataset.key);
        b.click();
        if ($('#ficha h2').textContent!==f.titulo || $('#ficha .md').getAttribute('href')!==f.ruta ||
          $('#ficha .origen').getAttribute('href')!==f.url) fallos.push(b.dataset.key);
        for(const tab of ['#tab0','#tab1','#tab2']){
          $(tab).click();
          if (!$('#lectura').textContent.trim()) fallos.push(b.dataset.key+tab);
        }
      }
      return fallos;
    });
    const selector='#resultados button.fila';
    const capturas=process.argv.includes('--capturas');
    async function foto(nombre) {
      if (!capturas) return;
      fs.mkdirSync(join(__dirname,'tmp'),{recursive:true});
      await p.screenshot({path:join(__dirname,'tmp',nombre+'.png')});
    }
    assert.deepEqual(errores,[]);
    await foto('escritorio');
    const contar=()=>p.$$eval(selector,nodos=>nodos.length);
    const verificarAncho=async()=>{
      const n=await p.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
      assert.ok(n<=0,'Desborde de '+n+' en '+p.viewport().width+' px');
    };
    for(const width of [320,375,390,430,530,600,760,881,960,1024,1152,1400]){
      await p.setViewport({width,height:854});
      await verificarAncho();
      if ([320,390,881,1152].includes(width)) await foto('ancho-'+width);
    }
    for (const red of ['youtube','instagram','tiktok']){
      await p.click('[data-red='+red+']');
      for (const idioma of ['en','fr','pt','id','es']){
        await p.select('#idioma',idioma);
        assert.equal(await contar(),10);
        const lista=await p.$$eval(selector,filas=>filas.map(f=>f.dataset.key));
        const esperado=await p.$eval('#archivo',(n,r,i)=>JSON.parse(n.textContent).videos
          .filter(f=>f.puesto&&f.plataforma===r&&f.idioma===i).sort((a,b)=>a.puesto-b.puesto)
          .map(f=>f.plataforma+'/'+f.id),red,idioma);
        assert.deepEqual(lista,esperado);
        assert.deepEqual(await revisarFichas(),[]);
        await p.click(selector+':nth-child(3)');
        assert.equal(await p.$eval('#ficha .md',a=>a.getAttribute('href').split('/')[2]),idioma);
        await p.click('#tab1');
        assert.ok(await p.$eval('#lectura',n=>n.textContent.length)>30);
        await p.keyboard.press('ArrowRight');
        assert.equal(await p.$eval('#tab2',b=>b.getAttribute('aria-selected')),'true');
        assert.ok(await p.$('.fuentes a'));
      }
    }
    const cuentas=await p.$eval('#archivo',n=>JSON.parse(n.textContent).cuentas);
    assert.deepEqual(await p.$$eval('#perfiles button',bs=>bs.map(b=>b.dataset.usuario)),cuentas);
    for (const usuario of cuentas){
      await p.click('[data-usuario="'+usuario+'"]');
      const cantidad=await p.$eval('#archivo',(n,u)=>JSON.parse(n.textContent).videos
        .filter(f=>f.puesto_cuenta&&f.cuenta.replace(/^@/,'').toLowerCase()===u).length,usuario);
      assert.equal(await contar(),cantidad);
      assert.deepEqual(await revisarFichas(),[]);
    }
    await p.click('[data-red=youtube]');
    await p.click('#orden-tasa');
    assert.equal(await p.$eval('#orden-tasa',b=>b.getAttribute('aria-pressed')),'true');
    await p.click('#orden-vistas');
    await p.focus(selector);
    await p.keyboard.press('ArrowDown');
    assert.equal(await p.$eval('[aria-current=true] .puesto',n=>n.textContent.slice(0,2)),'02');
    await p.click('[data-paso=siguiente]');
    assert.equal(await p.$eval('[aria-current=true] .puesto',n=>n.textContent.slice(0,2)),'03');
    await p.keyboard.press('/');
    assert.equal(await p.evaluate(()=>document.activeElement.id),'buscar');
    await p.keyboard.type('irreal0987654321');
    assert.equal(await contar(),0);
    await p.click('#limpiar');
    await p.keyboard.type('klipt0');
    assert.ok(await contar()>0);
    await p.click('#volver');
    await p.click('#criterios');
    assert.ok(await p.$('#metodo[open]'));
    await p.keyboard.press('Escape');
    await p.setViewport({width:390,height:844});
    await p.click(selector);
    assert.ok(await p.$('#movil[open] #ficha'));
    await foto('ficha');
    await p.keyboard.press('Escape');
    await p.waitForSelector('#panel #ficha',{timeout:5000});
    await p.click('#piloto');
    const mezclas=['resultados/La-ultima-letra-V4-Numbers.mp4','resultados/La-ultima-letra-serie.mp4',
      'resultados/La-ultima-letra-musica.mp4','resultados/La-ultima-letra.mp4'];
    const radio='#cine input[name=mezcla]';
    assert.deepEqual(await p.$$eval(radio,ns=>ns.map(n=>n.value)),mezclas);
    assert.match(await p.$eval('#cine-estado',n=>n.innerText),/Revisión privada.*pendiente de autorización/);
    assert.match(await p.$eval('#cine video',v=>v.getAttribute('aria-label')),/V4.*Numbers.*TEMPOREX/);
    assert.deepEqual(await p.$$eval('#cine a:not(#abrir-mp4)',ns=>ns.map(n=>n.getAttribute('href'))),[
      'produccion/musica/numbers-v4.md','produccion/musica/secreto-a-voces.md',
      'produccion/musica/dos-golpes-tres-respuestas.md','produccion/la-ultima-letra/guion.md','resultados/La-ultima-letra-V4.mp4'
    ]);
    assert.ok(await p.$('#cine .base-v4[download]'));
    const compatible=await p.$eval('#cine video',v=>!!v.canPlayType('video/mp4; codecs="avc1.640028, mp4a.40.2"'));
    async function comprobarMezcla(ruta){
      await p.waitForFunction(r=>{
        const v=document.querySelector('#cine video');
        return v.getAttribute('src')===r && ((v.readyState>=2&&!v.seeking)||!document.querySelector('#cine .aviso').hidden);
      },{timeout:10000},ruta);
      assert.equal(await p.$eval(radio+':checked',n=>n.value),ruta);
      assert.equal(await p.$eval('#abrir-mp4',a=>a.getAttribute('href')),ruta);
      assert.equal(await p.$eval('#abrir-mp4',a=>a.innerText),'Abrir V'+(4-mezclas.indexOf(ruta))+' en MP4');
      const datos=await p.$eval('#cine video',v=>({falta:v.hidden,segundo:v.currentTime,pausa:v.paused,velocidad:v.playbackRate}));
      if (compatible && fs.existsSync(join(raiz,ruta))) assert.ok(!datos.falta,'No se reproduce '+ruta);
      if (datos.falta) assert.equal(await p.$eval('#cine .aviso code',n=>n.textContent),ruta);
      return datos;
    }
    const base=await comprobarMezcla(mezclas[0]);
    if (!base.falta) {
      await p.$eval('#cine video',v=>{v.pause();v.currentTime=23.5;v.playbackRate=1.25;});
      await comprobarMezcla(mezclas[0]);
    }
    for (const [width,height] of [[320,568],[390,844],[568,320],[640,360],[768,1024],[1024,768],[1280,800]]){
      await p.setViewport({width,height});
      assert.ok(await p.$eval('#cine',d=>[d,...d.querySelectorAll('.cine-opciones,.mezclas label,.cine-recursos')].every(n=>
        n.scrollWidth<=n.clientWidth+1 && n.scrollHeight<=n.clientHeight+1)),'Desborde del piloto en '+width+' px');
      if ([390,1280].includes(width)) await foto('piloto-'+width);
    }
    await p.focus(radio+':checked');
    let disponibles=Number(!base.falta);
    for (const ruta of mezclas.slice(1)){
      await p.keyboard.press('ArrowRight');
      const datos=await comprobarMezcla(ruta);
      disponibles+=Number(!datos.falta);
      if (!base.falta&&!datos.falta){
        assert.ok(datos.pausa && Math.abs(datos.segundo-23.5)<0.05,'Se perdió la posición en '+ruta);
        assert.equal(datos.velocidad,1.25);
      }
    }
    if (disponibles===mezclas.length){
      // Dos cambios antes de recibir los metadatos del primer archivo.
      const inicio=await p.$eval('#cine',async d=>{
        const v=d.querySelector('video'), controles=d.querySelectorAll('input');
        await v.play();
        const t=v.currentTime;
        controles[0].click();
        controles[1].click();
        return t;
      });
      const cambio=await comprobarMezcla(mezclas[1]);
      assert.ok(!cambio.pausa && cambio.segundo>=inicio-0.05 && cambio.segundo<inicio+3);
    }
    await p.keyboard.press('Escape');
    await p.waitForFunction(()=>document.querySelector('#cine video').paused);
    await p.click('#piloto');
    await comprobarMezcla(mezclas[0]);
    await p.click('#cine [data-close]');
    assert.deepEqual(errores,[]);
    assert.deepEqual(externos,[]);
    console.log('15 grupos y',cuentas.length,'perfiles, teclado, búsqueda, móvil y 12 anchos verificados. Piloto con',
      disponibles,'de',mezclas.length,'mezclas reproducibles.');
  } finally {
    await browser.close();
  }
}
verificar().catch(e=>{console.error(e);process.exitCode=1;});
