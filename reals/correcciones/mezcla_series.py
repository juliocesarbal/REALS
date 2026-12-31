"""Ediciones locales de volumen y subtítulos de las series.

Las ganancias son absolutas sobre cada pista original antes de la compresión.
Original conserva 0 dB, suave resta 3 dB, bajo resta 9 dB y alto suma 4 dB.
Silencio anula solo el fondo o los efectos de una película narrada.
"""
from __future__ import annotations

import math
from pathlib import Path
import re
import wave


_DB = {"original": 0, "suave": -3, "bajo": -9, "alto": 4}
_RGB = {
    "amarillo": "FFDD35", "azul": "448BFF", "verde": "56EF82", "blanco": "FFFFFF",
    "rojo": "FF4949", "rosa": "FF80BA", "naranja": "FF942E", "turquesa": "30EAE0",
    "violeta": "B781FF",
}
_POSICION = {"arriba": 220, "abajo": 1030, "centro": 640}
_ESCALA = {"grande": 1.22, "chico": .78}
_FPS = 30


def catalogo(instrumental: bool) -> dict:
    """El asistente puede consultar las opciones sin cargar el motor de audio."""
    if instrumental:
        return {"musica.volumen": list(_DB)}
    return {
        "musica.volumen": [*_DB, "silencio"],
        "voz.volumen": list(_DB),
        "efectos.volumen": [*_DB, "silencio"],
        "subtitulos.color": ["original", *_RGB],
        "subtitulos.tamano": ["original", *_ESCALA],
        "subtitulos.posicion": ["original", *_POSICION],
        "subtitulos.visibilidad": ["original", "ocultos"],
    }


def _intervalos(ajustes, instrumental, n, hz):
    """Conservar el orden del historial y pasar sus límites a muestras exactas."""
    opciones = catalogo(instrumental)
    sonido, texto = [], []
    for ajuste in ajustes:
        for cambio in ajuste.get("aspecto", []):
            objetivo = cambio["objetivo"]
            if objetivo not in opciones:
                continue
            valor = cambio["valor"]
            if valor not in opciones[objetivo]:
                raise ValueError(f"Valor no admitido para {objetivo}.")
            a, b = ajuste["desde_ms"], ajuste["hasta_ms"]
            if (type(a) is not int or type(b) is not int or
                    not 0 <= a < b <= math.ceil(n * 1000 / hz)):
                raise ValueError("Intervalo fuera del montaje.")
            if b == a + 1:
                cuadro = a * _FPS // 1000
                i, j = cuadro * hz // _FPS, (cuadro + 1) * hz // _FPS
            else:
                i, j = a * hz // 1000, b * hz // 1000
            pista, parametro = objetivo.split(".")
            if pista == "subtitulos":
                texto.append((_centesimas(i, hz), _centesimas(min(j, n), hz), parametro, valor))
            else:
                sonido.append((i, min(j, n), pista, valor))
    return sonido, texto


def _centesimas(muestra, hz):
    """ASS usa centésimas. Cada borde debe incluir exactamente los cuadros pedidos."""
    if muestra * 100 % hz == 0:
        return muestra * 100 // hz
    siguiente = (muestra * _FPS + hz - 1) // hz
    return siguiente * 100 // _FPS


def _tramos(desde, hasta, cambios):
    """Resuelve cada parámetro por separado y une segmentos de igual estado."""
    activos = [(i, j, k, v) for i, j, k, v in cambios if i < hasta and j > desde]
    bordes = sorted({desde, hasta, *(p for i, j, *_ in activos for p in (i, j)
                                    if desde < p < hasta)})
    inicio, anterior = desde, None
    for a in bordes[:-1]:
        estado = {k: v for i, j, k, v in activos if i <= a < j}
        estado = {k: v for k, v in estado.items() if v != "original"}
        if anterior is not None and estado != anterior:
            yield inicio, a, anterior
            inicio = a
        anterior = estado
    if anterior is not None:
        yield inicio, hasta, anterior


