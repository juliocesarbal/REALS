"""Ajustes nativos de imagen para las dos producciones ASCII entregadas."""

from functools import partial
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageOps

from . import motor as flor
from .apertura import motor as tren
from .apertura.montaje import rotulos, secuencia
from .apertura.pez import CLASICA, pez

_FLOR = 'flor-de-senal'
_TREN = 'el-tren-de-la-lluvia'
# Cuadros medidos de las ediciones entregadas. Permiten consultar la línea de
# tiempo sin abrir audio ni reconstruirla a partir de las marcas nominales.
_CUADROS = {
    (_FLOR, 'v01'): (0, 120, 180, 300, 420, 480, 540, 600),
    (_TREN, 'v01'): (
        0, 90, 165, 240, 360, 510, 600, 720, 840, 930, 1020, 1080,
        1200, 1290, 1380, 1470, 1560, 1680, 1800, 1920, 2010, 2100, 2220, 2306,
        2396, 2516, 2610, 2701, 2821, 2908, 3001, 3118, 3240, 3360, 3420, 3480,
        3600,
    ),
}
_TINTAS = {
    'menta': (98, 255, 193), 'ambar': (255, 178, 67), 'rosa': (255, 114, 180),
    'blanco': (255, 255, 255), 'violeta': (199, 142, 255), 'azul': (88, 188, 255),
}
# Cuerpo, aletas, manchas, vientre, luces, estela.
_PECES = {
    'original': CLASICA,
    'menta': ((89,255,209),(22,191,179),(23,120,168),(111,216,182),(219,255,239),(89,151,255)),
    'rosa': ((255,125,185),(248,61,128),(183,43,127),(255,177,202),(255,235,211),(247,137,255)),
    'blanco': ((235,245,255),(153,195,228),(89,110,174),(186,212,255),(255,255,255),(129,218,255)),
    'violeta': ((186,153,255),(136,86,229),(106,48,151),(211,160,248),(255,224,255),(255,116,215)),
    'azul': ((80,180,255),(62,108,231),(45,67,148),(66,210,255),(206,247,255),(73,240,208)),
}


