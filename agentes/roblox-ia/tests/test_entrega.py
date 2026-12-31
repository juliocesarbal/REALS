"""Entrega local con archivos sintéticos y dobles de FFmpeg y Telegram."""
from contextlib import redirect_stderr, redirect_stdout
from functools import partial
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from reals import entrega
from envios.telegram import despacho, telegram as bot


REDES = ("youtube", "instagram", "facebook", "tiktok")
BASE = b"\x00\x00\x00\x18ftypmp42" + b"MP4 simulado de voz y efectos"


class EntregaTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(despacho,"AGENTES",self.raiz))
        self.out = self.raiz / entrega.ROOT.name / "resultados"
        self.out.mkdir(parents=True)
        self.video = self.out / "piloto.mp4"
        self.video.write_bytes(BASE)
        self.qa = self.out / "escenas.json"
        self.informe = dict(historia="piloto", rojos=0, amarillos=0, video="resultados/piloto.mp4",
                            medidas=dict(dura=2, voces=1))
        self.qa.write_text(json.dumps(self.informe), encoding="utf-8")
        self.subs = self.out / "piloto.srt"
        self.subs.write_text("1\n00:00:00,100 --> 00:00:01,000\nPrueba.\n", encoding="utf-8")
        self.plan = dict(
            episodio="piloto", titulo="Piloto", version="V1", sha256=sha256(BASE).hexdigest(),
            archivo=self.video.name, revision=self.qa.name, subtitulos=self.subs.name,
            ancho=1080, alto=1920, fotogramas=60, fps=30, sonido="voz_y_efectos",
            escuchar=[dict(de=.1, hasta=1, pista="Voz de prueba")], declaracion="Texto de prueba",
            musica=dict(modo="biblioteca_nativa", busqueda="Tema de prueba", artista="Artista ficticio",
                        region="ES", edicion_buscada="Edición de prueba", uso="Revisar el permiso.",
                        referencia="https://ejemplo.invalid/ref", ficha_oficial="https://ejemplo.invalid/ficha"),
            redes={k: dict(nombre=k, titulo="Título " + k, texto="Texto " + k, accion="Abrir " + k,
                          fuente="https://ejemplo.invalid/" + k) for k in REDES})
        self.ruta = self.raiz / "plan.json"
        self.ruta.write_text(json.dumps(self.plan), encoding="utf-8")
        self.campos = self.enterContext(patch.object(entrega.telegram, "campos_mp4",
                                       return_value=dict(width=1080, height=1920, duration=2)))
        self.enterContext(patch.object(bot, "campos_mp4", self.campos))
        self.ff = self.enterContext(patch.object(entrega, "ff", return_value=b"frame=60\nprogress=end\n"))
        self.niveles = dict(I=-15.5, Peak=-1.2)
        self.medir = self.enterContext(patch.object(entrega, "medir", return_value=self.niveles))
        self.cargar = self.enterContext(patch.object(bot, "cargar",
                                        return_value={"chat": 11, "token": "22:simulado"}))
        self.abrir = self.enterContext(patch.object(bot, "abrir"))
        self.api = self.enterContext(patch.object(bot, "API"))
        self.api.return_value.comprobar.return_value = 22
        self.enviar = self.enterContext(patch.object(bot, "enviar", return_value="Envío simulado"))

    def ejecutar(self, accion):
        # Los directorios predeterminados se fijan al importar el módulo.
        validar = partial(entrega.validar, carpeta=self.out)
        empaquetar = partial(entrega.empaquetar, destino=self.out)
        salida = StringIO()
        with patch("sys.argv", ["entrega", accion, "--plan", str(self.ruta)]), \
                patch.object(entrega, "validar", validar), patch.object(entrega, "empaquetar", empaquetar), \
                redirect_stdout(salida), redirect_stderr(salida):
            entrega.main()
        return salida.getvalue()

    def empaquetar(self):
        return entrega.empaquetar(self.plan, self.video, self.niveles, self.out)

    def test_preparar_solo_incluye_la_base_y_cuatro_pautas_sin_contactar_al_bot(self):
        (self.out / "descartado.wav").write_bytes(b"ajeno")
        (self.out / "otra-version.mp4").write_bytes(b"otra version")
        self.ejecutar("preparar")
        self.cargar.assert_not_called()
        self.abrir.assert_not_called()
        self.api.assert_not_called()
        self.enviar.assert_not_called()
        self.campos.assert_called_once()
        self.ff.assert_called_once()
        argumentos = self.ff.call_args.args[0]
        for control in ("-xerror", self.video, "0:v:0", "0:a:0"):
            self.assertIn(control, argumentos)
        self.medir.assert_called_once_with(self.video)
        with ZipFile(self.out / "piloto-V1-editores.zip") as paquete:
            nombres = [self.video.name, "LEEME.md", "revision.json", *(f"redes/{k}.txt" for k in REDES)]
            self.assertCountEqual(paquete.namelist(), nombres)
            self.assertIsNone(paquete.testzip())
            self.assertEqual(paquete.read(self.video.name), BASE)
            for nombre in nombres:
                self.assertEqual(paquete.read(nombre), (self.out / "piloto-V1-editores" / nombre).read_bytes())
            for red in REDES:
                pauta = paquete.read(f"redes/{red}.txt").decode()
                for campo in ("titulo", "texto", "accion", "fuente"):
                    self.assertIn(self.plan["redes"][red][campo], pauta)
                self.assertIn("Tema de prueba", pauta)
                self.assertIn("borrador", pauta.lower())

    def test_rechaza_identidad_formato_musica_o_redes_incorrectas(self):
        for cambio in (dict(episodio="../piloto"), dict(version="V0"), dict(version="V1/otra"),
                       dict(sha256="g" * 64), dict(sonido="mezcla"), dict(musica=dict(modo="integrada")),
                       dict(redes={k: {} for k in REDES[:-1]}), dict(redes=dict(self.plan["redes"], otra={})),
                       dict(ancho=1920), dict(fps=True), dict(fps=0), dict(fotogramas=5401),
                       dict(escuchar=[dict(de=1, hasta=2.2)]), dict(escuchar=[dict(de=1, hasta=1)])):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                self.ruta.write_text(json.dumps(dict(self.plan, **cambio)), encoding="utf-8")
                entrega.leer_plan(self.ruta)

    def test_impide_salir_de_la_produccion_con_cualquiera_de_las_tres_rutas(self):
        for campo in ("archivo", "revision", "subtitulos"):
            original = self.out / self.plan[campo]
            (self.raiz / original.name).write_bytes(original.read_bytes())
            for ruta in ("../" + original.name, str(original)):
                with self.subTest(campo=campo, ruta=ruta), self.assertRaises(ValueError):
                    entrega.validar(dict(self.plan, **{campo: ruta}), self.out)
        with patch.object(Path, "is_symlink", return_value=True), self.assertRaises(ValueError):
            entrega.local(self.video.name, self.out)

    def test_exige_huella_geometria_y_duracion_de_la_misma_base(self):
        with self.assertRaises(ValueError):
            entrega.validar(dict(self.plan, sha256="0" * 64), self.out)
        self.campos.assert_not_called()
        campos = self.campos.return_value
        for cambio in (dict(width=720), dict(height=1280), dict(duration=3)):
            self.campos.return_value = dict(campos, **cambio)
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                entrega.validar(self.plan, self.out)

    def test_descarta_extension_y_tamano_antes_de_leer_el_archivo(self):
        with patch.object(entrega, "local") as local:
            archivo = local.return_value
            for extension, tamano in ((".wav", 20), (".mp4", 0)):
                archivo.suffix = extension
                archivo.stat.return_value.st_size = tamano
                with self.subTest(extension=extension, tamano=tamano), self.assertRaisesRegex(ValueError, "MP4"):
                    entrega.validar(self.plan, self.out)
            archivo.open.assert_not_called()
        self.campos.assert_not_called()

    def test_el_master_puede_superar_el_limite_del_video_movil(self):
        with self.video.open("ab") as f:
            f.truncate(50_000_001)
        plan = dict(self.plan, sha256=entrega.huella(self.video))
        with patch.object(Path, "read_bytes", side_effect=AssertionError("Máster cargado en memoria")):
            self.assertEqual(entrega.validar(plan, self.out), self.video)
        self.campos.assert_called_once()
        self.cargar.assert_not_called()

    def test_rechaza_qa_de_otra_escena_con_alertas_o_sin_voz_y_subtitulos_vacios(self):
        for cambio in (dict(historia="otro"), dict(video="otro.mp4"), dict(rojos=1), dict(amarillos=1),
                       dict(medidas=dict(dura=2.1, voces=1)), dict(medidas=dict(dura=2, voces=0)),
                       dict(medidas=dict(dura=float("nan"), voces=1))):
            self.qa.write_text(json.dumps(dict(self.informe, **cambio)), encoding="utf-8")
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                entrega.validar(self.plan, self.out)
        self.qa.write_text(json.dumps(self.informe), encoding="utf-8")
        self.subs.write_text(" \n ", encoding="utf-8")
        with self.assertRaises(ValueError):
            entrega.validar(self.plan, self.out)

    def test_cerrar_se_detiene_antes_del_paquete_y_del_envio_si_falla_el_control_tecnico(self):
        for reporte in (b"frame=59\nprogress=end", b"frame=60\nprogress=continue"):
            self.ff.return_value = reporte
            with self.subTest(reporte=reporte), self.assertRaises(SystemExit) as error:
                self.ejecutar("cerrar")
            self.assertEqual(error.exception.code, 1)
        self.medir.assert_not_called()
        self.ff.return_value = b"frame=60\nprogress=end"
        for cambio in (dict(I=-18.1), dict(I=-12.9), dict(Peak=-.94),
                       dict(I=float("nan")), dict(Peak=float("nan")), dict(Peak=float("-inf"))):
            self.medir.return_value = dict(self.niveles, **cambio)
            with self.subTest(cambio=cambio), self.assertRaises(SystemExit) as error:
                self.ejecutar("cerrar")
            self.assertEqual(error.exception.code, 1)
        self.assertFalse(list(self.out.glob("*-editores*")))
        self.cargar.assert_not_called()
        self.enviar.assert_not_called()

    def test_si_cambia_el_master_durante_la_copia_no_deja_resultados(self):
        self.video.write_bytes(b"otro contenido")
        with self.assertRaises(ValueError):
            self.empaquetar()
        self.assertCountEqual(self.out.iterdir(), [self.video, self.qa, self.subs])

    def test_repetir_no_reescribe_ni_pisa_las_anotaciones_del_editor(self):
        ruta = self.empaquetar()
        revision = ruta.with_suffix("") / "revision.json"
        for archivo in (ruta, revision):
            os.utime(archivo, (1000000000, 1000000000))
        self.assertEqual(self.empaquetar(), ruta)
        for archivo in (ruta, revision):
            self.assertEqual(archivo.stat().st_mtime, 1000000000)
        revision.write_bytes(b'{"nota":"pendiente de escucha"}')
        previo = ruta.read_bytes()
        with self.assertRaises(SystemExit):
            self.ejecutar("cerrar")
        self.assertEqual(revision.read_bytes(), b'{"nota":"pendiente de escucha"}')
        self.assertEqual(ruta.read_bytes(), previo)
        self.enviar.assert_not_called()

    def test_zip_modificado_se_conserva_aun_con_iguales_nombres_y_tamanos(self):
        ruta = self.empaquetar()
        with ZipFile(ruta) as paquete:
            original = {k: paquete.read(k) for k in paquete.namelist()}
        for archivo, contenido in (("notas.txt", b"Apunte"), (self.video.name, b"x" * len(BASE))):
            with self.subTest(archivo=archivo):
                with ZipFile(ruta, "w") as paquete:
                    for nombre, datos in {**original, archivo: contenido}.items():
                        paquete.writestr(nombre, datos)
                previo = ruta.read_bytes()
                with self.assertRaises(ValueError):
                    self.empaquetar()
                self.assertEqual(ruta.read_bytes(), previo)

    def test_zip_danado_se_conserva_sin_reemplazarlo(self):
        ruta = self.empaquetar()
        ruta.write_bytes(b"ZIP truncado")
        with self.assertRaisesRegex(ValueError, "ZIP"):
            self.empaquetar()
        self.assertEqual(ruta.read_bytes(), b"ZIP truncado")

    def test_sin_confirmar_impide_reintentar_incluso_antes_de_comprobar_el_bot(self):
        self.abrir.return_value.execute.return_value.fetchone.side_effect = [
            dict(estado="sin confirmar", llave="reservada"), None]
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            entrega.cerrar(self.plan, self.video)
        self.api.assert_not_called()
        self.enviar.assert_not_called()

    def test_consultar_estado_sin_configuracion_es_local_y_no_prepara_ni_envia(self):
        self.cargar.side_effect = ValueError("Configuración ficticia ausente")
        self.assertIn("sin configurar", self.ejecutar("estado"))
        self.abrir.assert_not_called()
        self.ff.assert_not_called()
        self.api.assert_not_called()
        self.enviar.assert_not_called()
        self.assertCountEqual(self.out.iterdir(), [self.video, self.qa, self.subs])

    def test_cerrar_vincula_la_base_con_su_copia_movil_una_sola_vez(self):
        db = self.abrir.return_value
        movil = BASE + b"720p"
        sha = sha256(movil).hexdigest()
        def convertir(origen, destino):
            self.assertEqual(origen, self.video)
            destino.write_bytes(movil)
            return destino
        self.campos.side_effect = lambda datos: (dict(width=720, height=1280, duration=2)
                                                 if datos[:] == movil else dict(width=1080, height=1920, duration=2))
        db.execute.return_value.fetchone.side_effect = [
            None, *(dict(sha=sha, estado=e) for e in ("pendiente", "en espera", "denegada"))]
        with patch.object(despacho.compresion, "comprimir", side_effect=convertir) as compresor:
            for _ in range(4):
                self.ejecutar("cerrar")
        compresor.assert_called_once()
        self.assertEqual(db.execute.call_args.args[1], (11, 22, *(self.plan["sha256"],)*3))
        self.api.assert_called_once()
        self.enviar.assert_called_once()
        args, kwargs = self.enviar.call_args
        self.assertEqual(args[:4], (db, self.api.return_value, 22, self.out / f"telegram-{sha[:16]}.mp4"))
        self.assertEqual(args[3].read_bytes(), movil)
        self.assertEqual(self.video.read_bytes(), BASE)
        self.assertIn("V1", args[4])
        self.assertEqual(kwargs["sha_esperado"], sha)
        self.assertEqual(kwargs["origen"], self.plan["sha256"])

    def test_aprobar_v1_no_autoriza_publicar_ni_da_por_revisada_la_musica(self):
        self.abrir.return_value.execute.return_value.fetchone.return_value = dict(estado="aprobada", sha=self.plan["sha256"])
        self.assertIn("aprobada", self.ejecutar("cerrar").lower())
        self.api.assert_not_called()
        self.enviar.assert_not_called()
        with ZipFile(self.out / "piloto-V1-editores.zip") as paquete:
            self.assertIn("No autoriza la publicación", paquete.read("LEEME.md").decode())
            revision = json.loads(paquete.read("revision.json"))
        self.assertEqual((revision["version"], revision["sha256"]), ("V1", self.plan["sha256"]))
        self.assertEqual(revision["audio_incorporado"], "voz_y_efectos")
        self.assertIs(revision["musica_integrada"], False)
        self.assertIs(revision["publicacion_automatica"], False)
        self.assertCountEqual(revision["revisiones"], REDES)
        for red, datos in revision["revisiones"].items():
            with self.subTest(red=red):
                self.assertEqual(datos["estado"], "pendiente_en_editor")
                self.assertIsNone(datos["pista_nativa_id"])
                for campo in ("version_confirmada", "permiso_comprobado", "escucha_completa", "publicado"):
                    self.assertIs(datos[campo], False)


if __name__ == "__main__":
    unittest.main()