def _estilo(linea, estado, ancho):
    # Se conserva el color original por locutor y el reencuadre de cada frase.
    if "color" in estado:
        rgb = _RGB[estado["color"]]
        bgr = rgb[4:] + rgb[2:4] + rgb[:2]
        linea = re.sub(r"(?<=\\c&H)[0-9A-Fa-f]{6}(?=&)", bgr, linea, count=1)
    if "posicion" in estado:
        y = _POSICION[estado["posicion"]]
        linea = re.sub(r"\\pos\(350,\d+\)", lambda _: rf"\pos(350,{y})", linea, count=1)
    if "tamano" in estado:
        visible = re.sub(r"\{[^}]*\}", "", linea)

        def fuente(m):
            tam = max(1, min(94, round(int(m[1]) * _ESCALA[estado["tamano"]])))
            # El ancho disponible de cada serie ya contempla su fuente y márgenes.
            # Un grupo largo puede crecer en altura sin desbordar lateralmente.
            escala = min(100, int(100 * ancho / (tam * max(1, len(visible)))))
            return rf"\fs{tam}" + (rf"\fscx{escala}" if escala < 100 else "")

        linea = re.sub(r"\\fs(\d+)", fuente, linea, count=1)
    return linea


def _cs(marca):
    h, m, s = marca.split(":")
    return int(h)*360000 + int(m)*6000 + int(s.replace(".", ""))


def _subtitulos(datos, cfg, cambios):
    from .. import montaje

    montaje.validar(datos, [p["text"] for p in datos["palabras"]])
    original = montaje.subtitulos(datos, cfg)
    if not cambios:
        return original
    salida = []
    for linea in original.splitlines():
        if not linea.startswith("Dialogue: "):
            salida.append(linea)
            continue
        campos = linea.split(",", 9)
        desde, hasta = map(_cs, campos[1:3])
        for a, b, estado in _tramos(desde, hasta, cambios):
            if estado.get("visibilidad") == "ocultos":
                continue
            nuevo = campos.copy()
            nuevo[1:3] = [montaje.marca(a / 100), montaje.marca(b / 100)]
            nuevo[9] = _estilo(campos[9], estado, cfg["ancho"])
            salida.append(",".join(nuevo))
    return "\n".join(salida) + "\n"


