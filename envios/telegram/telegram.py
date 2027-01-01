"""Revisión privada, con publicación opcional y explícita en tarjetas nuevas de la serie."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import struct
import sys
import time
from contextlib import closing, contextmanager, nullcontext

from .clave_telegram import cargar, cargar_titular, directorio
from . import notas, opinion, publicacion


ACCIONES = {"a": ("✅ Aprobar", "aprobada"), "e": ("⏸ En espera", "en espera"),
            "d": ("❌ Denegar", "denegada")}
FINALES = ("aprobada", "denegada")
METODOS = {"getMe", "getWebhookInfo", "getChat", "copyMessage", "getUpdates", "editMessageReplyMarkup",
           "editMessageCaption", "answerCallbackQuery", "sendMessage", "editMessageMedia", "editMessageText"}


class TelegramError(Exception):
    """Solo mensajes controlados. Nunca incluye URL del bot ni cuerpo de la respuesta."""
    def __init__(self, mensaje, rechazo=False, *, codigo=None, espera=0, previo=False, definitivo=False):
        super().__init__(mensaje)
        self.rechazo = rechazo
        self.codigo = codigo
        self.espera = espera if type(espera) is int and 0 < espera <= 86400 else 0
        self.previo = previo
        self.temporal = not definitivo and (not rechazo or codigo == 429)


class TecladoSinCambios(TelegramError):
    """Telegram ya tiene exactamente el teclado solicitado en ese mensaje."""


def multipart(datos, video):
    sep = secrets.token_hex(24)
    bloque = bytearray()
    for k, v in datos.items():
        if not isinstance(v, str):
            v = json.dumps(v,ensure_ascii=False,separators=(',',':'))
        bloque.extend((f'--{sep}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n').encode())
    bloque.extend((f'--{sep}\r\nContent-Disposition: form-data; name="video"; filename="reel.mp4"\r\n'
                   'Content-Type: video/mp4\r\n\r\n').encode())
    bloque.extend(video)
    bloque.extend(f'\r\n--{sep}--\r\n'.encode())
    return f'multipart/form-data; boundary={sep}', bloque


class API:
    def __init__(self, cfg):
        self.cfg = cfg

    def __call__(self, metodo, datos=None, video=None):
        if metodo not in METODOS:
            raise ValueError("Operación no prevista.")
        datos = datos or {}
        if video is None:
            mime, cuerpo = 'application/json',json.dumps(datos,ensure_ascii=False).encode()
        else:
            mime, cuerpo = multipart(datos,video)
        c = http.client.HTTPSConnection('api.telegram.org', timeout=300 if video else 20+datos.get('timeout',0))
        conectado = False
        try:
            c.connect()
            conectado = True
            c.request("POST", "/bot"+self.cfg['token']+"/"+metodo, cuerpo, {'Content-Type':mime})
            resp = c.getresponse()
            d = json.loads(resp.read())
            if d.get('ok') and 'result' in d and resp.status==200:
                return d['result']
            if (metodo == "editMessageReplyMarkup" and resp.status == 400 and d.get("ok") is False
                    and d.get("error_code") == 400 and isinstance(d.get("description"), str)
                    and re.fullmatch(r"Bad Request: message is not modified(?:: .+)?", d["description"], re.I)):
                raise TecladoSinCambios("El teclado ya coincide.", rechazo=True, codigo=400)
            causas = {400:"solicitud inválida o chat inaccesible",401:"credencial inválida",
                      403:"abrí el bot y pulsá Iniciar, o comprobá el bloqueo",
                      409:"otro receptor activo", 413:"archivo demasiado grande",429:"límite temporal"}
            tipo = causas.get(resp.status, "error del servidor")
            parametros = d.get("parameters") or {}
            raise TelegramError(f"{metodo} · HTTP {resp.status} · {tipo}",
                                d.get('ok') is False and 400<=resp.status<500, codigo=resp.status,
                                espera=parametros.get("retry_after") if isinstance(parametros,dict) else 0)
        except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError):
            raise TelegramError(f"Sin respuesta válida para {metodo}. Verifica el estado en Telegram.",
                                previo=not conectado) from None
        finally:
            c.close()

    def comprobar(self):
        me = self('getMe')
        if not (me['is_bot'] and me['username'].lower()==self.cfg['nombre']):
            raise ValueError("La cuenta del bot no coincide.")
        if self('getWebhookInfo').get('url'):
            raise ValueError("Ya hay un webhook. Se conserva sin cambios.")
        chat = self('getChat',{'chat_id':self.cfg['chat']})
        if chat['type']!='private' or chat['id']!=self.cfg['chat']:
            raise ValueError("No se pudo verificar el chat privado de destino.")
        return me['id']


def abrir(ruta=None):
    if ruta is None:
        d = directorio()
        d.mkdir(exist_ok=True,parents=True,mode=0o700)
        ruta = d/'entregas.sqlite3'
    db = sqlite3.connect(ruta, timeout=10)
    db.row_factory = sqlite3.Row
    db.executescript("""
      CREATE TABLE IF NOT EXISTS entregas(
       llave TEXT PRIMARY KEY, bot INTEGER NOT NULL, chat INTEGER NOT NULL,
       sha TEXT NOT NULL, titulo TEXT NOT NULL, estado TEXT NOT NULL, mensaje INTEGER,
       creado TEXT DEFAULT CURRENT_TIMESTAMP, fecha TEXT DEFAULT CURRENT_TIMESTAMP,
       visible INTEGER NOT NULL DEFAULT 1,
       UNIQUE(bot,chat,sha), UNIQUE(bot,chat,mensaje));
      CREATE TABLE IF NOT EXISTS decisiones(
       id INTEGER PRIMARY KEY, llave TEXT NOT NULL, accion TEXT NOT NULL,
       fecha TEXT DEFAULT CURRENT_TIMESTAMP);
      CREATE TABLE IF NOT EXISTS cursor_bot(bot INTEGER PRIMARY KEY, desde INTEGER NOT NULL);
    """)
    opinion.instalar(db)
    from . import subida
    subida.instalar(db)
    notas.instalar(db)
    publicacion.instalar(db)
    return db


def menu(llave,estado='pendiente', *, responder=False):
    filas = [] if estado in FINALES else [[
        {"text":v[0],"callback_data":f"r1:{llave}:{k}"} for k,v in ACCIONES.items()
    ]]
    if responder:
        filas.append([{"text": "↩️ Responder", "callback_data": "c1:" + llave}])
    return {"inline_keyboard": filas}


def _anterior(db, bot, chat, sha):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='cambios'").fetchone():
        return None
    fila = db.execute("""SELECT resultado FROM cambios WHERE bot=? AND chat=? AND sha_nueva=?
                         AND resultado IS NOT NULL ORDER BY id DESC LIMIT 1""", (bot, chat, sha)).fetchone()
    return fila[0] if fila else None


def _editable(db, bot, chat, sha):
    from reals import correcciones
    return correcciones.es_original(sha) or _anterior(db, bot, chat, sha) is not None


def leyenda(titulo,estado):
    return (f"🎬 REALS · {titulo}\n\nEstado de revisión · {estado.capitalize()}\n"
            "La decisión vale solo para esta versión. No publica en redes.")


def campos_mp4(datos):
    """El Bot API puede devolver 0 s sin inspeccionar el MP4. Lee mvhd y tkhd de la misma copia."""
    salida = {}
    def cajas(inicio,fin):
        while inicio+8<=fin:
            n,tipo = struct.unpack_from(">I4s",datos,inicio)
            cab = 8
            if n==1:
                if inicio+16>fin:
                    break
                n = struct.unpack_from(">Q",datos,inicio+8)[0]
                cab = 16
            elif n==0:
                n = fin-inicio
            if n<cab or inicio+n>fin:
                break
            yield tipo,inicio+cab,inicio+n
            inicio+=n
    for tipo,ini,fin in cajas(0,len(datos)):
        if tipo!=b'moov':
            continue
        for tt,a,b in cajas(ini,fin):
            if tt==b'mvhd' and b-a>=32:
                version = datos[a]
                escala,duracion = struct.unpack_from(">IQ" if version==1 else ">II",
                                                     datos,a+(20 if version==1 else 12))
                if escala and 0<duracion/escala<=7200:
                    salida['duration'] = max(1,round(duracion/escala))
            if tt==b'trak':
                for pista,x,y in cajas(a,b):
                    if pista==b'tkhd' and y-x>=84:
                        ancho,alto = struct.unpack_from(">II",datos,y-8)
                        if 0<ancho>>16<16384 and 0<alto>>16<16384:
                            salida.update(width=ancho>>16,height=alto>>16)
    return salida


def botones(marcado):
    try:
        return [[x.get("callback_data") for x in fila] for fila in (marcado or {}).get("inline_keyboard",[])]
    except (AttributeError,TypeError):
        return []


def enviar(db,api,bot,archivo,titulo,*,sha_esperado=None,referencia=None,origen=None,sello_esperado=None,
           propuesta=None):
    from . import finales, subida
    if not titulo.strip() or len(titulo)>200 or api.cfg['token'] in titulo:
        raise ValueError("Revisa el título.")
    archivo = Path(archivo)
    if archivo.suffix.lower()!='.mp4' or not (0<archivo.stat().st_size<=50_000_000):
        raise ValueError("Usa un MP4 de hasta 50 MB.")
    datos = archivo.read_bytes()
    if datos[4:8]!=b'ftyp' or len(datos)>50_000_000:
        raise ValueError("El archivo no es un MP4 válido para este envío.")
    sha = hashlib.sha256(datos).hexdigest()
    if sha_esperado is not None and sha_esperado!=sha:
        raise ValueError("El contenido cambió desde el control editorial.")
    chat = api.cfg['chat']
    invitado = api.cfg.get("invitado",{}).get("chat")
    mensaje = None
    with db:
        db.execute('BEGIN IMMEDIATE')
        if sello_esperado is not None:
            from .despacho import _comprobar_sello
            _comprobar_sello(db, api.cfg, sello_esperado)
        anterior = db.execute("SELECT * FROM entregas WHERE bot=? AND chat=? AND sha=?",
                              (bot,chat,sha)).fetchone()
        if anterior and anterior['mensaje']:
            return f"Ya entregado · {sha[:12]} · {anterior['estado']}. Sin duplicar."
        if anterior and anterior['estado']!='rechazo API':
            llave, titulo = anterior["llave"], anterior["titulo"]
            mensaje = subida.retomar(db,llave,invitado)
        else:
            if origen:
                equivalente = db.execute("""SELECT e.sha,e.estado FROM entregas e
                    LEFT JOIN subidas s ON e.llave=s.llave WHERE e.bot=? AND e.chat=?
                    AND (e.sha=? OR s.origen=?) AND e.estado!='rechazo API'
                    ORDER BY e.rowid DESC LIMIT 1""", (bot,chat,origen,origen)).fetchone()
                if equivalente:
                    if equivalente['estado'] == 'sin confirmar':
                        raise ValueError("Entrega sin confirmar. Comprobá el chat antes de repetir.")
                    return f"Sin duplicar el envío · {equivalente['sha'][:12]} · {equivalente['estado']}."
            if referencia and referencia[0] == "minecraft-ia":
                ocupados = db.execute("""SELECT count(*) FROM entregas e JOIN subidas s ON s.llave=e.llave
                    WHERE e.bot=? AND e.chat=? AND s.agente='minecraft-ia'
                    AND e.estado IN ('pendiente','en espera','sin confirmar')""", (bot,chat)).fetchone()[0]
                if ocupados >= 3:
                    raise ValueError("La bandeja de Minecraft IA tiene tres revisiones pendientes o sin confirmar.")
            if anterior:
                db.execute("DELETE FROM postiz_fichas WHERE llave=?", (anterior["llave"],))
                db.execute("DELETE FROM subidas WHERE llave=?",(anterior['llave'],))
                db.execute("DELETE FROM entregas WHERE llave=?",(anterior['llave'],))
            llave = secrets.token_urlsafe(16)
            db.execute("INSERT INTO entregas(llave,bot,chat,sha,titulo,estado) VALUES(?,?,?,?,?,?)",
                       (llave,bot,chat,sha,titulo,'sin confirmar'))
            subida.reservar(db,llave,invitado,referencia,origen)
            if propuesta is not None:
                publicacion.reservar(db, llave, referencia, sha, origen, propuesta)
    info = campos_mp4(datos)
    teclado = menu(llave, responder=_editable(db,bot,chat,sha))
    pie = publicacion.pie(db, llave, "pendiente") or leyenda(titulo, "pendiente")
    r = subida.transferir(db,api,bot,llave,mensaje,datos,info,pie,teclado)
    ok = botones(r.get('reply_markup'))
    correcto = ok==botones(teclado)
    with db:
        db.execute("UPDATE entregas SET mensaje=?,estado='pendiente',visible=?,fecha=CURRENT_TIMESTAMP WHERE llave=?",
                   (r['message_id'],int(correcto),llave))
        db.execute("UPDATE subidas SET estado='confirmada',proxima=0 WHERE llave=?",(llave,))
    finales.actualizar(db, llave)
    copia = ""
    if invitado:
        try:
            copia = "\n" + opinion.compartir(db,api,bot,sha)
        except (ValueError,TelegramError) as error:
            raise TelegramError("El titular recibió el video. Revisar la copia de opinión. "+str(error)) from None
    if not correcto:
        return f"Video entregado · {sha[:12]} · el receptor deberá restablecer el menú." + copia
    cantidad = sum(map(len,ok))
    segundos = r['video'].get('duration') or info.get('duration','?')
    return (f"Telegram confirmó el video en el chat privado · {sha[:12]} · "
            f"{segundos} s · {cantidad} botones · pendiente." + copia)


def decidir(db,bot,chat,q):
    from . import finales
    msg = q.get('message') or {}
    obj = msg.get('chat') or {}
    m = re.fullmatch(r'r1:([a-zA-Z0-9_-]{22}):([aed])',q.get('data') or '')
    if (not m or (q.get('from') or {}).get('id')!=chat or obj.get('id')!=chat
            or obj.get('type')!='private' or (msg.get('from') or {}).get('id')!=bot
            or not msg.get('message_id')):
        return None
    llave, accion = m.groups()
    with db:
        db.execute('BEGIN IMMEDIATE')
        fila = db.execute("SELECT * FROM entregas WHERE bot=? AND chat=? AND llave=? AND mensaje=?",
                          (bot,chat,llave,msg['message_id'])).fetchone()
        if not fila:
            return None
        estado = fila['estado']
        if estado in FINALES or estado == ACCIONES[accion][1]:
            return estado
        if estado not in ('pendiente','en espera'):
            return None
        nuevo = ACCIONES[accion][1]
        if nuevo == "aprobada" and publicacion.revision(db, llave):
            if not publicacion.aprobar(db, llave, msg, estado):
                return None
        db.execute("UPDATE entregas SET estado=?,fecha=CURRENT_TIMESTAMP,visible=0 WHERE llave=?",(nuevo,llave))
        db.execute("INSERT INTO decisiones(llave,accion) VALUES(?,?)",(llave,nuevo))
    if nuevo in FINALES:
        finales.actualizar(db, llave)
    return nuevo


def reflejar(db,api,bot):
    for fila in db.execute("SELECT * FROM entregas WHERE bot=? AND chat=? AND visible=0",
                           (bot,api.cfg['chat'])).fetchall():
        estado = fila['estado']
        version = publicacion.revision(db, fila["llave"])
        try:
            pie = publicacion.pie(db, fila["llave"], estado) or leyenda(fila["titulo"], estado)
        except (KeyError, ValueError, TypeError):
            pie = "⚠️ Revisá la ficha de Postiz. No se pudo comprobar esta tarjeta."
        extra = opinion.resumen(db, api.cfg, fila["llave"])
        if len((pie+extra).encode("utf-16-le")) > 2048:
            extra = "\n\n💬 Opinión · " + extra.rsplit(" · ", 1)[-1]
        try:
            api('editMessageCaption',{'chat_id':fila['chat'],'message_id':fila['mensaje'],
                'caption':pie+extra,
                'reply_markup':menu(fila['llave'],estado,
                                    responder=_editable(db,bot,fila['chat'],fila['sha']))})
        except TelegramError as exc:
            print("Decisión guardada. No se confirmó la actualización del menú.",flush=True)
            if not exc.rechazo:
                continue
            # Un rechazo definitivo de la edición no debe dejar un bucle de peticiones.
            actualizada = -1
        else:
            actualizada = 1
        with db:
            db.execute("""UPDATE entregas SET visible=? WHERE llave=? AND estado=?
                          AND COALESCE((SELECT revision FROM postiz_fichas WHERE llave=entregas.llave),0)=?""",
                       (actualizada,fila['llave'],estado,version))
    opinion.reflejar(db,api,bot)


def consultar(db,api,bot,espera=0,*,asistente=None):
    ultimo = db.execute("SELECT desde FROM cursor_bot WHERE bot=?",(bot,)).fetchone()
    peticion = {'timeout':espera,'allowed_updates':['callback_query','message'],'limit':60}
    if ultimo:
        peticion['offset']=ultimo['desde']
    actualizaciones = api('getUpdates',peticion)
    for u in actualizaciones:
        if ultimo and u["update_id"] < ultimo["desde"]:
            continue
        q = u.get('callback_query') or {}
        if q.get('id') and (q.get('data') or '').startswith('c1:'):
            from . import responder
            try:
                responder.pulsar(db,api,bot,u['update_id'],q,asistente is not None)
            except TelegramError as exc:
                print("Revisá el estado de la tarjeta de respuesta. "+str(exc),flush=True)
        elif q.get('id'):
            es_opinion = (q.get('data') or '').startswith('o1:')
            try:
                estado = opinion.decidir(db,bot,api.cfg,q) if es_opinion else decidir(db,bot,api.cfg['chat'],q)
            except publicacion.Pausada as aviso:
                estado = None
                try:
                    api('answerCallbackQuery', {'callback_query_id': q['id'], 'text': str(aviso), 'show_alert': True})
                except TelegramError:
                    pass
            if estado is not None:
                print(("Opinión registrada · " if es_opinion else "Decisión registrada · ")+estado,flush=True)
                try:
                    texto = f'Opinión registrada · {estado}.' if es_opinion else f'Revisión · {estado}.'
                    api('answerCallbackQuery',{'callback_query_id':q['id'],'text':texto})
                except TelegramError:
                    pass
        with db:
            if "message" in u:
                if asistente is not None:
                    db.execute("BEGIN IMMEDIATE")
                if not notas.recibir(db,bot,api.cfg,u["message"],asistente) and asistente is not None:
                    from . import cambios
                    cambios.recibir(db,bot,api.cfg,u,asistente)
            db.execute("""INSERT INTO cursor_bot(bot,desde) VALUES(?,?) ON CONFLICT(bot)
                          DO UPDATE SET desde=max(desde,excluded.desde)""",(bot,u['update_id']+1))
    reflejar(db,api,bot)
    return len(actualizaciones)


@contextmanager
def receptor_unico():
    d = directorio()
    d.mkdir(exist_ok=True,parents=True,mode=0o700)
    with (d/'receptor.lock').open('a+b') as f:
        if not f.tell():
            f.write(b'0')
            f.flush()
        f.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:
            raise ValueError("Ya hay un receptor local en ejecución.") from None
        f.seek(1)
        f.truncate()
        f.write(str(os.getpid()).encode())
        f.flush()
        yield


def atender(db,api,bot,segundos,*,asistente=None):
    from . import postiz
    tareas = nullcontext()
    if asistente is not None:
        from .asistente import trabajadores
        tareas = trabajadores(db,api,bot,asistente)
    with receptor_unico(), tareas as fallo, postiz.receptor(db, bot, api.cfg["chat"]) as despachar:
        fin = time.monotonic()+segundos if segundos else None
        print("Escuchando las decisiones del chat configurado.",flush=True)
        if asistente is not None:
            print("Correcciones del titular habilitadas. Los pedidos claros inician la edición.",flush=True)
        errores = 0
        while fin is None or time.monotonic()<fin:
            if fallo is not None and fallo.is_set():
                raise ValueError("Revisá el estado local del asistente antes de reiniciar.")
            try:
                consultar(db,api,bot,25 if fin is None else min(25,max(0,int(fin-time.monotonic()))),
                          asistente=asistente)
                despachar()
                errores = 0
            except TelegramError as exc:
                if not exc.temporal or errores>=7:
                    raise
                errores+=1
                time.sleep(max(exc.espera,min(60,2**errores)))


def main():
    # Windows puede redirigir la salida con CP1252. Los títulos del chat incluyen emojis.
    if getattr(sys.stdout, 'reconfigure', None) and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='accion',required=True)
    fin = sub.add_parser('finalizar',help='Entregar una revisión terminada desde los resultados de su agente.')
    fin.add_argument('agente',help='Nombre de la carpeta del agente dentro de agentes/.')
    fin.add_argument('archivo',type=Path)
    fin.add_argument('--titulo',required=True,help='Episodio y versión de la revisión.')
    fin.add_argument('--sha256',help='Huella esperada después del control de calidad.')
    fin.add_argument('--simular',action='store_true',help='Validar sin credenciales, base de datos ni red.')
    movil = sub.add_parser('comprimir',help='Crear una copia local para Telegram sin enviarla.')
    movil.add_argument('agente')
    movil.add_argument('archivo', type=Path)
    sub.add_parser('estado')
    sub.add_parser('comprobar')
    habilitar = sub.add_parser('habilitar-respuesta', help='Activar Responder en el video ya entregado al titular.')
    habilitar.add_argument('sha', help='SHA-256 completo del MP4 recibido en Telegram.')
    habilitar.add_argument('--simular', action='store_true', help='Verificar el original local sin abrir el bot.')
    reenvio = sub.add_parser('reenviar',help='Tarjeta con botón Responder para el titular de una entrega confirmada.')
    reenvio.add_argument('sha',help='SHA-256 completo del video entregado.')
    reenvio.add_argument('--simular',action='store_true',help='Comprobar la copia original sin conectarse.')
    reenvio.add_argument('--ausencia-comprobada',action='store_true',
                         help='Recuperar una tarjeta incierta únicamente tras comprobar su ausencia en el chat.')
    inv = sub.add_parser('opinar',help='Comparte solo una revisión ya recibida con el destinatario de opinión.')
    inv.add_argument('sha',help='SHA-256 completo del video que ya recibió el titular.')
    inv.add_argument('--detalle',help='Texto del episodio para la tarjeta de opinión.')
    en = sub.add_parser('enviar')
    en.add_argument('archivo',type=Path)
    en.add_argument('--titulo',required=True)
    at = sub.add_parser('atender')
    at.add_argument('--segundos',type=int,default=0,help='0 mantiene el proceso hasta Ctrl+C')
    at.add_argument('--asistente',action='store_true',help='Interpretar correcciones privadas y procesarlas con Codex.')
    at.add_argument('--simular',action='store_true',help='Demostración local sin credenciales, red ni render.')
    a = p.parse_args()
    if os.name!='nt':
        os.umask(0o077)
    if a.accion=='habilitar-respuesta':
        from .responder import habilitar_respuesta
        print(habilitar_respuesta(a.sha, simular=a.simular))
        return
    if a.accion=='reenviar':
        from .responder import reenviar
        print(reenviar(a.sha,simular=a.simular,ausencia_comprobada=a.ausencia_comprobada))
        return
    if a.accion=='finalizar':
        from .despacho import finalizar
        print(finalizar(a.agente,a.archivo,a.titulo,sha_esperado=a.sha256,simular=a.simular))
        return
    if a.accion=='comprimir':
        from .despacho import comprimir
        print(comprimir(a.agente,a.archivo))
        return
    if a.accion=='enviar':
        from .despacho import enviar_archivo
        print(enviar_archivo(a.archivo,a.titulo))
        return
    asistente = None
    if a.accion=='atender':
        if a.simular:
            from .simulacion import demostrar
            demostrar()
            return
        if a.asistente:
            from .modelo import configurar
            asistente = configurar()
    cfg = cargar()
    api = API(cfg)
    with closing(abrir()) as db:
        if a.accion=='estado':
            for fila in db.execute("SELECT * FROM entregas WHERE chat=? AND bot=? ORDER BY creado",
                                   (cfg['chat'],int(cfg['token'].split(':',1)[0]))):
                print(f"{fila['sha'][:12]} · {fila['titulo']} · {fila['estado']} · {fila['fecha']} UTC"
                      +(" · revisar menú" if fila['visible']!=1 else ""))
                for red, estado in db.execute("SELECT red,estado FROM postiz_destinos WHERE llave=?",
                                              (fila["llave"],)):
                    print(f"  Postiz · {red} · {estado}")
                carga = db.execute("SELECT estado,intentos FROM subidas WHERE llave=?",(fila["llave"],)).fetchone()
                if carga and carga['estado']!='confirmada':
                    print(f"  Subida · {carga['estado']} · intentos {carga['intentos']}")
                if cfg.get("invitado"):
                    extra = db.execute("SELECT estado,visible FROM opiniones WHERE revision=? AND chat=?",
                                       (fila["llave"],cfg["invitado"]["chat"])).fetchone()
                    if extra:
                        print(f"  Opinión independiente · {extra['estado']}"+(" · revisar menú" if extra['visible']!=1 else ""))
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='cambios'").fetchone():
                from .cambios import resumen
                pedidos = resumen(db,int(cfg["token"].split(":",1)[0]),cfg["chat"])
                if pedidos:
                    print(pedidos)
            return
        bot = api.comprobar()
        if a.accion=='comprobar':
            print("Bot y chat privado verificados. Sin webhook.")
            if cfg.get("invitado"):
                chat = cfg['invitado']['chat']
                info = api("getChat",{"chat_id":chat})
                if info.get("type")!="private" or info.get("id")!=chat:
                    raise ValueError("No se pudo confirmar el invitado.")
                print("Destinatario de opinión verificado en otro chat privado.")
        elif a.accion=='opinar':
            print(opinion.compartir(db,api,bot,a.sha,a.detalle))
        else:
            atender(db,api,bot,a.segundos,asistente=asistente)


def cli():
    try:
        main()
    except (ValueError, TelegramError) as exc:
        sys.exit(str(exc))
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        sys.exit('Error local · '+type(exc).__name__+'. Verifica el estado antes de repetir.')


if __name__ == '__main__':
    cli()
