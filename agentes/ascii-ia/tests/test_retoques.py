"""Pruebas offline del catálogo y de la composición nativa."""

from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from PIL import ImageChops

r = import_module('agentes.ascii-ia.reals.retoques' if find_spec('agentes') else 'reals.retoques')

TREN = 'el-tren-de-la-lluvia'
FLOR = 'flor-de-senal'
RITMO = dict(beat=5, graves=.42, medios=.5, agudos=.6, pulso=.7, golpe=.51)


def ajuste(a, b, objetivo, valor):
    return {'desde_ms': a, 'hasta_ms': b,
            'aspecto': [{'objetivo': objetivo, 'valor': valor}]}


def distinto(a, b):
    return ImageChops.difference(a,b).getbbox() is not None


class Retoques(unittest.TestCase):
    def test_cortes_de_ambas_ediciones(self):
        self.assertEqual(r.cortes(FLOR, 'v01'),
                         [0,4000,6000,10000,14000,16000,18000,20000])
        ms = r.cortes(TREN, 'v01')
        self.assertEqual(len(ms), 37)
        self.assertEqual(ms[23:26], [76866,79866,83866])
        self.assertEqual((ms[0], ms[-1]), (0,120000))
        self.assertEqual(ms, sorted(set(ms)))
        self.assertNotIn('pez.color',r.catalogo(FLOR,'v01'))
        self.assertIn('codigo.lluvia',r.catalogo(TREN,'v01'))
        with self.assertRaises(ValueError):
            r.cortes(TREN, 'v09')

    def test_superposicion_y_restauracion_local(self):
        cambios = r._compilar(TREN, 'v01', [
            ajuste(0,300,'codigo.lluvia','intensa'),
            ajuste(33,134,'codigo.lluvia','suave'),
            ajuste(0,134,'pez.color','menta'),
            ajuste(67,68,'codigo.lluvia','original'),
            ajuste(0,300,'otra.linea','cualquiera'),
        ])
        self.assertEqual(cambios[0], {'codigo.lluvia':'intensa','pez.color':'menta'})
        self.assertEqual(cambios[1], {'codigo.lluvia':'suave','pez.color':'menta'})
        self.assertEqual(cambios[2], {'pez.color':'menta'})
        self.assertEqual(cambios[4], {'codigo.lluvia':'suave','pez.color':'menta'})
        self.assertEqual(cambios[5], {'codigo.lluvia':'intensa'})
        self.assertEqual(cambios[9], {})

    def test_un_milisegundo_es_un_cuadro(self):
        cambios = r._compilar(FLOR, 'v01', [ajuste(n,n+1,'ascii.color','blanco')
                                          for n in (33,67,19999)])
        self.assertEqual([i for i,x in enumerate(cambios) if x],[0,2,599])
        cambio = r._compilar(TREN,'v01',[ajuste(76866,79866,'codigo.consola','oculta')])
        self.assertEqual([i for i,x in enumerate(cambio) if x],list(range(2306,2396)))

    def test_sin_cambios_no_codifica_ni_abre_audio(self):
        with TemporaryDirectory() as tmp, patch.object(r, '_ritmos') as analizar:
            dest = Path(tmp)/'muestra'
            resultado = r.renderizar(FLOR,'v01', dest, [
                ajuste(0,20,'pez.color','azul'), {'desde_ms':0,'hasta_ms':100,'zoom':1.1}])
            self.assertIsNone(resultado)
            analizar.assert_not_called()
            self.assertFalse(dest.exists())

    def test_proteccion_de_originales_y_valores(self):
        with self.assertRaises(ValueError):
            r._compilar(TREN,'v01',[ajuste(0,9000,'pez.color','???')])
        with self.assertRaises(ValueError):
            r._compilar(FLOR,'v01',[ajuste(-1,950,'ascii.color','azul')])
        peticion = [ajuste(1,2,'codigo.consola','oculta')]
        with self.assertRaises(ValueError):
            r.renderizar(TREN, 'v01', r.tren.BASE/'v01'/'sub', peticion)
        with TemporaryDirectory() as tmp:
            mp4 = Path(tmp)/'imagen.mp4'
            mp4.write_bytes(b'prueba')
            with self.assertRaises(FileExistsError):
                r.renderizar(FLOR, 'v01', mp4.parent, peticion)
            self.assertEqual(mp4.read_bytes(), b'prueba')

    def test_pez_sin_cambiar_el_resto_de_la_escena(self):
        i = 630
        base = r.tren.cuadro(i, RITMO)
        alternativa = r._pintar(i,RITMO,episodio=TREN,cambios={i:{'pez.color':'azul'}})
        self.assertTrue(distinto(base,alternativa))
        for marco in ((0,0,720,110),(0,990,720,1280)):
            self.assertFalse(distinto(base.crop(marco),alternativa.crop(marco)))
        self.assertFalse(distinto(base,r._pintar(i,RITMO,episodio=TREN,cambios={i:{}})))

    def test_lluvia_y_tinta_conservan_el_editor(self):
        i = 217
        base = r.tren.cuadro(i,RITMO)
        for clave, valor in [('codigo.lluvia','intensa'), ('codigo.lluvia','oculta'),
                             ('codigo.lluvia','suave'),('ascii.color','violeta')]:
            with self.subTest(valor=valor):
                otro = r._pintar(i,RITMO,episodio=TREN,cambios={i:{clave:valor}})
                self.assertTrue(distinto(base,otro))
                self.assertLessEqual(ImageChops.difference(base,otro).getbbox()[3],990)

    def test_ocultar_consola_conserva_el_encuadre(self):
        for episodio, modulo, h in ((TREN,r.tren,990),(FLOR,r.flor,850)):
            i = 201
            base = modulo.cuadro(i,RITMO).crop((0,0,720,h))
            otro = r._pintar(i,RITMO,episodio=episodio,
                             cambios={i:{'codigo.consola':'oculta'}})
            y = (1280-h)//2
            self.assertEqual(otro.size, (720,1280))
            self.assertFalse(distinto(base,otro.crop((0,y,720,y+h))))


if __name__ == '__main__':
    unittest.main()
