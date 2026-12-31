"""Entregas sintéticas en directorios temporales, sin configuración ni red."""
from contextlib import closing, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from envios.telegram import despacho, finales, telegram
from reals.tests.test_telegram import BOT, CHAT, acuse, configuracion, mp4_con_metadatos


class Finales(TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(despacho, "AGENTES", raiz))
        self.enterContext(patch.object(telegram, "directorio", return_value=raiz / "estado"))
        self.enterContext(patch.object(telegram, "cargar", return_value=configuracion()))
        self.db = self.enterContext(closing(telegram.abrir()))
        self.carpeta = raiz / "prueba" / "resultados" / "corto"
        self.final = self.carpeta / "FINAL.mp4"
        self.registro = self.carpeta / "control" / "final.json"
        self.mensaje = 0
        self.api = Mock(cfg=configuracion(), side_effect=self.responder)
        self.api.comprobar.return_value = BOT
        self.enterContext(patch.object(telegram, "API", return_value=self.api))

    def responder(self, metodo, datos, video=None):
        return dict(acuse(metodo, datos, video), message_id=self.mensaje)

    def entregar(self, version, *, movil=False, simular=False, episodio="corto"):
        self.mensaje += 1
        carpeta = self.carpeta.parent / episodio / f"v{version:02d}"
        carpeta.mkdir(parents=True)
        master = carpeta / "revision.mp4"
        master.write_bytes(mp4_con_metadatos(0, 720, 1280) + bytes([self.mensaje]))
        archivo = master
        if movil:
            archivo = carpeta / "telegram.mp4"
            archivo.write_bytes(master.read_bytes() + b"movil")
            sha = sha256(master.read_bytes()).hexdigest()
            (carpeta / "control").mkdir()
            (carpeta / "control/exportacion.json").write_text(json.dumps([
                dict(archivo=master.name, sha256=sha),
                dict(archivo=archivo.name, sha256=sha256(archivo.read_bytes()).hexdigest(),
                     sha256_master=sha)]))
        despacho.finalizar("prueba", archivo, "Corto", simular=simular)
        return master

    def decidir(self, mensaje, accion):
        llave, = self.db.execute("SELECT llave FROM entregas WHERE mensaje=?", (mensaje,)).fetchone()
        return telegram.decidir(self.db, BOT, CHAT, {
            "data": f"r1:{llave}:{accion}", "from": dict(id=CHAT),
            "message": {"message_id": mensaje, "from": dict(id=BOT),
                        "chat": dict(id=CHAT, type="private")}})

    def test_ultima_entrega_y_ultima_aprobacion_son_independientes(self):
        uno = self.entregar(1)
        dos = self.entregar(2, movil=True)
        self.assertEqual(self.final.read_bytes(), dos.read_bytes())
        self.assertEqual(json.loads(self.registro.read_text())["archivo"], "v02/revision.mp4")
        self.decidir(1, "a")
        tres = self.entregar(3)
        self.assertEqual(self.final.read_bytes(), uno.read_bytes())
        self.decidir(3, "a")
        self.assertEqual(self.final.read_bytes(), tres.read_bytes())
        self.decidir(2, "a")
        self.assertEqual(self.final.read_bytes(), dos.read_bytes())
        self.assertEqual(list(self.carpeta.glob("*.mp4")), [self.final])
        self.assertTrue(all(p.is_file() for p in (uno, dos, tres)))

    def test_denegar_restaurar_y_retirar_solo_la_copia(self):
        uno = self.entregar(1)
        dos = self.entregar(2)
        self.decidir(1, "e")
        self.assertEqual(self.final.read_bytes(), dos.read_bytes())
        self.decidir(2, "d")
        self.assertEqual(self.final.read_bytes(), uno.read_bytes())
        self.decidir(1, "d")
        self.assertFalse(self.final.exists())
        self.assertFalse(self.registro.exists())
        self.assertTrue(uno.is_file() and dos.is_file())

    def test_simulacion_otros_episodios_y_envio_incierto_no_cambian_la_copia(self):
        self.entregar(1, simular=True)
        self.api.assert_not_called()
        self.assertFalse(self.final.exists())
        inicial = self.entregar(2)
        self.entregar(3, episodio="corto-dos")
        self.api.side_effect = telegram.TelegramError("Sin acuse")
        with self.assertRaises(telegram.TelegramError):
            self.entregar(4)
        self.assertEqual(self.final.read_bytes(), inicial.read_bytes())

    def test_protege_cambios_manuales_y_conserva_el_acuse(self):
        self.entregar(1)
        self.final.write_bytes(b"edicion local")
        with redirect_stdout(StringIO()) as salida:
            self.entregar(2)
            self.decidir(2, "d")
        self.assertEqual(self.final.read_bytes(), b"edicion local")
        self.assertIn("FINAL.mp4", salida.getvalue())
        self.assertEqual(self.db.execute("SELECT count(*) FROM subidas WHERE estado='confirmada'").fetchone()[0], 2)

    def test_no_reemplaza_con_una_copia_incompleta_ni_un_master_alterado(self):
        inicial = self.entregar(1)
        with redirect_stdout(StringIO()), patch.object(finales.shutil, "copyfile", side_effect=OSError):
            segunda = self.entregar(2, movil=True)
        self.assertEqual(self.final.read_bytes(), inicial.read_bytes())
        segunda.write_bytes(b"cambiado")
        with redirect_stdout(StringIO()) as salida:
            self.decidir(2, "a")
        self.assertIn("FINAL.mp4", salida.getvalue())
        self.assertEqual(self.final.read_bytes(), inicial.read_bytes())

    def test_edicion_manual_mientras_se_copia(self):
        self.entregar(1)
        copiar = finales.shutil.copyfile

        def editar(origen, destino):
            self.final.write_bytes(b"cambios durante la copia")
            return copiar(origen, destino)

        with redirect_stdout(StringIO()), patch.object(finales.shutil, "copyfile", side_effect=editar):
            self.entregar(2)
        self.assertEqual(self.final.read_bytes(), b"cambios durante la copia")
