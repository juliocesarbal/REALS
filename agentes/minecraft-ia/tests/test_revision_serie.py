"""Pruebas de la revisión editorial con informes y mediciones sintéticos."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
revision = import_module("agentes.minecraft-ia.reals.lotes.revision")


def escenas(*, serie=True, traspaso=False):
    lista = [dict(inicio=i*15, fin=(i+1)*15, impacto=i*15+5,
                  lugar="aldea", accion="mirar", entrada="nara", objeto="nara")
             for i in range(8)]
    if serie:
        lista[0]["gancho"] = "La luz se apaga al abrir la mano."
    if traspaso:
        lista[3].update(accion="entregar", objeto="companero")
    return lista


def fila(resultado="listo", **extra):
    return dict(episodio="capitulo", resultado=resultado,
                observacion="Se distingue la mano.", aprendizaje="Mostrar el gesto.",
                ajustes=[dict(escena=1, plano="detalle")] if resultado == "ajustar" else [],
                **extra)


def medicion(**extra):
    return dict(episodio="capitulo", gancho=escenas()[0]["gancho"],
                audio=dict(lufs=-15, pico_db=-2), fotogramas_con_contraste_bajo=[], **extra)


class RevisionSerie(unittest.TestCase):
    def test_hoja_incluye_apertura_traspaso_y_final_segun_corresponda(self):
        normales, extra = revision.muestras(escenas(traspaso=True))
        self.assertEqual(len(normales), 8)
        self.assertEqual([t for t, _ in extra[:4]], [0, .8, 1.8, 2.8])
        self.assertEqual([etiqueta for _, etiqueta in extra[-2:]], ["4 · Antes", "4 · Después"])
        self.assertLess(extra[-2][0], 50)
        self.assertGreater(extra[-1][0], 50)
        self.assertEqual(revision.muestras(escenas())[1][-1], (119.96, "Final"))
        self.assertEqual(revision.muestras(escenas(serie=False, traspaso=True))[1], [])

    def test_detecta_fallas_en_video_y_audio_sin_rechazar_una_pausa(self):
        fallo = "[blackdetect] black_start:1.1 black_end:1.8\n"
        fallo += "[freezedetect] lavfi.freezedetect.freeze_start: 38.5\n"
        fallo += "[silencedetect] silence_start: 10.3\n[silencedetect] silence_end: 17.6\n"
        self.assertEqual(len(revision.fallas_continuas(fallo, 120)), 3)
        self.assertEqual(revision.fallas_continuas("silence_start: 22\nsilence_end: 25", 120), [])
        self.assertTrue(revision.fallas_continuas("silence_start: 0\nsilence_end: 2.9", 120))
        self.assertTrue(revision.fallas_continuas("silence_start: 112", 120))
        self.assertEqual(revision.fallas_continuas("silence_start: 116", 120), [])

    def test_analiza_las_dos_pistas_sin_crear_un_archivo(self):
        terminado = subprocess.CompletedProcess([], 0, b"", b"lavfi.freezedetect.freeze_start: 5")
        with patch.object(revision.subprocess, "run", return_value=terminado) as ejecutar:
            self.assertTrue(revision.comprobar_senal(Path("copia-movil.mp4"), 120))
        args = ejecutar.call_args.args[0]
        for valor in ("copia-movil.mp4", "0:v:0", "0:a:0", "null"):
            self.assertIn(valor, args)
        self.assertIn("blackdetect", args[args.index("-vf")+1])

    def test_modelo_no_puede_aprobar_una_falla_o_un_control_incompleto(self):
        for control in (medicion(senal_recorrida=True, fallas_continuas=["Falla de audio."]),
                        medicion(senal_recorrida=False, fallas_continuas=[]),
                        medicion(senal_recorrida=True, fallas_continuas=[], fin_gancho=3.1)):
            with self.subTest(control=control):
                datos = {"revisiones": [fila(apertura_verificada=True)]}
                resultado = revision.aplicar_controles(
                    revision.verificar(datos, [{"episodio":"capitulo"}]), [control],
                )["capitulo"]
                self.assertEqual(resultado["resultado"], "revisar")
                self.assertIs(resultado["apertura_verificada"], False)

    def test_cache_antigua_no_da_por_comprobada_la_apertura(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            bytes_video = b"datos sinteticos sin contenedor multimedia"
            huella = sha256(bytes_video).hexdigest()
            registro = dict(episodio="capitulo", version=1, archivo="copia.bin", sha256=huella)
            carpeta = revision.carpeta_video(base, registro)
            (carpeta/"control").mkdir(parents=True)
            (carpeta/"copia.bin").write_bytes(bytes_video)
            revision.produccion.guardar(carpeta/"control"/"escenas.json", escenas())
            cache = base/"evaluacion-original.json"
            respuesta = {"revisiones": [fila()]}
            revision.produccion.guardar(cache, {"huellas":[huella], "respuesta":respuesta,
                                                "modelo":"prueba", "uso":[]})
            control = medicion(senal_recorrida=True, fallas_continuas=[],
                               muestras_apertura=list(revision.APERTURA))
            with patch.object(revision, "hoja", return_value=[control]) as hoja, \
                 patch.object(revision.ideas, "consultar", return_value=(respuesta, [])) as consultar:
                resultado = revision.evaluar(base, base, [registro], "prueba", "original")
                self.assertIs(resultado["capitulo"]["apertura_verificada"], True)
                revision.evaluar(base, base, [registro], "prueba", "original")
                hoja.assert_called_once()
                consultar.assert_called_once()
                self.assertIn("manos ocultas", consultar.call_args.args[0])
                guardado = revision.ideas.leer(cache)
                del guardado["mediciones"][0]["senal_recorrida"]
                revision.produccion.guardar(cache, guardado)
                revision.evaluar(base, base, [registro], "prueba", "original")
                self.assertEqual(consultar.call_count, 2)

    def test_si_el_segundo_dictamen_pide_otro_ajuste_queda_bloqueado(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            editable = base/"produccion"/"capitulo"
            editable.mkdir(parents=True)
            revision.produccion.guardar(editable/"episodio.json", {})
            original = dict(episodio="capitulo", titulo="Prueba", version=1, sha256="original",
                            pista="prueba")
            segunda = {**original, "version":2, "sha256":"nueva"}
            dictamen = fila("ajustar", apertura_verificada=False)
            with patch.object(revision, "preparar_audio", return_value=[original]), \
                 patch.object(revision, "evaluar",
                              side_effect=[{"capitulo":dictamen}, {"capitulo":dictamen}]), \
                 patch.object(revision.produccion, "producir", return_value=segunda) as producir:
                resultado, = revision.revisar(base, base, [original], "prueba")
            producir.assert_called_once()
            self.assertEqual((resultado["version"], resultado["sha256"]), (2, "nueva"))
            self.assertEqual((resultado["resultado"], resultado["ajustes"]), ("revisar", []))
            self.assertIs(resultado["apertura_verificada"], False)


if __name__ == "__main__":
    unittest.main()