def _pista(ruta, canales, n):
    """Leer WAV locales. Acepta efectos en silencio sin normalizarlos."""
    import numpy as np
    from .. import montaje

    with wave.open(str(ruta), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (montaje.HZ, canales, 2):
            if w.getnframes() != n:
                raise ValueError("La duración de la pista no coincide con el montaje.")
            audio = np.frombuffer(w.readframes(n), "<i2").reshape(-1, canales).astype("f4") / 32768
        else:
            audio = montaje.pcm(ruta, canales).copy()
    if len(audio) != n:
        raise ValueError("La duración de la pista no coincide con el montaje.")
    return audio


def _ganancias(pistas, cambios, n):
    for a, b, estado in _tramos(0, n, cambios):
        for pista, nivel in estado.items():
            pistas[pista][a:b] *= 0 if nivel == "silencio" else 10**(_DB[nivel] / 20)


def _instrumental(destino, cambios, n):
    import numpy as np
    from .. import montaje

    musica = _pista(destino / "musica.wav", 2, n)
    _ganancias({"musica": musica}, cambios, n)
    # Rodilla suave solo en los picos que se amplificaron. Dejar las muestras
    # ajenas a la edición intactas incluso si se acercan a escala completa.
    for a, b, estado in _tramos(0, n, cambios):
        if estado.get("musica") == "alto":
            tramo = musica[a:b]
            nivel = np.abs(tramo)
            pico = nivel > .81
            tramo[pico] = np.sign(tramo[pico]) * (.81 + .16 * np.tanh((nivel[pico] - .81) / .16))
    pcm = np.rint(musica * 32768).clip(-32768, 32767).astype("<i2")
    if not np.any(pcm):
        raise ValueError("La pista instrumental no puede quedar en silencio.")
    with wave.open(str(destino / "mezcla.wav"), "wb") as w:
        w.setparams((2, 2, montaje.HZ, n, "NONE", "NONE"))
        w.writeframes(pcm.tobytes())


def _narrado(destino, datos, cfg, cambios, n):
    import numpy as np
    from .. import montaje

    hz = montaje.HZ
    voz = _pista(destino / "voz.wav", 1, n)
    efectos = _pista(destino / "efectos.wav", 2, n)
    musica = _pista(destino / "musica.wav", 2, n)
    # El nivel de referencia y la detección de pausas son los de montaje.mezclar
    # antes de la edición. Un cambio puntual no debe alterar ningún otro tramo.
    paso = hz // 50
    bloques = np.pad(voz[:, 0], (0, (-n) % paso)).reshape(-1, paso)
    rms = np.sqrt(np.mean(bloques**2, axis=1))
    habla = np.convolve((rms > .009).astype(float), np.ones(13), mode="same").clip(0, 1)
    nivel = np.convolve(habla, np.ones(17)/17, mode="same")
    envolvente = np.interp(np.arange(n), np.arange(len(nivel))*paso, 1.45 - .45*nivel)
    envolvente[:480] *= np.linspace(0, 1, min(n, 480))
    envolvente[-hz:] *= np.linspace(1, 0, min(n, hz))
    if "curva_db" in cfg:
        envolvente *= montaje.automatizar(cfg["curva_db"], datos["duracion"])
    if "ambiente_db" in cfg:
        efectos = efectos * montaje.automatizar(cfg["ambiente_db"], datos["duracion"])[:, None]
    energia = np.sqrt(np.mean(musica**2))
    if energia:
        musica *= 10**(cfg["fondo_db"] / 20) / energia
    _ganancias({"voz": voz, "musica": musica, "efectos": efectos}, cambios, n)
    base = voz + efectos * cfg["efectos"]
    sin_fondo = .86 * np.tanh(base * (1.26 / .86))
    montaje.guardar(destino / "base.wav", sin_fondo)
    final = base + musica * envolvente[:, None]
    final *= 1.26 / .86
    np.tanh(final, out=final)
    final *= .86
    # El fondo usa una curva de doble precisión. En silencio conservar hasta
    # el último bit de la base, aunque las dos pistas redondeen distinto.
    for a, b, estado in _tramos(0, n, cambios):
        if estado.get("musica") == "silencio":
            final[a:b] = np.rint(sin_fondo[a:b] * 32767) / 32767
    montaje.guardar(destino / "mezcla.wav", final)


def aplicar(destino: Path, origen: Path, datos: dict, cfg: dict, ajustes: list,
            instrumental: bool) -> None:
    """Reconstruye la mezcla desde las pistas limpias de la carpeta nueva."""
    from .. import montaje

    if destino.resolve() == origen.resolve() or (destino / "revision.mp4").exists():
        raise FileExistsError("La corrección necesita una versión nueva.")
    salidas = ("mezcla.wav",) if instrumental else ("mezcla.wav", "base.wav", "subtitulos.ass")
    for nombre in salidas:
        archivo = destino / nombre
        if archivo.is_symlink() or (archivo.exists() and archivo.stat().st_nlink > 1):
            raise ValueError("La mezcla necesita archivos independientes de la versión anterior.")
    n = montaje.muestras(datos["duracion"])
    if n <= 0:
        raise ValueError("Duración de montaje inválida.")
    sonido, texto = _intervalos(ajustes, instrumental, n, montaje.HZ)
    if instrumental:
        _instrumental(destino, sonido, n)
    else:
        ass = _subtitulos(datos, cfg, texto)
        _narrado(destino, datos, cfg, sonido, n)
        (destino / "subtitulos.ass").write_text(ass, encoding="utf-8-sig")
