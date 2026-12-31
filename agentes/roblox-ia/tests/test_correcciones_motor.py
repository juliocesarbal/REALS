"""Orquestación local sin abrir el MCP, generar medios ni contactar al bot."""
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from reals import edicion
from reals.reencuadre import escena
from reals.revision import exportacion


class Edicion(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(edicion, "RAIZ", self.raiz))
        self.pasos = Mock()
        for modulo, nombre in [(edicion, "comprobar_recursos"), (edicion.interpretacion, "aplicar"),
                               (edicion.reencuadre, "renderizar"), (edicion.revision, "exportar")]:
            self.pasos.attach_mock(self.enterContext(patch.object(modulo, nombre, spec_set=True)), nombre)

    def preparar(self, v, voz=True):
        version = v.version + 1
        self.destino = self.raiz / "resultados" / v.episodio / f"v{version:02}"
        self.destino.mkdir(parents=True)
        linea = v.ficha()["intervenciones"][0]
        dialogo = dict(id=linea["id"], texto=linea["texto"], tono="tranquilo")
        imagen = dict(desde_ms=0, hasta_ms=1, zoom=1.08, x=0, y=0, luz=1, transicion_ms=0,
                      personaje="ninguno", expresion="original")
        nueva = replace(v, version=version, archivo=f"{v.episodio}/v{version:02}/telegram.mp4", sha="",
                        dialogos=[dialogo] if voz else [], visuales=[] if voz else [imagen])
        self.pasos.renderizar.return_value = self.destino / "imagen.mp4"
        self.pasos.exportar.return_value = self.destino / "telegram.mp4"
        self.pasos.aplicar.return_value = self.destino / "voz.wav"
        return {"version": asdict(nueva), "sintetizables": [linea["id"]] if voz else []}

    def test_primero_insumos_despues_voz_render_y_exportacion(self):
        for v in edicion.ORIGINALES:
            self.pasos.reset_mock()
            datos = self.preparar(v)
            self.assertEqual(edicion.ejecutar(datos), 0)
            self.assertEqual([c[0] for c in self.pasos.mock_calls],
                             ["comprobar_recursos", "aplicar", "renderizar", "exportar"])
            self.assertEqual(self.pasos.aplicar.call_args.kwargs["sintetizables"], set(datos["sintetizables"]))
            self.assertTrue(self.pasos.renderizar.call_args.kwargs["renovar_dialogos"])
            self.pasos.exportar.assert_called_once_with(v.episodio, self.destino, self.destino / "imagen.mp4",
                                                       self.destino / "voz.wav")

    def test_encuadre_sin_sintesis(self):
        datos = self.preparar(edicion.ORIGINALES[0], voz=False)
        self.assertEqual(edicion.ejecutar(datos), 0)
        self.pasos.aplicar.assert_not_called()
        self.assertFalse(self.pasos.renderizar.call_args.kwargs["renovar_dialogos"])
        self.assertIsNone(self.pasos.exportar.call_args.args[-1])

    def test_entrada_de_otro_origen_o_inconsistente(self):
        datos = self.preparar(edicion.ORIGINALES[0])
        for cambio in (dict(clave="privado"), dict(sintetizables=[True]), dict(sintetizables=[99]),
                       dict(sintetizables=datos["sintetizables"] * 2),
                       dict(version=dict(datos["version"], archivo="../fuera.mp4"))):
            with self.assertRaises(ValueError):
                edicion.ejecutar({**datos, **cambio})
        self.assertFalse(self.pasos.mock_calls)

    def test_insumos_faltantes_impiden_gasto_y_no_filtran_datos(self):
        datos = self.preparar(edicion.ORIGINALES[1])
        self.pasos.comprobar_recursos.side_effect = OSError("información privada")
        self.assertEqual(edicion.ejecutar(datos), 4)
        self.pasos.aplicar.assert_not_called()
        self.pasos.renderizar.assert_not_called()
        self.assertEqual((self.destino / "fallo.txt").read_text("utf-8"), "recursos · OSError\n")

    def test_mcp_sin_confirmacion_impide_exportar_y_reutilizar_reserva(self):
        datos = self.preparar(edicion.ORIGINALES[0])
        self.pasos.aplicar.side_effect = ValueError("información privada")
        self.assertEqual(edicion.ejecutar(datos), 3)
        with self.assertRaises(ValueError):
            edicion.ejecutar(datos)
        self.pasos.aplicar.assert_called_once()
        self.pasos.exportar.assert_not_called()
        self.assertNotIn("privada", (self.destino / "fallo.txt").read_text("utf-8"))


class Recursos(unittest.TestCase):
    def test_verificacion_sin_musica_o_sin_ejecutables(self):
        with (TemporaryDirectory() as tmp, patch.object(escena, "_kit") as kit,
              patch.object(exportacion.mezcla, "origen", side_effect=ValueError("fuente")) as musica,
              patch.object(escena, "_entorno", return_value={"REALS_FFMPEG": "ffmpeg"}),
              patch.object(escena.shutil, "which", return_value=None)):
            episodio = edicion.ORIGINALES[0].episodio
            with self.assertRaisesRegex(ValueError, "fuente"):
                edicion.comprobar_recursos(episodio, Path(tmp), [])
            musica.side_effect = None
            with self.assertRaisesRegex(ValueError, "Node"):
                edicion.comprobar_recursos(episodio, Path(tmp), [])
            kit.assert_not_called()
            self.assertFalse(list(Path(tmp).iterdir()))
