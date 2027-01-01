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
        self.final = self.carpeta / "final.mp4"
        self.musica = self.carpeta / "final_musica.mp4"
        self.registro = self.carpeta / "control" / "final.json"
        self.mensaje = 0
        self.api = Mock(cfg=configuracion(), side_effect=self.responder)
        self.api.comprobar.return_value = BOT
        self.enterContext(patch.object(telegram, "API", return_value=self.api))

    def responder(self, metodo, datos, video=None):
        return dict(acuse(metodo, datos, video), message_id=self.mensaje)

    def entregar(self, version, *, movil=False, simular=False, episodio="corto",
                 limpia="sin-musica.mp4", alterar=False, musica_original=()):
        self.mensaje += 1
        carpeta = self.carpeta.parent / episodio / f"v{version:02d}"
        carpeta.mkdir(parents=True)
        master = carpeta / "revision.mp4"
        master.write_bytes(mp4_con_metadatos(0, 720, 1280) + bytes([self.mensaje]))
        sha = sha256(master.read_bytes()).hexdigest()
        filas = [dict(archivo=master.name, sha256=sha)]
        if limpia:
            base = carpeta / limpia
            base.write_bytes(master.read_bytes() + b"voces y efectos")
            filas.append(dict(archivo=limpia, sha256=sha256(base.read_bytes()).hexdigest()))
            if alterar:
                base.write_bytes(b"otra version")
        archivo = master
        if movil:
            archivo = carpeta / "telegram.mp4"
            archivo.write_bytes(master.read_bytes() + b"movil")
            filas.append(dict(archivo=archivo.name, sha256=sha256(archivo.read_bytes()).hexdigest(),
                              sha256_master=sha))
        for fila in filas:
            if fila["archivo"] in musica_original:
                fila["musica_original"] = True
        (carpeta / "control").mkdir()
        (carpeta / "control/exportacion.json").write_text(json.dumps(filas))
        despacho.finalizar("prueba", archivo, "Corto", simular=simular)
        return master

    def comprobar(self, master, limpia="sin-musica.mp4"):
        self.assertEqual({p.name for p in self.carpeta.glob("*.mp4")}, {"final.mp4", "final_musica.mp4"})
        archivos = json.loads(self.registro.read_text())["archivos"]
        for copia, fuente in ((self.final, master.with_name(limpia)), (self.musica, master)):
            self.assertEqual(copia.read_bytes(), fuente.read_bytes())
            self.assertEqual(archivos[copia.name]["archivo"], fuente.relative_to(self.carpeta).as_posix())
            self.assertEqual(archivos[copia.name]["sha256"], sha256(fuente.read_bytes()).hexdigest())

    def entregar_original(self, version):
        return self.entregar(version, movil=True, limpia=None, musica_original=("revision.mp4", "telegram.mp4"))

    def comprobar_original(self, master):
        self.assertEqual({p.name for p in self.carpeta.glob("*.mp4")}, {"final.mp4"})
        self.assertEqual(self.final.read_bytes(), master.read_bytes())
        registro = json.loads(self.registro.read_text())
        self.assertIs(registro["musica_original"], True)
        self.assertEqual(registro["sha256_telegram"], sha256(master.with_name("telegram.mp4").read_bytes()).hexdigest())
        self.assertEqual(registro["archivos"], {"final.mp4": {
            "archivo": master.relative_to(self.carpeta).as_posix(), "sha256": sha256(master.read_bytes()).hexdigest()}})

    def decidir(self, mensaje, accion):
        llave, = self.db.execute("SELECT llave FROM entregas WHERE mensaje=?", (mensaje,)).fetchone()
        return telegram.decidir(self.db, BOT, CHAT, {
            "data": f"r1:{llave}:{accion}", "from": dict(id=CHAT),
            "message": {"message_id": mensaje, "from": dict(id=BOT),
                        "chat": dict(id=CHAT, type="private")}})

    def test_ultima_entrega_y_ultima_aprobacion_son_independientes(self):
        uno = self.entregar(1)
        dos = self.entregar(2, movil=True)
        self.comprobar(dos)
        self.decidir(1, "a")
        tres = self.entregar(3)
        self.comprobar(uno)
        self.decidir(3, "a")
        self.comprobar(tres)
        self.decidir(2, "a")
        self.comprobar(dos)
        self.assertTrue(all(p.is_file() for p in (uno, dos, tres)))

    def test_denegar_restaurar_y_retirar_solo_la_copia(self):
        uno = self.entregar(1)
        dos = self.entregar(2)
        self.decidir(1, "e")
        self.comprobar(dos)
        self.decidir(2, "d")
        self.comprobar(uno)
        self.decidir(1, "d")
        self.assertFalse(self.final.exists())
        self.assertFalse(self.musica.exists())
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
        self.comprobar(inicial)

    def test_protege_cambios_manuales_y_conserva_el_acuse(self):
        self.entregar(1)
        self.final.write_bytes(b"edicion local")
        with redirect_stdout(StringIO()) as salida:
            self.entregar(2)
            self.decidir(2, "d")
        self.assertEqual(self.final.read_bytes(), b"edicion local")
        self.assertIn("final.mp4", salida.getvalue())
        self.assertEqual(self.db.execute("SELECT count(*) FROM subidas WHERE estado='confirmada'").fetchone()[0], 2)

    def test_no_reemplaza_con_una_copia_incompleta_ni_un_master_alterado(self):
        inicial = self.entregar(1)
        with redirect_stdout(StringIO()), patch.object(finales.shutil, "copyfile", side_effect=OSError):
            segunda = self.entregar(2, movil=True)
        self.comprobar(inicial)
        segunda.write_bytes(b"cambiado")
        with redirect_stdout(StringIO()) as salida:
            self.decidir(2, "a")
        self.assertIn("final.mp4", salida.getvalue())
        self.comprobar(inicial)

    def test_edicion_manual_mientras_se_copia(self):
        self.entregar(1)
        copiar = finales.shutil.copyfile

        def editar(origen, destino):
            self.final.write_bytes(b"cambios durante la copia")
            return copiar(origen, destino)

        with redirect_stdout(StringIO()), patch.object(finales.shutil, "copyfile", side_effect=editar):
            self.entregar(2)
        self.assertEqual(self.final.read_bytes(), b"cambios durante la copia")

    def test_migra_el_unico_final_anterior_sin_confundir_su_audio(self):
        master = self.entregar(1, movil=True)
        datos = json.loads(self.registro.read_text())
        vieja = datos["archivos"]["final_musica.mp4"]
        vieja["sha256_telegram"] = datos["sha256_telegram"]
        self.registro.write_text(json.dumps(vieja))
        self.final.unlink()
        self.musica.rename(self.carpeta / "FINAL.mp4")
        self.decidir(1, "a")
        self.comprobar(master)

    def test_falta_o_cambio_de_la_mezcla_limpia_conserva_ambos_videos(self):
        master = self.entregar(1, movil=True)
        with redirect_stdout(StringIO()) as avisos:
            self.entregar(2, movil=True, alterar=True)
            self.comprobar(master)
            self.entregar(3, limpia=None)
            self.comprobar(master)
        self.assertEqual(avisos.getvalue().count("final_musica.mp4"), 2)

    def test_un_fallo_al_instalar_el_segundo_mp4_revierte_el_primero(self):
        master = self.entregar(1)
        reemplazar = Path.replace
        def interrumpir(origen, destino):
            if destino == self.final and origen.parent.name != "anteriores":
                raise PermissionError("Ocupado")
            return reemplazar(origen, destino)
        with patch.object(Path, "replace", interrumpir), redirect_stdout(StringIO()) as avisos:
            segundo = self.entregar(2, movil=True)
        self.assertIn("PermissionError", avisos.getvalue())
        self.comprobar(master)
        self.decidir(2, "a")
        self.comprobar(segundo)

    def test_base_voz_efectos_y_reparacion_de_una_copia_faltante(self):
        master = self.entregar(1, movil=True, limpia="voz-efectos.mp4")
        self.comprobar(master, "voz-efectos.mp4")
        self.final.unlink()
        self.decidir(1, "a")
        self.comprobar(master, "voz-efectos.mp4")

    def test_si_editan_el_master_local_tampoco_se_reemplaza_la_mezcla_limpia(self):
        inicial = self.entregar(1)
        self.musica.write_bytes(b"otra edicion")
        with redirect_stdout(StringIO()):
            self.entregar(2)
        self.assertEqual(self.musica.read_bytes(), b"otra edicion")
        self.assertEqual(self.final.read_bytes(), inicial.with_name("sin-musica.mp4").read_bytes())

    def test_original_exporta_un_solo_final_y_el_rechazo_conserva_sus_fuentes(self):
        master = self.entregar_original(1)
        self.comprobar_original(master)
        with patch.object(finales.shutil, "copyfile") as copiar:
            self.decidir(1, "e")
            self.decidir(1, "d")
            copiar.assert_not_called()
        self.assertFalse(self.final.exists())
        self.assertFalse(self.musica.exists())
        self.assertFalse(self.registro.exists())
        self.assertTrue(master.is_file())
        self.assertTrue(master.with_name("telegram.mp4").is_file())

    def test_aprobaciones_alternan_una_o_dos_copias_sin_cambiar_las_versiones(self):
        previo = self.entregar(1)
        limpia = previo.with_name("sin-musica.mp4").read_bytes()
        self.decidir(1, "a")
        original = self.entregar_original(2)
        self.comprobar(previo)
        self.decidir(2, "a")
        self.comprobar_original(original)
        actual = self.entregar(3)
        self.comprobar_original(original)
        self.decidir(3, "a")
        self.comprobar(actual)
        self.assertEqual(previo.with_name("sin-musica.mp4").read_bytes(), limpia)
        self.assertTrue(all(p.is_file() for p in (previo, original, actual)))

    def test_original_requiere_dos_marcadores_y_huellas_coincidentes(self):
        previo = self.entregar(1)
        self.decidir(1, "a")
        for version, fallo in enumerate(("indicador", "master", "movil"), 2):
            with self.subTest(fallo=fallo):
                master = self.entregar_original(version)
                control = master.parent / "control" / "exportacion.json"
                filas = json.loads(control.read_text())
                if fallo == "indicador":
                    filas[-1].pop("musica_original")
                elif fallo == "master":
                    filas[-1]["sha256_master"] = "0" * 64
                else:
                    master.with_name("telegram.mp4").write_bytes(b"cambio local")
                control.write_text(json.dumps(filas))
                with redirect_stdout(StringIO()) as avisos:
                    self.decidir(version, "a")
                self.assertIn("Se conserva el acuse de Telegram", avisos.getvalue())
                self.comprobar(previo)

    def test_no_retira_una_copia_con_musica_que_no_administra(self):
        master = self.entregar_original(1)
        self.musica.write_bytes(b"copia manual")
        with redirect_stdout(StringIO()) as avisos:
            self.entregar_original(2)
        self.assertIn("Se conserva el acuse de Telegram", avisos.getvalue())
        self.assertEqual(self.musica.read_bytes(), b"copia manual")
        self.assertEqual(self.final.read_bytes(), master.read_bytes())
