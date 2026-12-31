"""Motor aislado de las series. Entradas locales verificadas, sin acceso al bot."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import wave

from reals import exportar, montaje, pistas as fondos
from . import Version, camara_series, mezcla_series


def _original(ruta):
    if ruta.resolve() != ruta or not ruta.is_file() or not ruta.stat().st_size:
        raise ValueError("Falta un recurso local de la revisión.")
    return ruta


def recursos(motor, destino):
    """Comprobar imagen y pistas antes de solicitar una locución nueva."""
    motor.base.verificar()
    fuente = motor.interpretacion.resultados / motor.base.edicion
    originales = motor.interpretacion.resultados / motor.material
    imagen = originales / "imagen.mp4"
    if motor.base.episodio == "flor-de-senal":
        imagen = fuente / "revision.mp4"
    _original(imagen)
    cuadros = motor.base.fotogramas
    camara_series._inspeccionar(montaje.FF, imagen, cuadros)
    musica = fuente / "musica.wav"
    if not musica.exists() and not motor.instrumental and motor.material == motor.base.edicion:
        musica = motor.interpretacion.privados / "musica.wav"
    pistas = [(musica, 2)]
    if not motor.instrumental:
        pistas += [(fuente / "voz.wav", 1), (fuente / "efectos.wav", 2)]
    for ruta, canales in pistas:
        with wave.open(str(_original(ruta)), "rb") as w:
            if (w.getnchannels(), w.getframerate(), w.getsampwidth(), w.getnframes()) != (
                    canales, 48000, 2, cuadros * 1600):
                raise ValueError("Una pista no corresponde a la duración de esta edición.")
        if ruta.name != "voz.wav":
            shutil.copyfile(ruta, destino / ruta.name)
    return fuente, imagen


def _audio(destino):
    """Decodificar el AAC del máster y verificar que haya sonido sin saturación."""
    analisis = subprocess.run(
        [montaje.FF, "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", "revision.mp4",
         "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        cwd=destino, check=True, capture_output=True).stderr.decode("utf-8", "replace").split("Summary:")[-1]
    nivel = re.search(r"\bI:\s*([-\d.]+) LUFS", analisis)
    pico = re.search(r"Peak:\s*([-\d.]+) dBFS", analisis)
    if not nivel or not pico or not -40 < float(nivel[1]) < -6 or float(pico[1]) > .1:
        raise ValueError("El audio resultante requiere revisión.")
    control = destino / "control"
    control.mkdir(exist_ok=True)
    (control / "sonido.json").write_text(json.dumps(
        {"lufs": float(nivel[1]), "pico_dbtp": float(pico[1])}), encoding="utf8")


def ejecutar(datos):
    if type(datos) is not dict or set(datos) != {"version", "sintetizables"}:
        raise ValueError("Pedido de edición incompleto.")
    v = Version(**datos["version"])
    motor = v.motor
    if (not v.edicion or v.sha or type(v.version) is not int or not motor.base.version < v.version < 10**8
            or v.archivo != f"{v.episodio}/v{v.version:02}/telegram.mp4"):
        raise ValueError("El resultado debe ser una revisión nueva.")
    destino = (v.raiz / v.archivo).parent
    if destino.resolve() != destino or not destino.is_dir() or any(destino.iterdir()):
        raise ValueError("Se necesita una carpeta de trabajo reservada y vacía.")
    ids = datos["sintetizables"]
    motor.reencuadre.validar(v.episodio, v.visuales, v.fotogramas)
    motor.interpretacion.validar(v.episodio, v.dialogos)
    if (type(ids) is not list or any(type(i) is not int for i in ids) or len(set(ids)) != len(ids)
            or not set(ids) <= {d["id"] for d in v.dialogos}):
        raise ValueError("Intervenciones fuera de la autorización.")
    fase = "recursos"
    try:
        fuente, imagen = recursos(motor, destino)
        propios = [a for a in v.visuales if any(
            p["objetivo"] in motor.propios for p in a.get("aspecto", []))]
        if propios:
            nueva = motor.modulo.renderizar(v.episodio, motor.material, destino, propios)
            if nueva is not None and Path(nueva) != destino / "imagen.mp4":
                raise ValueError("El motor no devolvió la imagen prevista.")
            imagen = _original(destino / "imagen.mp4")
            camara_series._inspeccionar(montaje.FF, imagen, v.fotogramas)
        if motor.instrumental:
            tiempos, cfg = {"duracion": v.fotogramas/v.fps}, {}
        else:
            nivel = fondos.restaurar(fuente, {}, obligatorio=motor.material != v.edicion)
            fase = "locución"
            tiempos, cfg = motor.interpretacion.aplicar(destino, v.dialogos, set(ids))
            cfg.update(nivel)
        fase = "mezcla"
        mezcla_series.aplicar(destino, fuente, tiempos, cfg, v.visuales, motor.instrumental)
        fase = "imagen"
        camara_series.renderizar(imagen, destino, v.visuales, v.fotogramas, motor.instrumental)
        fase = "exportación"
        _audio(destino)
        exportar.exportar(destino, instrumental=motor.instrumental, cuadros=v.fotogramas)
    except Exception as exc:
        # Jamás volcar texto de Telegram, credenciales, respuestas o argumentos de procesos.
        (destino / "fallo.txt").write_text(f"{fase} · {type(exc).__name__}\n", encoding="utf8")
        return {"locución": 3, "recursos": 4}.get(fase, 2)
    return 0


if __name__ == "__main__":
    raise SystemExit(ejecutar(json.loads(sys.stdin.buffer.read())))
