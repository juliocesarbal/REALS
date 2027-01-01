"""Del botón de un original a dos entregas sucesivas. Ninguna comunicación externa."""
from dataclasses import replace
from hashlib import sha256
from importlib import import_module
import json
from unittest import TestCase
from unittest.mock import Mock, patch

from envios.telegram import asistente, pedido, telegram
from reals import correcciones
from reals.tests import test_asistente as casos


def series():
    return [v for v in correcciones.originales() if v.edicion]


class IntegracionSeries(TestCase):
    def test_menu_sobre_original_y_derivada_en_todos_los_episodios(self):
        for i, original in enumerate(series(), 1):
            with self.subTest(episodio=original.episodio, edicion=original.edicion):
                sim = casos.Asistente()
                try:
                    sim.setUp()
                    self.recorrido(sim, original, i)
                finally:
                    sim.doCleanups()

    def recorrido(self, sim, original, indice):
        # La prueba usa bytes ficticios y los mapas de cortes reales.
        modulo = import_module(correcciones.MOTORES[original.agente])
        ruta = original.raiz / original.archivo
        ruta.parent.mkdir(exist_ok=True, parents=True)
        ruta.write_bytes(casos.mp4_con_metadatos(100+indice))
        v = replace(original, sha=sha256(ruta.read_bytes()).hexdigest())
        sim.enterContext(patch.object(modulo, "ORIGINALES", (v,)))
        llave = "v"*20 + str(indice).zfill(2)
        with sim.db:
            sim.db.execute("""INSERT INTO entregas(llave,bot,chat,sha,titulo,mensaje,estado)
                             VALUES(?,?,?,?,?,?,?)""", (llave, casos.BOT, casos.CHAT, v.sha,
                                                        "Versión elegida", 99, "en espera"))
        sim.render.side_effect = self.falso_render
        q = {"id": "prueba", "data": "c1:"+llave, "from": {"id": casos.CHAT, "is_bot": False},
             "message": dict(casos.origen(99), video={"duration": v.fin//1000})}
        update = {"update_id": 1, "callback_query": q}
        sim.recibir(update, update)
        self.assertEqual(sim.llamadas.count("answerCallbackQuery"), 1)
        self.assertEqual(len(sim.mensajes), 1)
        self.assertTrue(sim.mensajes[0]["reply_markup"]["force_reply"])
        self.assertIn(v.titulo, sim.mensajes[0]["text"])
        self.assertIn(v.ejemplo, sim.mensajes[0]["text"])
        self.assertIn("/ayuda", sim.mensajes[0]["text"])
        for n, texto in enumerate(["Bajá un poco la música en todo el video",
                                   "De 00:01 a 00:02 subí la música"], 1):
            respuesta = 201 if n == 1 else sim.resultado
            sim.recibir(casos.evento(n+1, texto, respuesta))
            self.assertTrue(sim.procesar())
            self.assertEqual(sim.ultimo()["estado"], "en cola")
            self.assertTrue(sim.procesar(edicion=True))
            self.assertEqual(sim.ultimo()["estado"], "entregada")
            revision = json.loads(sim.ultimo()["resultado"])
            self.assertEqual(revision["edicion"], v.edicion)
            self.assertEqual(revision["episodio"], v.episodio)
            self.assertEqual(len(revision["visuales"]), n)
            self.assertEqual(sim.llamadas.count("copyMessage"), n)
            nuevo = correcciones.identificar(revision["sha"], sim.ultimo()["resultado"])
            carpeta = nuevo.verificar().parent
            for final, fuente in (("final.mp4", "sin-musica.mp4"), ("final_musica.mp4", "revision.mp4")):
                self.assertEqual((carpeta.parent / final).read_bytes(), (carpeta / fuente).read_bytes())
            self.assertEqual(nuevo.motor.base, v)
            self.assertEqual(nuevo.fin, v.fin)
            self.assertEqual(telegram._editable(sim.db, casos.BOT, casos.CHAT, nuevo.sha), True)
            self.assertEqual(nuevo.ficha()["intervenciones"], v.ficha()["intervenciones"])
        # La ayuda de la segunda versión se genera localmente y no altera la decisión.
        sim.recibir(casos.evento(4, "/ayuda", sim.resultado))
        self.assertTrue(sim.procesar())
        self.assertEqual(sim.ultimo()["estado"], "avisado")
        ayuda = sim.mensajes[-1]["text"]
        self.assertIn(v.opciones, ayuda)
        self.assertIn(v.ejemplo, ayuda)
        self.assertIn(f"V{nuevo.version}", ayuda)
        self.assertIn("Responder", ayuda)
        self.assertEqual("instrumental" in ayuda, v.agente == "ascii-ia")
        self.assertFalse(sim.procesar(edicion=True))
        self.assertEqual(sim.llamadas.count("copyMessage"), 2)
        sim.analisis.assert_not_called()
        sim.codex.assert_not_called()
        self.assertEqual(sim.db.execute("SELECT estado FROM entregas WHERE mensaje=99").fetchone()[0], "en espera")
        self.assertEqual(sim.db.execute("SELECT COUNT(*) FROM decisiones").fetchone()[0], 0)
        self.assertEqual(v.verificar(), ruta)

    def falso_render(self, args, **kw):
        self.assertEqual(args[1:], ["-B", "-m", "reals.correcciones.editar_serie"])
        self.assertFalse(kw["shell"])
        self.assertFalse(set(kw["env"]) & {"OPENAI_API_KEY", "ELEVENLABS_API_KEY", "REALS_TELEGRAM_TOKEN"})
        datos = json.loads(kw["input"])
        self.assertFalse(datos["sintetizables"])
        nueva = correcciones.Version(**datos["version"])
        destino = nueva.raiz / nueva.archivo
        self.assertFalse(destino.exists())
        destino.write_bytes(casos.mp4_con_metadatos(0, ancho=720, alto=1280) + bytes(10 + nueva.version))
        casos.exportacion_simulada(destino, "sin-musica.mp4")
        return Mock(returncode=0)

    def test_cada_sugerencia_del_boton_es_valida_y_local(self):
        def sin_red(*args):
            self.fail("La sugerencia necesitó un modelo externo.")

        for v in series():
            with self.subTest(video=v.episodio, edicion=v.edicion):
                self.assertTrue(v.ejemplo)
                self.assertEqual(replace(v, version=9).ejemplo, v.ejemplo)
                historia = [{"rol": "titular", "texto": v.ejemplo}]
                o = pedido.analizar(None, v, historia, (), sin_red)
                f = pedido.para_codex(v, o)
                f["conversacion"] = historia
                with patch.object(asistente.codex, "ejecutar", side_effect=sin_red):
                    p = asistente._plan(v, f, o, ())
                correcciones.validar_plan(v, f, o, p)

    def test_perfiles_y_tiempos_no_se_mezclan(self):
        revisiones = series()
        self.assertEqual(len(revisiones), 11)
        farol = {v.edicion: v for v in revisiones if v.episodio == "el-ultimo-farol"}
        self.assertEqual(set(farol), {"v01", "v02", "v03"})
        self.assertEqual(farol["v03"].motor.material, "v02")
        self.assertEqual(farol["v03"].motor.cortes, farol["v02"].motor.cortes)
        self.assertEqual(farol["v03"].ficha()["intervenciones"], farol["v02"].ficha()["intervenciones"])
        self.assertIn("80 %", farol["v03"].opciones)
        self.assertNotIn("80 %", farol["v02"].opciones)
        boxeo = {v.edicion: v for v in revisiones if v.episodio == "el-tercer-golpe"}
        self.assertEqual(set(boxeo), {"v01", "v02", "v03"})
        self.assertEqual(boxeo["v03"].motor.material, "v02")
        self.assertEqual(boxeo["v03"].motor.cortes, boxeo["v02"].motor.cortes)
        self.assertEqual(boxeo["v03"].ficha()["intervenciones"], boxeo["v02"].ficha()["intervenciones"])
        self.assertIn("Family Affair", boxeo["v03"].opciones)
        self.assertNotIn("Family Affair", boxeo["v02"].opciones)
        for v in revisiones:
            with self.subTest(video=v.episodio):
                self.assertNotIn("voz_id", json.dumps(v.ficha()))
                self.assertEqual(v.motor.cortes[-1], v.fin)
                self.assertEqual(v.motor.cortes[0], 0)
                self.assertEqual(v.motor.cortes, sorted(set(v.motor.cortes)))
                otro = replace(v, edicion="v02" if v.edicion == "v01" else "v01")
                with self.assertRaises(correcciones.NoDisponible):
                    otro.ficha()

    def test_rechaza_edicion_ajena_y_datos_no_admitidos(self):
        v = next(x for x in series() if x.episodio == "la-ultima-curva")
        p = v.motor.plan_local([0, v.fin], [{"objetivo": "lia.casco", "valor": "verde"}])
        a = p["visuales"][0]
        for cambio in (dict(zoom=False), dict(hasta_ms=v.fin+1), dict(luz=float("nan")),
                       dict(expresion="sorprendido"), dict(extra="orden"), dict(transicion_ms=15),
                       dict(aspecto=[{"objetivo":"nara.pelo", "valor":"negro"}])):
            with self.assertRaises(ValueError):
                v.motor.reencuadre.validar(v.episodio,[dict(a, **cambio)],v.fotogramas)

    def test_camara_y_luz_locales_con_porcentaje_explicito(self):
        def sin_modelo(*args):
            self.fail("El porcentaje y la ventana ya eran inequívocos.")

        for v in series():
            for texto, campo, factor, ventana in (
                ("En 00:10 acercá la cámara un 8 %", "zoom", 1.08, v.motor.plano(v.episodio, 10000)),
                ("De 00:08 a 00:12 bajá la luz un 15%", "luz", .85, [8000, 12000]),
                ("En el cuadro 124 subí la luz un 20 %", "luz", 1.2, [4134, 4135]),
                ("Alejá la cámara un 10% en todo el video", "zoom", .9, [0, v.fin]),
            ):
                with self.subTest(video=v.titulo, texto=texto):
                    h = [{"rol": "titular", "texto": texto}]
                    o = pedido.analizar(None, v, h, (), sin_modelo)
                    f = pedido.para_codex(v, o)
                    f["conversacion"] = h
                    self.assertEqual(f["ventana_ms"], ventana)
                    with patch.object(asistente.codex, "ejecutar", side_effect=sin_modelo):
                        p = asistente._plan(v, f, o, ())
                    correcciones.validar_plan(v, f, o, p)
                    self.assertEqual(p["visuales"][0][campo], factor)
                    self.assertEqual(p["visuales"][0]["aspecto"], [])

    def test_no_aplicar_ordenes_de_camara_incompletas_o_mezcladas(self):
        for texto in ("No subas la luz un 20%", "Acercá la cámara 51%", "Alejá la cámara un 30%",
                      "Subí la luz del farol un 20%", "Bajá la luz un 10% y la música",
                      "Que diga «subí la luz 10%»", "¿Podés subir la luz un 10%?"):
            self.assertIsNone(pedido.camara_local([texto]))
        v = series()[0]
        a = v.motor.plan_local([0, 100], [], camara=("zoom", 1.1))["visuales"][0]
        with self.assertRaisesRegex(ValueError, "transición"):
            v.motor.reencuadre.validar(v.episodio, [dict(a, transicion_ms=60)], v.fotogramas)

    def test_plano_completo_y_cuadro_suelto(self):
        for v in series():
            p = dict(tipos=["imagen"], desde_ms=4134, hasta_ms=None, solo_cuadro=True)
            self.assertEqual(correcciones.ventana(v, p), [4134, 4135])
            p["solo_cuadro"] = False
            desde, hasta = correcciones.ventana(v, p)
            self.assertTrue(desde <= 4133 < hasta)
            self.assertIn(desde, v.motor.cortes)

    def test_pedido_de_voz_no_envia_credenciales_al_modelo(self):
        for v in series():
            if v.agente == "ascii-ia":
                self.assertEqual(v.ficha()["intervenciones"], [])
                continue
            primera = v.ficha()["intervenciones"][0]
            p = casos.orden(tipos=["voz"], tono="alegre", lineas=[primera["id"]],
                            campos_imagen=[], desde_ms=primera["desde_ms"])
            ficha = pedido.para_codex(v, p)
            ficha["conversacion"] = [{"rol":"titular","texto":"Que la primera frase suene más alegre."}]
            plan = {"pregunta":"", "visuales":[], "dialogos":[dict(
                id=primera["id"], texto=primera["texto"], tono="alegre")]}
            with patch.object(asistente.codex,"ejecutar",return_value=plan) as modelo:
                self.assertEqual(asistente._plan(v,ficha,p,()),plan)
                modelo.assert_called_once()
            correcciones.validar_plan(v,ficha,p,plan)
            plan["dialogos"][0]["texto"] += " Otra frase."
            with self.assertRaises(ValueError):
                correcciones.validar_plan(v,ficha,p,plan)
