"""Contrato de cambios visuales de deportes. Sin voz, envíos ni exportaciones largas."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

try:
    r = import_module("agentes.historias-ia.reals.retoques")
except ModuleNotFoundError as e:
    if e.name != "agentes":
        raise
    r = import_module("reals.retoques")

BOX = (r.BOXEO, "v02")
BICI = (r.MTB, "v01")
PILOTO = (r.BOXEO, "v01")


def ajuste(que, valor, a=0, b=120000):
    return {"desde_ms": a, "hasta_ms": b, "aspecto": [{"objetivo": que, "valor": valor}]}


def editado(obra, base, *ajustes):
    return r._MontajeEditado(base, r._plan(*obra, ajustes))


def huella(motor, t):
    """Comparar todos los píxeles sin volcar megabytes si falla una prueba."""
    return sha256(motor.cuadro(t).tobytes()).hexdigest()


class Contrato(TestCase):
    def test_cortes_de_las_tres_ediciones(self):
        for obra, n, fin in ((PILOTO, 15, 41600), (BOX, 41, 120000), (BICI, 41, 120000)):
            cortes = r.cortes(*obra)
            self.assertEqual((len(cortes)-1, cortes[0], cortes[-1]), (n, 0, fin))
            self.assertEqual(cortes, sorted(set(cortes)))
        self.assertIn(6333, r.cortes(*PILOTO))  # contraplano dentro de una misma frase
        self.assertIn(37633, r.cortes(*BOX))   # entrada del inserto de la campana
        self.assertIn(38433, r.cortes(*BOX))
        self.assertIn(111466, r.cortes(*BICI)) # destello de la foto

    def test_catalogo_acotado(self):
        self.assertEqual(r.catalogo(*PILOTO), {})
        self.assertEqual(set(r.catalogo(*BOX)), {"nico.guantes", "dario.guantes", "ring.flechas"})
        self.assertEqual(set(r.catalogo(*BICI)), {"lia.casco", "lia.bicicleta"})
        r.catalogo(*BICI)["lia.casco"].append("inventado")
        with self.assertRaises(ValueError):
            r._plan(*BICI, [ajuste("lia.casco","inventado")])
        with self.assertRaises(ValueError):
            r._plan(*BOX, [ajuste("dario.guantes","verde",-20,1)])
        with self.assertRaises(ValueError):
            r.catalogo("ajeno", "v01")

    def test_ventana_y_cuadro_unico(self):
        plan = r._plan(*BOX, [ajuste("nico.guantes","verde",100,200),
                              ajuste("nico.guantes","original",134,135),
                              ajuste("lia.casco","rojo"), {"luz": 1.1}])
        self.assertEqual([p[:2] for p in plan], [(3,6),(4,5)])
        self.assertEqual(r._plan(*BOX,[ajuste("ring.flechas","ocultar",3,16)]),())

    def test_no_reemplazar_archivos_ni_procesar_otros_campos(self):
        modulo = import_module(".boxeo_v2.render", r.__package__)
        with patch.object(modulo,"exportar") as exportar:
            r.renderizar(*BOX,Path("sin_salida"),[ajuste("otro","azul"),{"camara": "medio"}])
            exportar.assert_not_called()
            with self.assertRaises(ValueError):
                r.renderizar(*BOX, r.RAIZ/"resultados"/r.BOXEO/"v02",[ajuste("nico.guantes","verde")])
            exportar.assert_not_called()


class Dibujo(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ring = r._montaje(*BOX)
        cls.mtb = r._montaje(*BICI)

    def test_guantes_separados_del_otro_boxeador(self):
        t = 20.
        limpio = huella(self.ring,t)
        otro = editado(BOX,self.ring,ajuste("dario.guantes","verde"))
        self.assertEqual(limpio,huella(otro,t))
        nico = editado(BOX,self.ring,ajuste("nico.guantes","verde"))
        self.assertNotEqual(limpio,huella(nico,t))
        self.assertNotEqual(huella(otro,22.),huella(self.ring,22.))

    def test_superposicion_y_restauracion(self):
        verde = ajuste("nico.guantes","verde",0,1500)
        cambio = editado(BOX,self.ring,verde,ajuste("nico.guantes","original",500,1300),
                         ajuste("nico.guantes","violeta",1000,1250))
        for t, estilo in ((.2,"verde"),(.5,None),(1.0,"violeta"),(1.4,"verde"),(1.5,None)):
            esperado = self.ring if estilo is None else editado(BOX,self.ring,ajuste("nico.guantes",estilo))
            self.assertEqual(huella(cambio,t),huella(esperado,t))
            self.assertIsNone(r.valor("nico.guantes"))

    def test_flechas_respetan_su_plano(self):
        oculto = editado(BOX,self.ring,ajuste("ring.flechas","ocultar"))
        self.assertEqual(huella(self.ring,56.),huella(oculto,56.))
        self.assertNotEqual(huella(self.ring,93.),huella(oculto,93.))

    def test_bicicleta_y_casco_son_independientes(self):
        bici = editado(BICI,self.mtb,ajuste("lia.bicicleta","violeta"))
        casco = editado(BICI,self.mtb,ajuste("lia.casco","verde"))
        original = huella(self.mtb,28.) # detalle sin la ciclista
        self.assertEqual(original,huella(casco,28.))
        self.assertNotEqual(original,huella(bici,28.))
        self.assertNotEqual(huella(self.mtb,36.),huella(casco,36.))
        self.assertNotEqual(huella(self.mtb,9.),huella(bici,9.))

    def test_foto_segun_equipo_y_sin_contaminar_la_cache(self):
        cambio = editado(BICI,self.mtb,ajuste("lia.casco","verde"),ajuste("lia.bicicleta","rosa"))
        foto = huella(self.mtb,118.)
        self.assertNotEqual(foto,huella(cambio,118.))
        self.assertEqual(foto,huella(self.mtb,118.))
        self.assertEqual(huella(self.mtb,21.),huella(cambio,21.))

    def test_el_contexto_se_limpia_ante_error(self):
        m = editado(BOX,self.ring,ajuste("nico.guantes","verde"))
        with patch.object(self.ring,"cuadro",side_effect=RuntimeError("control")):
            with self.assertRaises(RuntimeError):
                m.cuadro(0.)
        self.assertIsNone(r.valor("nico.guantes"))