def cortes(episodio, edicion):
    cuadros = _CUADROS.get((episodio, edicion))
    if cuadros is None:
        raise ValueError('Edición ASCII desconocida.')
    return [i * 1000 // tren.FPS for i in cuadros]


def catalogo(episodio, edicion):
    cortes(episodio, edicion)
    opciones = {
        'ascii.color': ['original', *_TINTAS],
        'codigo.consola': ['original', 'oculta'],
    }
    if episodio == _TREN:
        opciones['codigo.lluvia'] = ['original', 'suave', 'intensa', 'oculta']
        opciones['pez.color'] = list(_PECES)
    return opciones


def _compilar(episodio, edicion, ajustes):
    """Resuelve la última instrucción por objetivo sin acumular estado entre cuadros."""
    opciones = catalogo(episodio, edicion)
    total = _CUADROS[episodio, edicion][-1]
    limites = total * 1000 // tren.FPS
    por_cuadro = [{} for _ in range(total)]
    propio = False
    for ajuste in ajustes:
        cambios = {}
        for item in ajuste.get('aspecto', ()):
            objetivo = item['objetivo']
            if objetivo not in opciones:
                continue
            if item['valor'] not in opciones[objetivo]:
                raise ValueError(f'Valor fuera de catálogo para {objetivo}.')
            cambios[objetivo] = item['valor']
        if not cambios:
            continue
        desde, hasta = ajuste['desde_ms'], ajuste['hasta_ms']
        if type(desde) is not int or type(hasta) is not int or not 0 <= desde < hasta <= limites:
            raise ValueError('Tramo fuera de la duración de la edición ASCII.')
        if hasta == desde + 1:
            primero = desde * tren.FPS // 1000
            fin = primero + 1
        else:
            primero = (desde * tren.FPS + 999) // 1000
            fin = (hasta * tren.FPS + 999) // 1000
        for i in range(primero, fin):
            propio = True
            for objetivo, valor in cambios.items():
                if valor == 'original':
                    por_cuadro[i].pop(objetivo, None)
                else:
                    por_cuadro[i][objetivo] = valor
    return por_cuadro if propio else None


def _sin_consola(arte):
    """Centrar la ilustración completa y prolongar su luz en ambas franjas."""
    margen = (1280 - arte.height) // 2
    base = Image.new('RGB', (720, 1280))
    base.paste(arte, (0, margen))
    curva = Image.linear_gradient('L').resize((720, margen)).point(lambda v: round(v*.57))
    for superior in (True, False):
        inicio = 0 if superior else arte.height-margen
        franja = arte.crop((0, inicio, 720, inicio+margen))
        halo = ImageOps.flip(franja).filter(ImageFilter.GaussianBlur(24))
        base.paste(halo, (0, 0 if superior else 1280-margen),
                   curva if superior else ImageOps.flip(curva))
    return base


def _pintar(i, datos, *, episodio, cambios):
    estado = cambios[i]
    if not estado:
        return (flor if episodio == _FLOR else tren).cuadro(i, datos)
    reloj = i / tren.FPS
    t = datos.get('tiempo', reloj)
    if episodio == _FLOR:
        arte, cuenta = flor.componer(flor.escena(t, datos), t, datos['agudos'])
    else:
        luz = .4*datos['graves'] + .3*(datos['pulso'] + datos['golpe'])
        paleta = _PECES[estado.get('pez.color', 'original')]
        plano, toma, fuerza = secuencia(t, luz, pez=partial(pez, paleta=paleta))
        arte, cuenta = tren.caracteres(toma, luz)
    if 'ascii.color' in estado:
        # La tinta de la escena cambia antes de agregar el código y los títulos.
        r, g, b = arte.split()
        pico = ImageChops.lighter(r, ImageChops.lighter(g, b))
        tono = Image.blend(arte.convert('L'), pico, .46)
        arte = ImageOps.colorize(tono, (1, 2, 5), _TINTAS[estado['ascii.color']])
    if episodio == _TREN:
        gotas = estado.get('codigo.lluvia', 'original')
        nivel = {'original': fuerza, 'suave': fuerza*.35, 'intensa': 1., 'oculta': 0.}
        arte = tren.lluvia(arte, reloj, datos, nivel[gotas])
        if gotas == 'intensa':
            arte = tren.lluvia(arte, reloj+1.3, datos, .52)
        rotulos(arte, t, luz)
    if estado.get('codigo.consola') == 'oculta':
        return _sin_consola(arte)
    pie = (flor.panel(t, datos, cuenta) if episodio == _FLOR
           else tren.terminal(reloj, datos, cuenta, plano))
    imagen = Image.new('RGB', (720, 1280))
    imagen.paste(arte)
    imagen.paste(pie, (0, arte.height))
    return imagen


def _ritmos(episodio, edicion):
    fuente = (flor.SALIDA if episodio == _FLOR else tren.BASE) / edicion / 'musica.wav'
    if episodio == _FLOR:
        return flor.analizar(fuente, fps=flor.FPS, cuadros=flor.TOTAL)
    datos, medidos = tren.sincronizar(tren.analizar(fuente))
    if tuple(medidos) != _CUADROS[episodio, edicion]:
        raise ValueError('La música de origen ya no coincide con el montaje del tren.')
    return datos


def renderizar(episodio, edicion, destino: Path, ajustes: list):
    """Generar solo imagen. La capa de edición compartida controla audio y entrega."""
    cambios = _compilar(episodio, edicion, ajustes)
    if cambios is None:
        return None
    destino = Path(destino).resolve()
    for base in (flor.SALIDA, tren.BASE):
        if destino.is_relative_to((base/'v01').resolve()):
            raise ValueError('Las ediciones entregadas se conservan intactas.')
    salida = destino / 'imagen.mp4'
    if salida.exists():
        raise FileExistsError('La carpeta ya contiene una imagen de revisión.')
    datos = _ritmos(episodio, edicion)
    destino.mkdir(parents=True, exist_ok=True)
    pintar = partial(_pintar, episodio=episodio, cambios=cambios)
    return tren.codificar_imagen(destino, datos, 2, pintar=pintar)
