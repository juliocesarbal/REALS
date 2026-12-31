'use strict';
(() => {
  const $ = (selector, nodo=document) => nodo.querySelector(selector);
  const $$ = (selector, nodo=document) => [...nodo.querySelectorAll(selector)];
  const { videos, redes, idiomas, cuentas } = JSON.parse($('#archivo').textContent);
  const nombres = {tiktok:'TikTok', instagram:'Instagram', youtube:'YouTube'};
  const tabs = ['Historia', 'Imagen y ritmo', 'Fuentes'];
  const formato = new Intl.NumberFormat('es-ES', {useGrouping:'always', maximumFractionDigits:1});
  const tasaFmt = new Intl.NumberFormat('es-ES', {minimumFractionDigits:2,maximumFractionDigits:2});
  const fechaFmt = new Intl.DateTimeFormat('es-ES', {year:'numeric',month:'short',day:'numeric',timeZone:'UTC'});
  const fecha = s => s && Number.isFinite(Date.parse(s)) ? fechaFmt.format(new Date(s)).replaceAll(' de ',' ') : s;
  const entero = n => n == null ? '—' : formato.format(n);
  const tasa = n => n == null ? '—' : tasaFmt.format(n) + ' %';
  const duracion = n => n == null ? '—' : Math.floor(Math.round(n)/60) + ':' + String(Math.round(n) % 60).padStart(2,'0');
  const compacto = n => n >= 999950 ? formato.format(n / 1e6)+' M' : n >= 10000 ? formato.format(n / 1000)+' mil' : entero(n);
  const abreviado = f => ['ttanon.com','24vids.com','tiktok.com'].includes(new URL(f.fuente).hostname.replace(/^www\./,''));
  const vistas = f => (abreviado(f) ? '≈ ' : '') + entero(f.vistas);
  const clave = f => f.plataforma + '/' + f.id;
  const cuenta = f => '@'+f.cuenta.replace(/^@/,'');
  const normalizar = cadena => cadena.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
  const puntos = (...partes) => partes.filter(Boolean).join('  ·  ');
  const movil = matchMedia('(max-width:880px)');
  const ficha = $('#ficha'), modal = $('#movil'), input=$('#buscar');
  const estado = {red:'tiktok', idioma:'es', perfil:'', criterio:'vistas', dir:-1, indice:0, tab:0, consulta:''};
  let filas = [], botonFila = null;

  // Todo el texto externo entra por textContent. Los enlaces se validan al compilar.
  function el(tipo, clase='', texto='') {
    const nodo = document.createElement(tipo);
    if (clase) nodo.className = clase;
    if (texto !== '') nodo.textContent = texto;
    return nodo;
  }
  function icono(nombre) {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns,'svg'), uso = document.createElementNS(ns,'use');
    svg.setAttribute('class','i');
    svg.setAttribute('aria-hidden','true');
    uso.setAttribute('href','#i-'+nombre);
    svg.append(uso);
    return svg;
  }
  function boton(texto, accion, clase='') {
    const b = el('button',clase,texto);
    b.addEventListener('click', accion);
    return b;
  }
  function enlace(url, texto, clase='') {
    const a = el('a',clase,texto);
    a.href=url;
    a.target='_blank';
    a.rel='noopener noreferrer';
    return a;
  }
  function seccion(nodo, titulo, contenido) {
    if (!contenido) return;
    nodo.append(el('h3','',titulo),el('p','',contenido));
  }
  function aviso(texto) {
    const p = el('div','resumen');
    p.append(icono('info'),el('span','',texto));
    return p;
  }
  const originales = videos.filter(f=>f.puesto);
  const textos = new Map(videos.map(f => [f,normalizar([
    nombres[f.plataforma], redes[f.plataforma], idiomas[f.idioma], f.id, cuenta(f), f.canal,
    f.titulo, f.historia, f.gancho, f.tema, f.personajes, f.relato, f.giro, f.cierre, f.estructura,
    f.visual,f.colores,f.animacion,f.rotulos,f.audio,f.aprendizaje,...(f.momentos||[]).flat()
  ].filter(Boolean).join(' '))]));
  const corte = videos.map(f=>f.observado).filter(Boolean).sort().at(-1);
  $('#fecha').textContent=fecha(corte);
  $('#fecha').dateTime=corte;
  $('#cuantos').textContent=originales.length;
  $('#redes').textContent=new Set(originales.map(f=>f.plataforma)).size;
  $('#lenguas').textContent=new Set(originales.map(f=>f.idioma)).size;

  function grupoActual() {
    if (estado.consulta) {
      const palabras = normalizar(estado.consulta).split(/\s+/);
      return videos.filter(f=>palabras.every(p=>textos.get(f).includes(p)));
    }
    if (estado.perfil) return videos.filter(f=>f.puesto_cuenta && cuenta(f).toLowerCase()==='@'+estado.perfil);
    return originales.filter(f=>f.plataforma===estado.red && f.idioma===estado.idioma);
  }
  function porCuenta(f) {
    return estado.consulta ? !f.puesto : Boolean(estado.perfil);
  }
  const puesto = f => porCuenta(f) ? f.puesto_cuenta : f.puesto;
  const empate = f => porCuenta(f) ? f.empate_cuenta : f.empate;
  const ordinal = f => String(puesto(f)).padStart(2,'0')+(empate(f)?'†':'');
  function ordenar(a,b) {
    const x=a[estado.criterio], y=b[estado.criterio];
    if (x == null || y == null) return (x == null)-(y == null) || b.vistas-a.vistas;
    return (x-y)*estado.dir || b.vistas-a.vistas || puesto(a)-puesto(b);
  }
  function botonResultado(f,i,maximo) {
    const b=boton('',()=>elegir(i,true),'fila');
    b.dataset.key=clave(f);
    b.title=f.titulo;
    b.setAttribute('aria-current',String(i===estado.indice));
    const nombre=el('span','nombre',f.titulo);
    nombre.lang=f.idioma_titulo||f.idioma;
    const sub=estado.consulta ? puntos(cuenta(f),nombres[f.plataforma],idiomas[f.idioma]) :
      puntos(cuenta(f),f.duracion_s?duracion(f.duracion_s):'');
    const resumen=el('span');
    resumen.append(nombre,el('span','cuenta',sub));
    const alcance=el('span','alcance');
    alcance.title=vistas(f)+' vistas';
    if (abreviado(f)) alcance.append(el('small','','≈'));
    alcance.append(compacto(f.vistas));
    const pista=el('span','pista'), valor=el('i');
    valor.style.width=Math.min(100,100*f.vistas/(maximo||1))+'%';
    pista.append(valor);
    alcance.append(pista);
    b.append(el('span','puesto',ordinal(f)), resumen, alcance,el('span','tasa',tasa(f.interaccion_pct)));
    b.setAttribute('aria-label',puntos('Puesto '+puesto(f), f.titulo, cuenta(f), vistas(f)+' vistas',
      f.interaccion_pct!=null ? tasa(f.interaccion_pct)+' de interacción' : 'Sin datos completos de interacción'));
    b.addEventListener('keydown',e=>{
      const siguiente={ArrowDown:i+1,ArrowUp:i-1,Home:0,End:filas.length-1}[e.key];
      if (siguiente==null) return;
      e.preventDefault();
      const n=Math.min(filas.length-1,Math.max(0,siguiente));
      if (!movil.matches) elegir(n);
      $('#resultados').children[n].focus();
    });
    return b;
  }
  function seleccionar(cambios) {
    Object.assign(estado,{perfil:'',criterio:'vistas',dir:-1,tab:0,consulta:'',indice:0},cambios);
    input.value='';
    presentar();
  }
  function presentar(anterior=null) {
    filas=grupoActual().sort(ordenar);
    estado.indice=Math.max(0,filas.indexOf(anterior));
    const buscando=Boolean(estado.consulta);
    $('#orden-tasa').disabled=!filas.some(f=>f.interaccion_pct!=null);
    for (const b of $$('#plataformas button'))
      b.setAttribute('aria-pressed',String(!buscando && !estado.perfil && b.dataset.red===estado.red));
    for (const b of $$('#perfiles button'))
      b.setAttribute('aria-pressed',String(!buscando && b.dataset.usuario===estado.perfil));
    $('#idioma').value=buscando||estado.perfil ? '' : estado.idioma;
    $('#consulta').hidden=!buscando;
    $('#limpiar').hidden=!input.value;
    $('kbd').hidden=Boolean(input.value);
    $('#estado').textContent=buscando?filas.length+' de '+videos.length+' fichas en todo el archivo':'';
    $('#listado').textContent=buscando?'Resultados':estado.perfil?'@'+estado.perfil:
      puntos(nombres[estado.red], idiomas[estado.idioma]);
    for (const b of $$('[data-order]')) {
      const activo=b.dataset.order===estado.criterio;
      b.setAttribute('aria-pressed',String(activo));
      $('span',b).textContent=activo ? (estado.dir<0?'↓':'↑') : '';
      b.setAttribute('aria-label',b.title+(activo?(estado.dir<0?', orden descendente':', orden ascendente'):''));
    }
    const maximo=Math.max(0,...filas.map(f=>f.vistas));
    const lista=$('#resultados');
    lista.replaceChildren(...filas.map((f,i)=>botonResultado(f,i,maximo)));
    lista.scrollTop=0;
    $('#pie-grupo').textContent=[
      buscando ? 'Cada puesto corresponde al grupo de origen de la ficha.' :
        estado.perfil ? 'Orden del perfil dentro de las publicaciones localizadas, incluidas las que quedan fuera de los grupos por idioma.' :
        'Las diez más vistas de la muestra por red e idioma. El puesto se conserva al cambiar el orden.',
      filas.some(empate) ? '† Empate en las vistas registradas.' : '',
      filas.some(abreviado) ? '≈ Cifra abreviada en el origen.' : '',
      filas.some(f=>f.interaccion_pct==null)?'— Dato incompleto.':''
    ].filter(Boolean).join(' ');
    if (!filas.length) {
      const vacio=el('div','sin');
      vacio.append(el('p','',buscando?'No se encontraron fichas. Probá con una palabra del título, una cuenta o un personaje.':
        'Este perfil aún no tiene publicaciones clasificadas.'),boton('Ver TikTok en español',()=>seleccionar({red:'tiktok',idioma:'es'})));
      lista.append(vacio);
      ficha.replaceChildren(el('p','sin','Elegí otra búsqueda o un grupo para leer sus fichas.'));
      return;
    }
    elegir(estado.indice);
    if (anterior && !movil.matches) botonFila.scrollIntoView({block:'nearest'});
  }
  function elegir(indice,abrir=false) {
    if (!filas[indice]) return;
    estado.indice=indice;
    const previo=botonFila;
    botonFila=$('#resultados').children[indice];
    previo?.setAttribute('aria-current','false');
    botonFila.setAttribute('aria-current','true');
    if (movil.matches && abrir && !modal.open) {
      modal.append(ficha);
      modal.showModal();
    }
    if (abrir && !movil.matches) botonFila.scrollIntoView({block:'nearest'});
    detalle(filas[indice]);
  }

  function historia(f,nodo) {
    if (f.fuente_relato && f.fuente_relato!==f.url) nodo.append(aviso('El relato se apoya en otra versión. La edición puede variar.'));
    else if (f.evidencia==='transcripcion') nodo.append(aviso('Historia reconstruida a partir de los subtítulos de la publicación.'));
    else if (['descripcion','titulo'].includes(f.evidencia) || (!f.relato && f.evidencia!=='video'))
      nodo.append(aviso('Alcance limitado a la premisa disponible. Consultá la evidencia en Fuentes.'));
    nodo.append(el('p','',f.historia));
    for (const [k,t] of Object.entries({gancho:'Gancho',personajes:'Personajes',relato:'Desarrollo',giro:'Giro',cierre:'Cierre'})) {
      if (f[k]!==f.historia) seccion(nodo,t,f[k]);
    }
    if (f.estructura) {
      const momentos=f.estructura.split(' · ').map(t=>t.match(/^(\d+):([0-5]\d) (.+)$/));
      if (f.plataforma==='youtube' && momentos.every(Boolean)) {
        nodo.append(el('h3','','Recorrido por el Short'));
        const linea=el('ol','secuencia');
        for (const [,m,s,texto] of momentos) {
          const li=el('li');
          li.append(enlace('https://www.youtube.com/watch?v='+f.id+'&t='+(Number(m)*60+Number(s))+'s',m+':'+s),el('span','',texto));
          linea.append(li);
        }
        nodo.append(linea);
      } else seccion(nodo,'Secuencia',f.estructura);
    }
    seccion(nodo,'Idea para probar',f.aprendizaje);
  }
  function imagen(f,nodo) {
    const tipo = f.evidencia==='video' ? 'Se revisaron escenas concretas. El texto indica qué momentos se pudieron observar.' :
      f.visual ? 'La referencia visual es una imagen fija. Las acciones narradas no confirman movimientos de cámara.' :
      'No hay una observación visual suficiente para describir la escena. La ficha conserva los datos disponibles.';
    nodo.append(aviso(tipo));
    if (f.visual) nodo.append(el('p','',f.visual));
    for (const [k,t] of Object.entries({colores:'Paleta',animacion:f.evidencia==='video'?'Movimiento':'Acciones del relato',rotulos:'Rótulos',audio:'Sonido'}))
      seccion(nodo,t,f[k]);
    if (f.palabras_minuto_aprox) seccion(nodo,'Ritmo estimado',entero(f.palabras_aprox)+' palabras en los subtítulos, unas '+entero(f.palabras_minuto_aprox)+' por minuto de video.');
    if (f.momentos?.length) {
      nodo.append(el('h3','','Momentos revisados'));
      const linea=el('ol','secuencia');
      for (const [tiempo,accion] of f.momentos) {
        const li=el('li');
        li.append(el('b','',tiempo),el('span','',accion));
        linea.append(li);
      }
      nodo.append(linea);
    }
    seccion(nodo,'Medición',f.medicion);
  }
  function fuentes(f,nodo) {
    const origen={transcripcion:'Subtítulos',video:'Escenas revisadas',titulo:'Título',indice:'Índice público',descripcion:'Descripción'};
    nodo.append(el('p','',puntos(origen[f.evidencia], 'Consulta del '+fecha(f.observado))));
    if (f.notas) nodo.append(el('p','',f.notas));
    if (f.observacion) nodo.append(el('p','',f.observacion));
    if (f.region && f.fuente_region) seccion(nodo,'Región atribuida al canal',f.region);
    if (f.puesto_cuenta) seccion(nodo,'Puesto del perfil',ordinalPerfil(f)+' en TikTok dentro de '+cuenta(f)+'.');
    if (f.puesto) seccion(nodo,'Puesto del grupo','#'+f.puesto+' en '+redes[f.plataforma]+' · '+idiomas[f.idioma]+'.');
    seccion(nodo,'Interacción','100 × (me gusta + comentarios) / vistas. Los datos ausentes no se cuentan como cero.');
    if (f.control) {
      const m=f.control;
      const tasa=m.vistas ? (100*(m.likes+m.comentarios)/m.vistas).toLocaleString('es-BO',{maximumFractionDigits:2})+' % de interacción.' : '';
      seccion(nodo,'Control en TikTok · '+m.fecha_consulta_utc.replace('T',' ').replace('Z',' UTC'),
        entero(m.vistas)+' vistas, '+entero(m.likes)+' me gusta, '+entero(m.comentarios)+' comentarios, '+
        entero(m.compartidos)+' compartidos y '+entero(m.guardados)+' guardados. '+tasa+
        ' El puesto conserva las vistas de la primera medición.');
    }
    if (f.empate||f.empate_cuenta) nodo.append(el('p','','La cifra de vistas coincide con otra de la muestra. El orden reproduce el de las fuentes.'));
    const enlaces=el('div','fuentes');
    for (const [k,t] of Object.entries({fuente:'Fuente de cifras',fuente_relato:'Versión usada para el relato',fuente_visual:'Referencia visual',fuente_region:'Región del canal'})) {
      if (f[k]) {
        const etiqueta=k==='fuente_relato' && f[k]===f.url ? 'Texto de la publicación' : t;
        const a=enlace(f[k],etiqueta+' · '+new URL(f[k]).hostname.replace(/^www\./,''));
        a.append(icono('abrir'));
        enlaces.append(a);
      }
    }
    if (f.analisis && /^\.\.\/\.\.\/[\w.-]+\.md$/.test(f.analisis))
      enlaces.append(enlace('fichas/'+f.analisis.split('/').pop(),'Análisis ampliado'));
    nodo.append(enlaces);
    const otras=videos.filter(o=>o!==f && (f.fuente_relato===o.url || o.fuente_relato===f.url));
    if (otras.length) nodo.append(el('h3','','Fichas relacionadas'));
    for (const otra of otras) {
      const b=boton(puntos(nombres[otra.plataforma],otra.titulo),()=>{
        seleccionar(otra.puesto?{red:otra.plataforma,idioma:otra.idioma}:{perfil:cuenta(otra).slice(1).toLowerCase()});
        elegir(filas.indexOf(otra),true);
        ficha.focus({preventScroll:true});
      },'relacion');
      b.prepend(icono('siguiente'));
      nodo.append(b);
    }
  }
  const ordinalPerfil=f=>'#'+f.puesto_cuenta+(f.empate_cuenta?'†':'');
  function detalle(f) {
    const cab=el('div','ficha-top'), datos=el('div','rotulos');
    datos.append(el('strong','','#'+ordinal(f)),icono(f.plataforma),puntos(nombres[f.plataforma],idiomas[f.idioma]));
    const paso=el('div','paginador');
    for (const [delta,nombre] of [[-1,'anterior'],[1,'siguiente']]) {
      const i=estado.indice+delta;
      const b=boton('',()=>{
        elegir(i,true);
        const destino=$('[data-paso="'+nombre+'"]',ficha);
        (destino.disabled?$('.paginador button:not(:disabled)',ficha):destino)?.focus({preventScroll:true});
      });
      b.disabled=!filas[i];
      b.dataset.paso=nombre;
      b.setAttribute('aria-label','Ficha '+nombre);
      b.append(icono(nombre));
      paso.append(b);
    }
    cab.append(datos,paso);
    const titulo=el('h2','',f.titulo);
    titulo.lang=f.idioma_titulo||f.idioma;
    const autor=el('p','autor',puntos(cuenta(f),fecha(f.publicado),f.duracion_s?duracion(f.duracion_s):''));
    const cifras=el('dl','estadisticas');
    for (const [label,n] of [['Vistas',vistas(f)],['Me gusta',entero(f.likes)],['Interacción',tasa(f.interaccion_pct)],
        ['Comentarios',entero(f.comentarios)],['Compartidos',entero(f.compartidos)],['Guardados',entero(f.guardados)]]) {
      if (n==='—' && cifras.children.length>=3) continue;
      const caja=el('div');
      caja.append(el('dt','',label),el('dd','',n));
      cifras.append(caja);
    }
    const filtros=el('div','filtros'), lectura=el('div','lectura');
    filtros.setAttribute('role','tablist');
    filtros.setAttribute('aria-label','Apartados de la ficha');
    lectura.id='lectura';
    lectura.tabIndex=0;
    lectura.setAttribute('role','tabpanel');
    function activar(n,foco=false) {
      estado.tab=n;
      [...filtros.children].forEach((b,i)=>{
        b.setAttribute('aria-selected',String(i===n));
        b.tabIndex=i===n?0:-1;
      });
      lectura.setAttribute('aria-labelledby','tab'+n);
      lectura.replaceChildren();
      [historia,imagen,fuentes][n](f,lectura);
      if (foco) filtros.children[n].focus({preventScroll:true});
    }
    tabs.forEach((t,i)=>{
      const b=boton(t,()=>activar(i,true));
      b.id='tab'+i;
      b.setAttribute('role','tab');
      b.setAttribute('aria-controls','lectura');
      b.addEventListener('keydown',e=>{
        const n={ArrowRight:(i+1)%3,ArrowLeft:(i+2)%3,Home:0,End:2}[e.key];
        if (n!==undefined) { e.preventDefault(); activar(n,true); }
      });
      filtros.append(b);
    });
    const acciones=el('div','acciones');
    const abrir=enlace(f.url,'Ver en '+nombres[f.plataforma],'origen');
    abrir.append(icono('abrir'));
    const md=enlace(f.ruta,'Ficha .md','md');
    md.prepend(icono('documento'));
    acciones.append(abrir,md);
    ficha.replaceChildren(cab,titulo,autor,cifras,acciones,filtros,lectura);
    activar(estado.tab);
    ficha.scrollTop=0;
    if (modal.open) modal.scrollTop=0;
  }

  for (const [id,nombre] of Object.entries(nombres)) {
    const b=boton(nombre,()=>seleccionar({red:id}));
    b.dataset.red=id;
    b.prepend(icono(id));
    $('#plataformas').append(b);
  }
  $('#idioma').add(new Option('Idioma',''));
  $('#idioma').options[0].disabled=true;
  for (const [id,nombre] of Object.entries(idiomas)) $('#idioma').add(new Option(nombre,id));
  $('#idioma').addEventListener('change',e=>seleccionar({idioma:e.target.value}));
  for (const usuario of cuentas) {
    const b=boton('@'+usuario,()=>seleccionar({perfil:estado.perfil===usuario&&!estado.consulta?'':usuario}));
    b.dataset.usuario=usuario;
    $('#perfiles').append(b);
  }
  for (const b of $$('[data-order]')) b.addEventListener('click',()=>{
    const actual=filas[estado.indice];
    estado.dir=estado.criterio===b.dataset.order?-estado.dir:-1;
    estado.criterio=b.dataset.order;
    presentar(actual);
  });
  input.addEventListener('input',()=>{
    Object.assign(estado,{consulta:input.value.trim(),criterio:'vistas',dir:-1,tab:0});
    presentar();
  });
  input.addEventListener('keydown',e=>{
    if (e.key==='Enter' && filas.length) {
      e.preventDefault();
      elegir(0,true);
      if (!movil.matches) ficha.focus();
    }
  });
  document.addEventListener('keydown',e=>{
    if (e.key==='/' && !e.altKey && !e.metaKey && !e.ctrlKey && document.activeElement!==input && !$('dialog[open]')) {
      e.preventDefault();
      input.focus();
      input.select();
    }
  });
  for (const b of [$('#volver'),$('#limpiar')]) b.addEventListener('click',()=>{
    seleccionar({perfil:estado.perfil});
    if (b.id==='limpiar') input.focus();
  });
  $('#criterios').addEventListener('click',()=>$('#metodo').showModal());
  const cine=$('#cine'), video=$('video',cine), avisoVideo=$('.aviso',cine);
  const inicial=$('input[name=mezcla][checked]',cine), abrirMP4=$('#abrir-mp4');
  let pendiente=null;
  function cargarMezcla(opcion) {
    // Si cambia otra vez antes de cargar, o si falta el MP4, conservamos la posición anterior.
    pendiente??={segundo:video.currentTime, reproducir:!video.paused, velocidad:video.playbackRate};
    const etiqueta=opcion.labels[0];
    abrirMP4.href=opcion.value;
    $('span',abrirMP4).textContent='Abrir '+$('b',etiqueta).textContent+' en MP4';
    avisoVideo.hidden=true;
    $('code',avisoVideo).textContent=opcion.value;
    video.hidden=false;
    video.setAttribute('aria-label','Piloto en español con subtítulos integrados · '+etiqueta.textContent);
    video.src=opcion.value;
    if (pendiente.reproducir) video.play().catch(()=>{}); // Quedan los controles nativos.
  }
  video.addEventListener('loadedmetadata',()=>{
    if (!pendiente) return;
    video.currentTime=Math.min(pendiente.segundo,video.duration);
    video.playbackRate=pendiente.velocidad;
    pendiente=null;
  });
  for (const opcion of $$('input[name=mezcla]',cine))
    opcion.addEventListener('change',()=>cargarMezcla(opcion));
  $('#piloto').addEventListener('click',()=>{
    cine.showModal();
    inicial.checked=true;
    pendiente={segundo:0,reproducir:true,velocidad:1};
    cargarMezcla(inicial);
  });
  video.addEventListener('error',()=>{
    video.hidden=true;
    avisoVideo.hidden=false;
  });
  cine.addEventListener('close',()=>video.pause());
  for (const b of $$('[data-close]')) b.addEventListener('click',()=>b.closest('dialog').close());
  for (const dialogo of $$('dialog')) dialogo.addEventListener('click',e=>{
    const r=dialogo.getBoundingClientRect();
    if (e.target===dialogo && (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)) dialogo.close();
  });
  modal.addEventListener('close',()=>{
    $('#panel').append(ficha);
    botonFila?.focus();
  });
  movil.addEventListener('change',()=>{
    if (!movil.matches && modal.open) modal.close();
  });
  presentar();
})();
