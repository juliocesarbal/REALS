"""Correlación entre guion, control de la copia, señales y dictamen de esa misma versión."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
lote = import_module("agentes.minecraft-ia.lote")
serie = import_module("agentes.minecraft-ia.reals.lotes.serie")
revision = import_module("agentes.minecraft-ia.reals.lotes.revision")


class Control(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.clave = "2027-01-01-serie-000001"
        nombre = "lote-"+self.clave+"-01"
        destino = self.base/"resultados"/nombre/"v02"
        self.control = c = self.base/"resultados"/"lotes"/self.clave
        self.copias = destino
        destino.mkdir(parents=True)
        archivos = []
        for archivo in ("revision.mp4", "telegram.mp4", "sin-musica.mp4"):
            # Marcadores de bytes, no son medios.
            cuerpo = ("marcador de prueba "+archivo).encode()
            (destino/archivo).write_bytes(cuerpo)
            archivos.append(dict(archivo=archivo, bytes=len(cuerpo), segundos=120, cuadros=3600,
                                 audio="prueba", sha256=sha256(cuerpo).hexdigest()))
        archivos[1]["sha256_master"] = archivos[0]["sha256"]
        movil = archivos[1]["sha256"]
        guardar = lote.guardar
        guardar(destino/"control"/"exportacion.json", archivos)
        guardar(destino/"control"/"produccion.json",
                dict(episodio=nombre, titulo="Ensayo", version=2, segundos=120,
                     archivo="telegram.mp4", sha256=movil))
        gancho = "¡Cuidado con las huellas!"
        guion = dict(titulo="Ensayo", fuentes={"historia":"prueba"}, gancho=gancho,
                     concepto={"mecanica":"rastro","retorno":5}, escenas=[{"accion":"correr"}]*8)
        lecciones = dict(historia={"prueba":"pregunta"}, puesta={"imagen":"composición"},
                         curiosidad={"palanca":"giro"})
        guardar(c/"ideas.json", [guion])
        guardar(c/"referencias.json", dict(fuentes=guion["fuentes"], lecciones=lecciones))
        guardar(c/"dictamen-1.json", dict(apto=True, guion=lote.ideas.huella(guion),
                                          **dict.fromkeys(lote.editorial.CRITERIOS, True)))
        escenas = [dict(activar=i in (1,5), impacto=1.5, mecanica="rastro", accion="correr")
                   for i in range(1,9)]
        escenas[0].update(gancho=gancho, fin_gancho=2.6)
        ruta = destino/"control"/"escenas.json"
        guardar(ruta, escenas)
        self.medicion = m = dict(episodio=nombre, gancho=gancho, senal_recorrida=True,
            fin_gancho=2.6, muestras_apertura=list(revision.APERTURA), fallas_continuas=[],
            gestos=[[1,"rastro","auto"], [5,"rastro","auto"]], prueba="pregunta",
            composicion="composición", promesa="giro", fotogramas_con_contraste_bajo=[],
            audio={"lufs":-15, "pico_db":-1.5})
        dictamen = dict(episodio=nombre, resultado="listo", ajustes=[],
                        indicio="Las pisadas brillan.", cambio="Las pisadas ahora conducen al aliado.",
                        observacion="La pista se distingue.", aprendizaje="Acercar la mano.")
        self.fila = {**dictamen, "apertura_verificada":True, "version":2, "sha256":movil}
        guardar(c/"revision.json", [self.fila])
        self.evidencia = dict(version_control=revision.VERSION_CONTROL, huellas=[movil],
             series={nombre:dict(version=2, control=serie.biblioteca.huella(ruta),gancho=gancho)},
             mediciones=[m], respuesta={"revisiones":[dictamen]})
        guardar(c/"evaluacion-ajustes.json", self.evidencia)

    def revisar(self):
        return serie.verificar(self.base, self.clave, self.fila)

    def test_aprueba_solo_los_bytes_y_la_version_revisados(self):
        self.assertEqual(self.revisar()[2], self.fila["sha256"])
        archivo = self.copias/"telegram.mp4"
        archivo.write_bytes(b"x" * archivo.stat().st_size)
        with self.assertRaisesRegex(ValueError, "copias"):
            self.revisar()

    def test_mezcla_unica_de_elevenlabs_hasta_la_revision_de_entrega(self):
        destino = self.copias
        exportacion = destino/"control"/"exportacion.json"
        dos = lote.ideas.leer(exportacion)[:2]
        (destino/"sin-musica.mp4").unlink()
        lote.guardar(exportacion, dos)
        with self.assertRaisesRegex(ValueError, "modalidad"):
            self.revisar()
        pista = "elevenlabs-nubes"
        musica = self.base/"recursos"/"privados"/"musica"/(pista+".wav")
        sha = sha256(b"prueba").hexdigest()
        lote.guardar(musica.with_suffix(".json"), dict(proveedor="elevenlabs", origen="generada",
                                                       archivo=musica.name, sha256=sha))
        musica.write_bytes(b"prueba")
        (destino/"musica.wav").write_bytes(b"prueba")
        lote.guardar(destino/"control"/"fondo.json", dict(biblioteca=pista, sha256_origen=sha,
                                                         sha256_corte=sha))
        registro = destino/"control"/"produccion.json"
        lote.guardar(registro, dict(lote.ideas.leer(registro), pista=pista, musica_original=True))
        lote.guardar(exportacion, [dict(r, musica_original=True) for r in dos])
        self.assertEqual(self.revisar()[2], self.fila["sha256"])
        (destino/"musica.wav").write_bytes(b"cambio")
        with self.assertRaisesRegex(ValueError, "corte"):
            self.revisar()

    def test_debe_explicar_que_se_ve_antes_de_un_segundo_y_que_cambia(self):
        del self.evidencia["respuesta"]["revisiones"][0]["indicio"]
        lote.guardar(self.control/"evaluacion-ajustes.json", self.evidencia)
        with self.assertRaisesRegex(ValueError, "evidencia"):
            self.revisar()

    def test_no_alcanza_con_que_el_revisor_haya_dicho_listo(self):
        for clave, valor in (("senal_recorrida", False), ("gestos", []), ("prueba", "otra"),
                             ("muestras_apertura", [0]), ("fallas_continuas", ["imagen congelada"]),
                             ("audio", {"lufs":-12, "pico_db":0})):
            with self.subTest(clave=clave):
                lote.guardar(self.control/"evaluacion-ajustes.json",
                             {**self.evidencia, "mediciones":[{**self.medicion, clave:valor}]})
                with self.assertRaises(ValueError):
                    self.revisar()

    def test_cambio_de_guion_tras_la_aprobacion(self):
        ruta = self.control/"ideas.json"
        g, = lote.ideas.leer(ruta)
        lote.guardar(ruta, [{**g, "regla":"otro relato"}])
        with self.assertRaisesRegex(ValueError, "guion"):
            self.revisar()
