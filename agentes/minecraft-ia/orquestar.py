"""Serie de Minecraft IA. Sin modo de producción explícito, solo muestra el plan."""
import argparse
import importlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))
lote = importlib.import_module("agentes.minecraft-ia.lote")
serie = importlib.import_module("agentes.minecraft-ia.reals.lotes.serie")
PERFIL = BASE / "ops" / "serie.json"


def estado():
    s = serie.leer_estado(BASE)
    activo = s["activo"]
    print(f"Estado local · {s['estado']} · {len(s['pendientes'])} en la última consulta")
    if activo:
        print(f"{activo['clave']} · {activo['fase']} · {activo.get('incidencia', '')}")
        if activo.get("sha"):
            print("Huella de la copia", activo["sha"])


def simular(cfg):
    filas = []
    for n in range(cfg["pendientes"]):
        filas.append({"archivo": f"lote-2027-01-01-serie-{n+1:06d}-01/v01/telegram.mp4",
                      "estado": "en espera" if n == 0 else "pendiente"})
    for decision in ("en espera", "aprobada", "denegada"):
        filas[0]["estado"] = decision
        libres = cfg["pendientes"] - len(serie.pendientes(filas))
        print(f"{decision} · {libres} lugares libres · {'admitir un reel' if libres else 'esperar'}")
    print("Simulación con datos ficticios. Sin modelos, voz, render ni envío.")


def webgl():
    navegador = lote.produccion.transporte.webgl.browser_path()
    with tempfile.TemporaryDirectory(prefix="reals-webgl-", ignore_cleanup_errors=True) as tmp:
        # No dibuja ni guarda imágenes. Prueba el contexto que necesita Three.js.
        pagina = Path(tmp) / "webgl.html"
        pagina.write_text("""<body><script>
        document.body.textContent = document.createElement('canvas').getContext('webgl2')
          ? 'CONTEXTO_OK' : 'FALTA_WEBGL';</script></body>""", encoding="utf-8")
        prueba = subprocess.run([navegador, "--headless=new", "--no-first-run", "--no-default-browser-check",
            "--disable-background-networking", "--enable-gpu", "--ignore-gpu-blocklist",
            "--user-data-dir=" + str(Path(tmp)/"perfil"), "--dump-dom", pagina.as_uri()],
            env=lote.ideas.entorno(), capture_output=True, check=True, timeout=50)
        if b"<body>CONTEXTO_OK</body>" not in prueba.stdout:
            raise ValueError("El navegador no pudo abrir WebGL 2 en este equipo.")


def comprobar(cfg):
    webgl()
    print("WebGL 2 disponible.")
    lote.comprobar(cfg["pista"], cfg["modelo"], cfg["modelo_visual"])
    print(serie.recursos(BASE, cfg) or "Recursos de admisión disponibles.")
    print("Telegram se comprueba por separado con el módulo común.")


def procesar(*args, **kwargs):
    # El render, FFmpeg y el MCP se ejecutan sin heredar credenciales del receptor.
    entorno = lote.ideas.entorno()
    for nombre in ("CODEX_HOME", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                   "PYTHONUTF8", "IMAGEIO_FFMPEG_EXE", "REALS_FFMPEG", "FONTCONFIG_PATH"):
        if nombre in os.environ:
            entorno[nombre] = os.environ[nombre]
    original = os.environ.copy()
    try:
        os.environ.clear()
        os.environ.update(entorno)
        return lote.procesar(*args, **kwargs)
    finally:
        os.environ.clear()
        os.environ.update(original)


def correr(cfg, continuo, reanudar):
    from envios import telegram
    from envios.postiz.configuracion import habilitado
    control = BASE/"resultados"/"lotes"
    anterior = None
    with lote.exclusividad(control/"orquestador.lock"):
        while True:
            if (control/"PAUSA").exists():
                mensaje = "pausa solicitada"
            else:
                from reals.exclusion import Ocupado
                try:
                    with lote.turno(BASE):
                        mensaje = serie.paso(BASE, dict(cfg, postiz=habilitado()), telegram, procesar,
                                             lote.guardar, resolver=reanudar)
                    reanudar = False
                except Ocupado:
                    mensaje = "otro render en curso"
            if mensaje != anterior:
                print(mensaje, flush=True)
                anterior = mensaje
            if not continuo:
                return mensaje
            time.sleep(cfg["consulta_segundos"])


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group()
    modo.add_argument("--plan", action="store_true", help="Mostrar límites. Es la opción predeterminada.")
    modo.add_argument("--simular", action="store_true", help="Ensayar los cupos sin acceso al bot.")
    modo.add_argument("--estado", action="store_true", help="Leer el estado local sin llamar al bot.")
    modo.add_argument("--comprobar", action="store_true", help="Comprobar navegador, modelos y MCP, sin generar.")
    modo.add_argument("--paso", action="store_true", help="Admitir como máximo un episodio y salir.")
    modo.add_argument("--continuo", action="store_true", help="Atender la cola mientras el proceso esté activo.")
    cli.add_argument("--enviar", action="store_true", help="Habilitar producción con coste y entrega privada real.")
    cli.add_argument("--reanudar", action="store_true", help="Revisado el incidente, recuperar el mismo trabajo.")
    cli.add_argument("--perfil", type=Path, default=PERFIL)
    args = cli.parse_args(argv)
    real = args.paso or args.continuo
    if real != args.enviar or (args.reanudar and not args.paso):
        cli.error("Para producir usá --paso o --continuo junto con --enviar. --reanudar requiere --paso.")
    cfg = serie.configurar(args.perfil)
    if args.estado:
        estado()
    elif args.simular:
        simular(cfg)
    elif args.comprobar:
        comprobar(cfg)
    elif real:
        # La revisión del servidor es explícita. Las consultas de espera no arrancan Codex.
        correr(cfg, args.continuo, args.reanudar)
    else:
        from envios.postiz.configuracion import habilitado
        print("Minecraft IA · 1 reel activo ·", cfg["pendientes"], "pendientes como máximo en Telegram")
        print("Concepto → reparto → guion → comprobación → voz y render → control visual → revisión privada")
        print(cfg["modelo"], "medium · visual", cfg["modelo_visual"], "medium")
        print("Fondo privado ·", cfg["pista"], "·", "aprobar en Telegram solicita publicación en "
              "Instagram, Facebook y YouTube por Postiz" if habilitado() else "solo Telegram para revisión")
        print(f"Máximo {cfg['reels_dia_utc']} inicios al día UTC, {cfg['llamadas_por_reel']} consultas "
              f"y {cfg['caracteres_por_reel']} caracteres de voz por reel. Sin ejecución.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as error:
        # No volcar respuestas de proveedores, credenciales ni notas en registros de servicio.
        if isinstance(error, ValueError) and type(error) is ValueError and not ("--enviar" in sys.argv):
            print(error, file=sys.stderr)
        sys.exit(f"Comprobación pendiente · {type(error).__name__}. Consultá --estado y la guía de la serie.")
