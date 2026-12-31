"""Controles de animación por cuadro a partir de la pista de la versión."""

from pathlib import Path
import subprocess

import imageio_ffmpeg
import numpy as np


_HZ = 24000
_VENTANA = 2048


def _leer(ruta, duracion):
    """Conservar los canales separados para que la contrafase no anule un acento."""
    ruta = Path(ruta).resolve(strict=True)
    proceso = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin",
         "-f", "wav", "-i", str(ruta), "-t", str(duracion + 0.1),
         "-ar", str(_HZ), "-ac", "2", "-f", "f32le", "-"],
        capture_output=True, check=True,
    )
    audio = np.frombuffer(proceso.stdout, dtype="<f4").reshape(-1, 2)
    if abs(len(audio) - round(duracion * _HZ)) > 1:
        raise ValueError(f"El WAV debe durar {duracion:g} s.")
    if not np.isfinite(audio).all() or np.max(np.abs(audio)) < 1e-5:
        raise ValueError("La pista está en silencio o contiene muestras no válidas.")
    return audio


def _espectro(audio, fps, cuadros):
    # Ventana centrada en cada cuadro. Los bordes usan el otro extremo del bucle.
    audio = np.pad(audio, ((_VENTANA // 2, _VENTANA // 2), (0, 0)), mode="wrap")
    ventana = np.hanning(_VENTANA)[:, None]
    magnitud = np.empty((cuadros, _VENTANA // 2 + 1))
    for i in range(cuadros):
        a = round((i + 0.5) * _HZ / fps)
        parcial = np.fft.rfft(audio[a:a + _VENTANA] * ventana, axis=0)
        magnitud[i] = np.sqrt(np.mean(np.abs(parcial) ** 2, axis=1))
    return magnitud


def _nivel(valores, minimo=1e-7):
    # Una o dos percusiones fuertes no deben apagar la animación del resto.
    escala = max(np.percentile(valores, 98), np.max(valores) * 0.20, minimo)
    return np.clip(valores / escala, 0, 1)


def _caida(valores, fps, segundos):
    """Ataque inmediato y extinción gradual, incluida la costura del bucle."""
    factor = np.exp(-1 / (fps * segundos))
    datos = np.tile(valores, 2)
    for i in range(1, len(datos)):
        datos[i] = max(datos[i], datos[i - 1] * factor)
    return datos[len(valores):]


def _rejilla(ataques, fps, bpm):
    """Buscar el tempo y el desfase de máxima coincidencia con los ataques."""
    t = np.arange(len(ataques)) / fps
    candidatos = np.linspace(bpm * 0.8, bpm * 1.2, 481)
    pesos = np.maximum(ataques - np.median(ataques), 0) ** 2
    espectro = np.exp(-2j * np.pi / 60 * np.outer(candidatos, t)) @ pesos
    fuerza = np.abs(espectro) / max(pesos.sum(), 1e-8)
    k = int(np.argmax(fuerza))
    # Las entradas sostenidas sin ataques regulares conservan el tempo de diseño.
    if fuerza[k] < 0.16 or np.count_nonzero(pesos) < 4:
        return t * bpm / 60
    # Si el tempo propuesto explica casi igual de bien los acentos y cierra
    # ciclos enteros, evitar una deriva de fase al repetir el video.
    centro = len(candidatos) // 2
    ciclos = len(ataques) * bpm / (60 * fps)
    if abs(ciclos - round(ciclos)) < 1e-6 and fuerza[centro] >= 0.9 * fuerza[k]:
        k = centro
    return t * candidatos[k] / 60 + np.angle(espectro[k]) / (2 * np.pi)


def _controles(magnitud, fps, bpm):
    frecuencias = np.fft.rfftfreq(_VENTANA, d=1 / _HZ)
    energia = np.linalg.norm(magnitud, axis=1)
    piso = np.max(energia) * 0.015
    envolventes = {"energia": _nivel(energia)}
    for nombre, inferior, superior in (("graves", 30, 200), ("medios", 200, 3000),
                                      ("agudos", 3000, 11500)):
        banda = magnitud[:, (frecuencias >= inferior) & (frecuencias < superior)]
        envolventes[nombre] = _nivel(np.linalg.norm(banda, axis=1), piso)

    # El flujo positivo detecta entradas y deja pasar las caídas sin disparar un golpe.
    flujo = np.maximum(magnitud - np.roll(magnitud, 1, axis=0), 0)
    ataques = _nivel(np.linalg.norm(flujo, axis=1), piso)
    rejilla = _rejilla(ataques, fps, bpm)
    fase = rejilla % 1
    distancia = np.minimum(fase, 1 - fase)
    controles = {k: _caida(v, fps, 0.10) for k, v in envolventes.items()}
    controles["golpe"] = _caida(ataques, fps, 0.075)
    controles["pulso"] = np.exp(-0.5 * (distancia / 0.105) ** 2) * controles["energia"]
    controles["fase"] = fase
    return [
        {**{k: float(v[i]) for k, v in controles.items()}, "beat": max(0, int(pos))}
        for i, pos in enumerate(rejilla)
    ]


def analizar(ruta_wav, fps=30, cuadros=600, bpm=120):
    """Devolver por cuadro envolventes [0, 1], fase [0, 1) y número de beat."""
    if not isinstance(cuadros, int) or cuadros < 1 or not 1 <= fps <= 240 or not 0 < bpm < 30 * fps:
        raise ValueError("Revisá la cantidad de cuadros, los fps y el tempo.")
    audio = _leer(ruta_wav, cuadros / fps)
    return _controles(_espectro(audio, fps, cuadros), fps, bpm)
