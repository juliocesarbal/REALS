"""Pruebas de la preparación y del reloj 3D con datos sintéticos. Sin red, GPU ni render."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from reals import edicion, motor, reencuadre
from reals.reencuadre import COMEDIA, LETRA, escena


def ajuste(**campos):
    return {"desde_ms": 72721, "hasta_ms": 76780, "zoom": 1.1, "x": 0, "y": 0, "luz": 1,
            "personaje": "ninguno", "expresion": "original", "unas": "original",
            "aspecto": [], "transicion_ms": 0, **campos}


def manicura(**campos):
    return {**ajuste(desde_ms=80055, hasta_ms=81115, zoom=1, unas="almendradas"), **campos}


def guardar(ruta, texto):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class Contrato(unittest.TestCase):
    def test_parametros_acumulados_y_solo_voz(self):
        esquema = reencuadre.ESQUEMA
        self.assertFalse(esquema["additionalProperties"])
        self.assertEqual(set(esquema["properties"]), set(esquema["required"]))
        self.assertEqual(set(ajuste()), set(esquema["properties"]))
        reencuadre.validar(COMEDIA, [], 3600)
        reencuadre.validar(COMEDIA, [ajuste(x=-.25), ajuste(personaje="sheyla", expresion="apenado"),
                                    ajuste(zoom=1.3, luz=.5, transicion_ms=2000)], 3600)
        reencuadre.validar(LETRA, [ajuste(desde_ms=59633, hasta_ms=59634, personaje="lia",
                                         expresion="normal")], 1789)

    def test_manicura_y_planes_guardados_antes_de_incorporar_unas(self):
        self.assertEqual(edicion.MANICURA, {"personaje": "Sheyla", "forma": "almendradas",
                                            "ventana_ms": [80055, 81115]})
        self.assertEqual(edicion.plano(COMEDIA, 80000), [78944, 80055])
        self.assertEqual(edicion.plano(COMEDIA, 80067), edicion.MANICURA["ventana_ms"])
        previo = ajuste()
        del previo["unas"]
        reencuadre.validar(COMEDIA, [previo, manicura()], 3600)
        self.assertNotIn("unas", previo)
        reencuadre.validar(COMEDIA, [manicura(desde_ms=80067, hasta_ms=80068)], 3600)
        del previo["expresion"]
        with self.assertRaises(ValueError):
            reencuadre.validar(COMEDIA, [previo], 3600)

    def test_manicura_rechaza_otros_planos_caras_y_formas(self):
        for datos in (
            {"desde_ms": 80000}, {"hasta_ms": 81116}, {"hasta_ms": 80056},
            {"desde_ms": 84566, "hasta_ms": 85347}, {"desde_ms": 88129, "hasta_ms": 89528},
            {"personaje": "sheyla", "expresion": "normal"}, {"transicion_ms": 1},
            {"unas": "cuadradas"}, {"unas": "original"}, {"unas": None},
        ):
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                reencuadre.validar(COMEDIA, [manicura(**datos)], 3600)
        with self.assertRaisesRegex(ValueError, "uñas"):
            reencuadre.validar(LETRA, [manicura(desde_ms=100, hasta_ms=200)], 1789)

    def test_errores_de_episodio_tiempo_valores_y_acciones_ajenas(self):
        for datos in (
            {"desde_ms": -1}, {"desde_ms": 76000.0}, {"desde_ms": False}, {"hasta_ms": 72721},
            {"hasta_ms": 120001}, {"x": float("nan")}, {"y": -.251}, {"luz": float("inf")},
            {"luz": True}, {"zoom": 1}, {"zoom": .74}, {"zoom": "1.1"}, {"zoom": None},
            {"transicion_ms": 2001}, {"hasta_ms": 72724, "transicion_ms": 2},
            {"expresion": "contento"}, {"personaje": "julio"}, {"script": "código"},
            {"personaje": "nico", "expresion": "asustado"}, {"personaje": "persona-desconocida"},
        ):
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                reencuadre.validar(COMEDIA, [ajuste(**datos)], 3600)
        for ep, lista, n in ((LETRA, [ajuste()], 1789), (LETRA, [ajuste(desde_ms=59634, hasta_ms=59635)], 1789),
                             (COMEDIA, [{}], 3600), (COMEDIA, [None], 3600), (COMEDIA, {}, 3600),
                             (LETRA, [], 1789.0), (COMEDIA, [], 1789), ("../otro", [], 1)):
            with self.subTest(ep=ep, lista=lista), self.assertRaises(ValueError):
                reencuadre.validar(ep, lista, n)

    def test_cambio_del_reproductor_impide_editar_a_ciegas(self):
        for texto in ("", "import puppeteer from 'puppeteer-core';" * 2):
            with self.assertRaises(ValueError):
                escena._navegador(texto)
        with self.assertRaises(ValueError):
            escena._adaptar_oficina("reproductor sin puntos de integración")


class Preparacion(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        for nombre in ("OUT", "WORK", "BASE"):
            self.enterContext(patch.object(motor, nombre, raiz / nombre))
        inventario = {
            "2-mundo/motor/nucleo.js": "export class Nucleo {}",
            "2-mundo/motor/abrir.mjs": "import puppeteer from 'puppeteer-core';",
            "2-mundo/motor/grabar.mjs": "const audio = ['-c:a', 'aac', '-b:a', '192k',];",
            "2-mundo/motor/pelicula.js": "    this.palabras = voz.palabras;\n    this.camara.poner(x.plan)",
            "2-mundo/sonidos/efecto.wav": "efecto simulado",
            "2-mundo/instalar.py": "no se copia",
        }
        for nombre, contenido in inventario.items():
            guardar(motor.BASE / nombre, contenido)
        huellas = {k: sha256((motor.BASE / k).read_bytes()).hexdigest() for k in inventario}
        self.enterContext(patch.object(motor, "MANIFEST", {"archivos": huellas}))
        for nombre in ("package.json", "node_modules/puppeteer-core/package.json", "sonidos/nudillo-izq.wav",
                       "sonidos/nudillo-der.wav"):
            guardar(motor.WORK / "2-mundo" / nombre, "simulado")
        self.oficina, self.aula = motor.OUT / COMEDIA / "v02", motor.OUT / LETRA / "v05"
        self.oficina.mkdir(parents=True)
        self.aula.mkdir(parents=True)
        self.ritmo = motor.OUT / COMEDIA / "v01/ritmo.json"
        guardar(self.ritmo, json.dumps({"boca": [0] * 3600, "dialogos": ["original"]}))
        self.enterContext(patch.object(motor, "ffmpeg", return_value="ffmpeg"))
        self.enterContext(patch.object(shutil, "which", return_value="node"))
        self.ejecutar = self.enterContext(patch.object(subprocess, "run"))

    def test_comedia_usa_la_escena_en_otra_carpeta_y_no_hereda_credenciales(self):
        cambios = [ajuste(personaje="sheyla", expresion="nervioso")]
        previo = self.ritmo.read_bytes()

        def ejecutar(cmd, cwd, env, **kwargs):
            self.assertEqual(cwd.parent, self.oficina)
            self.assertEqual(cmd[-4:], ["--alto", "1920", "--lote", "imagen"])
            self.assertTrue(kwargs["check"])
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertNotIn("REALS_TELEGRAM_TOKEN", env)
            self.assertNotIn("NODE_OPTIONS", env)
            self.assertEqual(env["REALS_RENDERER"], "cpu")
            self.assertFalse((cwd / "2-mundo/instalar.py").exists())
            self.assertTrue((cwd / "2-mundo/motor/nucleo.js").is_file())
            self.assertIn("REALS_MODULOS", (cwd / cmd[1]).read_text("utf-8"))
            tomas = (cwd / "produccion/motor/4-historias" / COMEDIA / "tomas.js").read_text("utf-8")
            self.assertEqual(tomas.count("instalar(window.pelicula"), 1)
            carpeta = cwd / "resultados" / COMEDIA / "v01"
            datos = escena._datos(carpeta / "ritmo.json")
            self.assertEqual(datos["ajustes"], cambios)
            self.assertEqual(datos["dialogos"], ["original"])
            guardar(carpeta / "imagen.mp4", "resultado simulado")

        self.ejecutar.side_effect = ejecutar
        with patch.dict(os.environ, OPENAI_API_KEY="ficticia", REALS_TELEGRAM_TOKEN="ficticia",
                        REALS_RENDERER="cpu", NODE_OPTIONS="no incluir"):
            ruta = reencuadre.renderizar(COMEDIA, self.oficina, cambios)
        self.assertEqual(ruta, self.oficina / "imagen.mp4")
        self.assertEqual(list(self.oficina.iterdir()), [ruta])
        self.assertEqual(self.ritmo.read_bytes(), previo)
        with self.assertRaises(ValueError):
            reencuadre.renderizar(COMEDIA, self.oficina, cambios)
        self.ejecutar.assert_called_once()

    def test_comedia_toma_el_ritmo_nuevo_sin_ediciones_visuales(self):
        editado = {"id":0, "grupos":[2, 1], "words":[["Otra", 0, .2], ["prueba", .2, .6], ["más", .6, .8]]}
        guardar(self.oficina / "ritmo.json", json.dumps({"boca": [1] * 3600, "dialogos": [editado]}))

        def ejecutar(cmd, cwd, **kwargs):
            carpeta = cwd / "resultados" / COMEDIA / "v01"
            self.assertEqual(escena._datos(carpeta / "ritmo.json")["dialogos"], [editado])
            rotulos = cwd / "produccion/motor/4-historias" / COMEDIA / "subtitulos.js"
            self.assertIn("d.grupos ?? longitudes[d.id]", rotulos.read_text("utf-8"))
            guardar(carpeta / "imagen.mp4", "simulado")

        self.ejecutar.side_effect = ejecutar
        reencuadre.renderizar(COMEDIA, self.oficina, [], renovar_dialogos=True)

    def test_aula_usa_anclas_originales_y_nueva_voz_con_efectos(self):
        cambios = [ajuste(desde_ms=0, hasta_ms=100, personaje="nico", expresion="triste")]
        anclas = escena._datos(escena.PRODUCCION / LETRA / "palabras.json")
        palabras = {"dura": anclas["dura"], "palabras": [{"p": "Otra", "a": 0, "b": .1, "frase": 1}]}
        guardar(self.aula / "palabras.json", json.dumps(palabras))
        guardar(self.aula / "voz.mp3", "voz nueva")

        def ejecutar(cmd, cwd, **kwargs):
            self.assertEqual(cmd, ["node", "2-mundo/motor/grabar.mjs", LETRA, "--alto", "1920",
                                   "--salida", "imagen.mp4"])
            carpeta = cwd / "4-historias" / LETRA
            datos = escena._datos(carpeta / "palabras.json")
            self.assertEqual(datos["anclas"], anclas["palabras"])
            self.assertEqual(datos["palabras"], palabras["palabras"])
            self.assertEqual(datos["ajustes"], cambios)
            self.assertEqual((carpeta / "voz.mp3").read_text("utf-8"), "voz nueva")
            for nombre in ("motor/pelicula-base.js", "motor/pelicula.js", "motor/reencuadre.js",
                           "motor/marcador.js", "lugares/letra.js", "sonidos/nudillo-der.wav",
                           "sonidos/nudillo-izq.wav", "sonidos/efecto.wav"):
                self.assertTrue((cwd / "2-mundo" / nombre).is_file())
            guardar(cwd / "imagen.mp4", "simulado")

        self.ejecutar.side_effect = ejecutar
        self.assertEqual(reencuadre.renderizar(LETRA, self.aula, cambios, renovar_dialogos=True),
                         self.aula / "imagen.mp4")
        self.assertEqual(escena._datos(self.aula / "palabras.json"), palabras)

    def test_ultimo_cuadro_del_aula_reutiliza_la_voz_sin_pedir_otra_toma(self):
        guardar(self.aula.parent / "voz.mp3", "voz original")
        cambios = [ajuste(desde_ms=59633, hasta_ms=59634)]

        def ejecutar(cmd, cwd, **kwargs):
            historia = cwd / "4-historias" / LETRA
            datos = escena._datos(historia / "palabras.json")
            self.assertEqual(datos["anclas"], datos["palabras"])
            self.assertEqual(datos["ajustes"], cambios)
            self.assertEqual((historia / "voz.mp3").read_text("utf-8"), "voz original")
            guardar(cwd / "imagen.mp4", "simulado")

        self.ejecutar.side_effect = ejecutar
        reencuadre.renderizar(LETRA, self.aula, cambios)
        self.ejecutar.assert_called_once()

    def test_si_aparece_otra_copia_no_se_reemplaza(self):
        final = self.oficina / "imagen.mp4"

        def ejecutar(cmd, cwd, **kwargs):
            guardar(cwd / "resultados" / COMEDIA / "v01/imagen.mp4", "nuevo")
            guardar(final, "ya guardado")

        self.ejecutar.side_effect = ejecutar
        with self.assertRaises(FileExistsError):
            reencuadre.renderizar(COMEDIA, self.oficina, [ajuste()])
        self.assertEqual(final.read_text("utf-8"), "ya guardado")

    def test_limites_de_carpeta_faltantes_y_huella_del_kit(self):
        for ruta in (self.aula, self.ritmo.parent, self.oficina / ".." / "v02", self.oficina.parent):
            with self.assertRaises(ValueError):
                reencuadre.renderizar(COMEDIA, ruta, [ajuste()])
        with self.assertRaises(ValueError):
            reencuadre.renderizar(COMEDIA, self.oficina, [], renovar_dialogos=True)
        guardar(motor.BASE / "2-mundo/motor/nucleo.js", "alterado")
        with self.assertRaisesRegex(ValueError, "kit"):
            reencuadre.renderizar(COMEDIA, self.oficina, [ajuste()])
        self.ejecutar.assert_not_called()
        self.assertFalse(list(self.oficina.iterdir()))

    def test_fallo_no_deja_un_master_ni_muestra_la_salida_del_proceso(self):
        for error in (subprocess.CalledProcessError(1, "node", stderr=b"texto privado"),
                      subprocess.TimeoutExpired("node", 7200)):
            self.ejecutar.reset_mock()
            self.ejecutar.side_effect = error
            with self.assertRaises(ValueError) as e:
                reencuadre.renderizar(COMEDIA, self.oficina, [ajuste()])
            self.ejecutar.assert_called_once()
            self.assertNotIn("privado", str(e.exception))
            self.assertFalse(list(self.oficina.iterdir()))

    def test_mano_invisible_interrumpe_la_exportacion(self):
        self.ejecutar.side_effect = subprocess.CalledProcessError(
            1, "node", stderr=b"La mano de Sheyla no aparece en el intervalo elegido. texto privado")
        with self.assertRaisesRegex(ValueError, "^La mano de Sheyla no aparece en el intervalo elegido\\.$"):
            reencuadre.renderizar(COMEDIA, self.oficina, [manicura()])
        self.assertFalse(list(self.oficina.iterdir()))


@unittest.skipUnless(shutil.which("node"), "Se necesita Node para la cámara simulada")
class Reloj(unittest.TestCase):
    def ejecutar(self, programa, verificar=False):
        cmd = ["node", "--input-type=module", *(["--check"] if verificar else []), "-"]
        subprocess.run(cmd, input=programa, encoding="utf-8", check=True, timeout=15,
                       env={k: v for k, v in os.environ.items() if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR"}})

    def test_sintaxis_de_la_comedia_adaptada(self):
        with TemporaryDirectory() as carpeta:
            raiz = Path(carpeta).resolve()
            guardar(raiz / "ritmo.json", json.dumps({"boca": [0] * 3600, "dialogos": ["ensayo"]}))
            cmd, _ = escena._oficina(raiz, raiz, [manicura()])
            self.ejecutar((raiz / cmd[0]).read_text("utf-8"), verificar=True)
            tomas = raiz / "produccion/motor/4-historias" / COMEDIA / "tomas.js"
            self.ejecutar(tomas.read_text("utf-8"), verificar=True)
            self.ejecutar(tomas.with_name("manicura.js").read_text("utf-8"), verificar=True)
            self.assertIn("prepararManicura(T,sal)", tomas.read_text("utf-8"))
            self.ejecutar(tomas.with_name("subtitulos.js").read_text("utf-8"), verificar=True)
            pantalla = tomas.with_name("pantalla.js").read_text("utf-8")
            self.ejecutar(pantalla, verificar=True)
            self.assertIn("registrarMensajes(data.dialogos)", tomas.read_text("utf-8"))
            for i, marca in ((5, "23.76"), (6, "25.66"), (8, "30.05"), (9, "32.16")):
                self.assertIn(f"item({i},{marca},", pantalla)
            self.assertIn("globo(c,24,", pantalla)

    def test_telefono_refleja_solo_las_frases_editadas_y_conserva_los_saltos_originales(self):
        programa = (escena.ADAPTADOR / "mensajes.js").read_text("utf-8")
        self.ejecutar(programa + """
        import assert from 'node:assert/strict';
        const c={save(){},restore(){},measureText(t){return {width:t.length*22}}};
        const frase=(id,texto)=>({id, words:texto.split(' ').map(p=>[p,0,1])});
        const foto=['Para completar tu','reclamo, adjuntá una','foto del problema.'];
        const cajas=['Me faltan dos cajas.'];
        const cambio='En esta entrega faltan tres cajas nuevas.';
        const instruccion='Antes de continuar, sacá una fotografía de la caja extraviada.';
        registrarMensajes([frase(5,cambio),frase(6,cajas[0]),frase(24,foto.join(' '))]);
        assert.equal(globo(c,5,cajas).join(' '),cambio);
        assert.equal(globo(c,5,cajas).length,2);
        assert.strictEqual(globo(c,6,cajas),cajas);
        assert.strictEqual(globo(c,24,foto),foto);
        registrarMensajes([frase(24,instruccion)]);
        assert.equal(globo(c,24,foto).join(' '),instruccion);
        assert.equal(globo(c,24,foto).length,3);
        assert.strictEqual(globo(c,5,cajas),cajas);
        """)

    def test_ajustes_solo_en_el_plano_o_cuadro_indicado_con_reinicio_de_camara(self):
        programa = (escena.ADAPTADOR / "reencuadre.js").read_text("utf-8")
        ajustes = [ajuste(x=.125, y=-.125), ajuste(desde_ms=75000, hasta_ms=75001, zoom=1.25, luz=1.4,
                                                  personaje="sheyla", expresion="sorprendido"),
                   ajuste(desde_ms=33, hasta_ms=34, zoom=.8)]
        self.ejecutar(programa + "\nconst ajustes = " + json.dumps(ajustes) + ";\n" + """
        import assert from 'node:assert/strict';
        const actor = {raiz:{visible:true}, poner(v){this.ultimo=v}};
        const cam = {zoom:1,aspect:9/16,view:null,updateProjectionMatrix(){},
                     setViewOffset(w,h,x,y){this.view=[x,y]}};
        const n = {ancho:1080, alto:1920, camera:cam, renderer:{toneMappingExposure:2},
                   render(){return [cam.zoom,cam.view,this.renderer.toneMappingExposure,actor.ultimo]}};
        const p = {en(){actor.poner({cara:'normal',boca:.3});return n.render()}};
        instalar(p,n,{sheyla:actor},ajustes,3600);
        const base = [1,null,2,{cara:'normal',boca:.3}];
        assert.deepEqual(p.en(2181/30),base);
        assert.deepEqual(p.en(2182/30),[1.1,[135,240],2,base[3]]);
        assert.deepEqual(p.en(75),[1.25,[135,240],2.8,{cara:'sorprendido',boca:.3}]);
        assert.deepEqual(p.en(2251/30),[1.1,[135,240],2,base[3]]);
        assert.deepEqual(p.en(2304/30),base);
        assert.deepEqual(p.en(1/30),base);
        assert.equal(p.en(0)[0],.8);
        assert.deepEqual(p.en(3599/30),base);
        assert.deepEqual([cam.zoom,cam.view,n.renderer.toneMappingExposure],[1,null,2]);
        """)

    def test_solo_los_32_cuadros_de_la_primera_lima_llevan_unas_almendradas(self):
        programa = (escena.ADAPTADOR / "reencuadre.js").read_text("utf-8")
        cambios = [manicura(), ajuste(desde_ms=80055, hasta_ms=81115, zoom=1, luz=1.1)]
        self.ejecutar(programa + "\nconst ajustes = " + json.dumps(cambios) + ";\n" + """
        import assert from 'node:assert/strict';
        let forma, visible, ocultar = false;
        const n = {camera:{zoom:1,view:null},renderer:{toneMappingExposure:1},
                   render(){return [forma,this.renderer.toneMappingExposure]}};
        const p = {en(t){
          visible = !ocultar && ((t>=80.055 && t<81.115) || (t>=84.566 && t<85.347)
                                 || (t>=88.129 && t<89.528));
          return n.render();
        }};
        instalar(p,n,{},ajustes,3600,nombre=>{
          forma = nombre;
          return visible && nombre==='almendradas';
        });
        for (let i=0; i<3600; i++) {
          const esperado = i>=2402 && i<=2433 ? ['almendradas',1.1] : ['original',1];
          assert.deepEqual(p.en(i/30),esperado);
        }
        assert.deepEqual(p.en(80.5),['almendradas',1.1]);
        assert.deepEqual(p.en(84.7),['original',1]);
        ocultar = true;
        assert.throws(()=>p.en(80.5), /La mano de Sheyla no aparece/);
        assert.equal(n.renderer.toneMappingExposure,1);
        """)

    def test_cara_invisible_interrumpe_la_revision_y_restauran_los_parametros(self):
        programa = (escena.ADAPTADOR / "reencuadre.js").read_text("utf-8")
        cambios = [ajuste(desde_ms=0, hasta_ms=34, personaje="sheyla", expresion="contento")]
        self.ejecutar(programa + "\nconst ajustes = " + json.dumps(cambios) + ";\n" + """
        import assert from 'node:assert/strict';
        const actor={raiz:{visible:false},poner(){}};
        const cam={zoom:1,view:null,aspect:9/16,setViewOffset(){},updateProjectionMatrix(){}};
        const n={ancho:1080,alto:1920,camera:cam,renderer:{toneMappingExposure:1},render(){}};
        const p={en(){actor.poner({cara:'normal'});n.render()}};
        instalar(p,n,{sheyla:actor},ajustes,1);
        assert.throws(()=>p.en(0), /personaje/);
        assert.equal(cam.zoom,1);
        """)

    def test_palabra_nueva_no_desplaza_cortes_ni_acciones_preexistentes(self):
        adaptador = (escena.ADAPTADOR / "pelicula.js").read_text("utf-8")
        self.ejecutar(adaptador, verificar=True)
        # La clase base sintética comprueba ambos métodos, incluida una consulta anidada.
        self.ejecutar("""
        import assert from 'node:assert/strict';
        function instalar(){}
        class Base {
          constructor(m,g,voz){
            this.voz=voz;this.palabras=voz.palabras;this.dura=59.631;
            this.corte=this._cuando();this.gesto=this._en();
          }
          _cuando(){return this.palabras[0]}
          _en(){return this.palabras[0]+this._cuando()}
        }
        """ + adaptador[adaptador.index("export class Pelicula"):] + """
        const peli=new Pelicula({}, {}, {anclas:['antes'],palabras:['ahora'],cuadros:1789});
        assert.equal(peli.corte,'antes');
        assert.equal(peli.gesto,'antesantes');
        assert.deepEqual(peli.palabras,['ahora']);
        """)
