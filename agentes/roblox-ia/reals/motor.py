"""Materializa una copia aislada de mi-canal v1.1. No ejecuta el instalador del ZIP."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "recursos" / "privados" / "mi-canal"
WORK = ROOT / ".local" / "motor"
OUT = ROOT / "resultados"
MANIFEST = json.loads((ROOT / "investigacion/base-original.json").read_text("utf-8"))
FINGERPRINT = "c9693b83e8bd607f3c8b187d46c282bcd77a7baaf2b4b5a065c05501cdd8d3f9"


def verify(base=BASE):
    for key, expected in MANIFEST["archivos"].items():
        path = base / key
        if not path.resolve().is_relative_to(base.resolve()) or not path.is_file():
            raise ValueError(f"Falta o es inseguro {key}")
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Cambió el original {key}. Guarda los cambios aparte antes de continuar.")
    return len(MANIFEST["archivos"])


def unpack(path):
    if sha256(path.read_bytes()).hexdigest() != FINGERPRINT:
        raise ValueError("ZIP distinto a mi-canal v1.1. No se ha extraído nada.")
    if BASE.exists():
        verify()
        return
    if not BASE.parent.resolve().is_relative_to(ROOT):
        raise ValueError("La carpeta de recursos privados sale del agente.")
    BASE.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=BASE.parent) as folder, ZipFile(path) as src:
        dest = Path(folder) / "base"
        for key in MANIFEST["archivos"]:
            target = dest / key
            if not target.resolve().is_relative_to(dest.resolve()):
                raise ValueError(key)
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(src.read(key))
        verify(dest)
        dest.rename(BASE)


def adapt(key, data):
    if key.endswith("/pelicula.js"):
        s = data.decode("utf-8")
        s = "import { montarLetra } from '../lugares/letra.js';\n" + s
        s = s.replace("    this.palabras = voz.", """    this.util = guion.letra ? montarLetra(this.lugar) : null;
    this.palabras = voz.""")
        s = s.replace("    this.camara.poner(x.plan", """    if (this.util) {
      const ajuste = typeof x.util === 'function' ? x.util(s, x.dura, this.quien) : x.util;
      this.util(ajuste || {}, s);
    }
    this.camara.poner(x.plan""")
        if s.count("this.util(") != 1 or "this.util =" not in s:
            raise ValueError("El motor cambió. Revisar la integración del pupitre.")
        return s.encode("utf-8")
    if key.endswith("/subtitulos.js"):
        s = data.decode("utf-8")
        s = "import { pintarNombre } from './marcador.js';\n" + s
        s = s.replace("contadorAltura: 0.075", "contadorAltura: 0.120")
        s = s.replace("W * 0.86", "W * 0.77")
        s = s.replace("const q = this.n.alto * 0.04", """if (pintarNombre(c,W,H,n)) return;
      const q = this.n.alto * 0.04""")
        s = s.replace(".toLowerCase(), clave =", """.toLowerCase()
      .replace(/^nico$/, 'Nico').replace(/^lía$/, 'Lía'), clave =""")
        return s.encode("utf-8")
    if not key.endswith(".mjs"):
        return data
    s = data.decode("utf-8")
    if key.endswith("/abrir.mjs"):
        s = s.replace("navegador = [P.ProgramFiles", """navegador = [P.REALS_BROWSER, '/usr/bin/chromium',
    '/usr/bin/chromium-browser', '/usr/bin/google-chrome', P.ProgramFiles""")
        s = s.replace(".find((r) => existsSync(r))", ".find((r) => r && existsSync(r))")
        s = s.replace("process.platform === 'win32' ? '--use-angle=d3d11' : '--use-angle=metal',",
                      """...(P.REALS_RENDERER === 'cpu' ? ['--use-gl=angle','--use-angle=swiftshader'] :
           process.platform === 'win32' ? ['--use-angle=d3d11'] :
           process.platform === 'darwin' ? ['--use-angle=metal'] : []),""")
        s = s.replace("protocolTimeout: 0", "protocolTimeout: 1800000")
        s = s.replace("const ruta = resolve(join(BASE, decodeURIComponent(q.url.split('?')[0])));",
                      """let ruta;
    try { ruta = resolve(join(BASE, decodeURIComponent(q.url.split('?')[0]))); }
    catch { r.writeHead(400).end(); return; }""")
    if key.endswith("/grabar.mjs"):
        # Fotogramas de acceso en intervalos de dos segundos para edición desde el móvil.
        original = "'-c:a', 'aac', '-b:a', '192k',"
        if s.count(original) != 1:
            raise ValueError("Cambió la configuración de audio del motor.")
        s = s.replace(original, """...(process.env.REALS_EDICION === '1' ?
      ['-g', String(2*CPS), '-keyint_min', String(2*CPS), '-sc_threshold', '0', '-flags', '+cgop',
       '-maxrate', '18M', '-bufsize', '20M', '-metadata:s:a:0', 'language=spa',
       '-metadata:s:v:0', 'language=spa', '-c:a', 'aac', '-b:a', '256k'] :
      ['-c:a', 'aac', '-b:a', '192k']),""")
    s = s.replace("spawn('ffmpeg',", "spawn(process.env.REALS_FFMPEG || 'ffmpeg',")
    s = s.replace("spawnSync('ffmpeg',", "spawnSync(process.env.REALS_FFMPEG || 'ffmpeg',")
    return s.encode("utf-8")


def materialize():
    verify()
    for key in MANIFEST["archivos"]:
        # Solo se necesita esta parte en el espacio que sirve el navegador local.
        if not key.startswith(("2-mundo/", "3-personaje/", "4-historias/")) and key != "mi-canal.json":
            continue
        target = WORK / key
        if not target.resolve().is_relative_to(WORK.resolve()):
            raise ValueError(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        content = adapt(key, (BASE / key).read_bytes())
        if not target.is_file() or content != target.read_bytes():
            target.write_bytes(content)
    # El material propio tiene su espacio editable y versionado fuera de la distribución.
    overlay = ROOT / "produccion" / "motor"
    if overlay.is_dir():
        for path in overlay.rglob("*"):
            if not path.is_file():
                continue
            key = path.relative_to(overlay)
            if (key.parts[0] not in ("3-personaje", "4-historias", "mi-canal.json")
                    and key.as_posix() not in ("2-mundo/lugares/letra.js", "2-mundo/motor/marcador.js")):
                continue
            if path.suffix not in (".json", ".js", ".md", ".txt") or path.is_symlink():
                raise ValueError(path)
            target = WORK / key
            if not target.resolve().is_relative_to(WORK.resolve()):
                raise ValueError(key)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.is_file() or target.read_bytes() != path.read_bytes():
                shutil.copyfile(path, target)
    if not (WORK / "2-mundo/lugares/letra.js").is_file():
        raise ValueError("Falta el módulo de utilería del piloto.")


def dependencies():
    lock = json.loads((WORK / "2-mundo/package-lock.json").read_text("utf-8"))
    for key, package in lock["packages"].items():
        if key and (not package.get("resolved", "").startswith("https://registry.npmjs.org/")
                    or not package.get("integrity", "").startswith("sha512-")):
            raise ValueError(f"Revisar dependencia {key}")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise ValueError("Falta npm. Se necesita Node 22.12 o posterior.")
    subprocess.run([npm, "ci", "--no-audit", "--no-fund", "--ignore-scripts"],
                   cwd=WORK / "2-mundo", check=True, timeout=300)


def ffmpeg():
    path = os.environ.get("REALS_FFMPEG") or shutil.which("ffmpeg")
    if not path:
        try:
            from imageio_ffmpeg import get_ffmpeg_exe
            path = get_ffmpeg_exe()
        except (ImportError, RuntimeError):
            raise ValueError("Falta FFmpeg. Instálalo o define REALS_FFMPEG.") from None
    return path


def run_scene(name, action, *, height=960, times="0", start=0, end=None, movie=None, output=None,
              cpu=False, edicion=False):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("Nombre inválido")
    if height not in (640, 960, 1280, 1920):
        raise ValueError("Altura inválida")
    if not re.fullmatch(r"\d+(?:\.\d+)?(?:,\d+(?:\.\d+)?)*", times):
        raise ValueError("Instantes inválidos")
    if not (0 <= start < (600 if end is None else end) <= 600):
        raise ValueError("Intervalo inválido")
    if not (WORK / "2-mundo/node_modules/puppeteer-core/package.json").exists():
        raise ValueError("Primero ejecuta python -m reals.motor preparar")
    if not (WORK / "4-historias" / name / "tomas.js").is_file():
        raise ValueError("Historia sin tomas")
    out = output.resolve() if output else OUT / name / action
    node = shutil.which("node")
    if not node:
        raise ValueError("Falta Node")
    cmd = [node, "2-mundo/motor/" + action + ".mjs"]
    if action == "foto":
        cmd += ["--historia", name, "--t", times, "--alto", str(height), "--salida", str(out)]
    elif action == "grabar":
        cmd += [name, "--alto", str(height), "--de", str(start)]
        if end is not None:
            cmd += ["--a", str(end)]
        if not output:
            out = out.parent / f"{name}-{height}.mp4"
        if out.suffix.lower() != ".mp4" or out.exists():
            raise ValueError("La salida debe ser un MP4 nuevo.")
        cmd += ["--salida", str(out)]
    elif action == "revisar":
        cmd += [name, "--salida", str(out)]
        if movie:
            cmd += ["--video", str(movie.resolve(strict=True))]
    else:
        raise ValueError("Acción desconocida")
    safe = {"PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP", "TMPDIR",
            "LOCALAPPDATA", "APPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "LANG", "DISPLAY",
            "XDG_RUNTIME_DIR", "REALS_BROWSER", "WINDIR", "COMSPEC"}
    env = {k: v for k, v in os.environ.items() if k.upper() in safe}
    if cpu:
        env["REALS_RENDERER"] = "cpu"
    if edicion:
        if action != "grabar":
            raise ValueError("La opción --edicion solo está disponible para grabar.")
        env["REALS_EDICION"] = "1"
    if action != "foto":
        env["REALS_FFMPEG"] = str(ffmpeg())
    subprocess.run(cmd, cwd=WORK, env=env, check=True, timeout=7200)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("verificar", "preparar", "foto", "grabar", "revisar"))
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--historia", default="01-elevador")
    parser.add_argument("--alto", type=int, default=960)
    parser.add_argument("--t", default="0")
    parser.add_argument("--de", type=float, default=0)
    parser.add_argument("--a", type=float)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--edicion", action="store_true",
                        help="Usa fotogramas clave cada 2 s y audio AAC en español a 256 kb/s.")
    args = parser.parse_args()
    if args.edicion and args.accion != "grabar":
        parser.error("La opción --edicion solo está disponible para grabar.")
    try:
        if args.zip:
            unpack(args.zip)
        print(f"Original v1.1 comprobado · {verify()} archivos", flush=True)
        if args.accion == "verificar":
            return
        materialize()
        if args.accion == "preparar":
            dependencies()
            return
        run_scene(args.historia, args.accion, height=args.alto, times=args.t, start=args.de,
                  end=args.a, output=args.salida, movie=args.video, cpu=args.cpu, edicion=args.edicion)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        parser.exit(1, f"Motor detenido. {e}\n")


if __name__ == "__main__":
    main()
