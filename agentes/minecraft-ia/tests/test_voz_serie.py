"""Locución de serie con marcas, señal y sesiones simuladas."""
from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import numpy as np


BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
produccion = import_module("agentes.minecraft-ia.reals.lotes.produccion")
voz = import_module("agentes.minecraft-ia.reals.lotes.voz")
TEXTO = "La linterna vuelve a casa."
TRABAJO_VOZ = dict(flow_id="flujo-ficticio", node_id="voz", session_ids=["toma-ficticia"])
TRABAJO_TRANSCRIPCION = dict(flow_id="flujo-ficticio", node_id="marcas", session_ids=["texto-ficticio"])


def tiempos(texto, *, paso=.39, paso_gancho=None):
    t = 0.
    marcas = []
    for i, palabra in enumerate(texto.split()):
        largo = paso_gancho if paso_gancho is not None and i < len(TEXTO.split()) else paso
        marcas.append(dict(text=palabra, type="word", start=t, end=t+largo-.02))
        t += largo
    return marcas


def una_toma(base):
    carpeta = base/"toma"
    carpeta.mkdir()
    (carpeta/"toma.mp3").write_bytes(b"marcador de una toma existente, sin audio")
    perfil = base/"recursos"/"privados"/"el-ultimo-farol"/"v02"/"voces.json"
    perfil.parent.mkdir(parents=True)
    voz.escribir(perfil, {"brian":{"voz_id":"ficticia"}})
    return carpeta


def respuesta_voz(*, inline, truncado=False):
    return {"media":[dict(kind="audio", voice={"voice_id":"ficticia"}, model_id="eleven_v4",
                         words=inline, words_truncated=truncado)]}


def episodio():
    escenas = [dict(voz=" ".join(["voz"]*28), lugar="aldea", accion="mirar", objeto="suelo")
               for _ in range(8)]
    escenas[0]["voz"] = f"{TEXTO} " + " ".join(["voz"]*23)
    return dict(gancho=TEXTO, escenas=escenas, concepto={"mecanica":"resonancia", "retorno":7})


class VozDeSerie(unittest.TestCase):
    def test_inline_truncada_o_incompleta_recupera_unica_transcripcion(self):
        buenas = tiempos(TEXTO)
        for truncado, inline in ((True, buenas), (False, buenas[:2])):
            with self.subTest(truncado=truncado), TemporaryDirectory() as tmp:
                base = Path(tmp)
                carpeta = una_toma(base)
                sesion = MagicMock()
                sesion.llamar.side_effect = [TRABAJO_VOZ, TRABAJO_TRANSCRIPCION]
                respuesta = respuesta_voz(inline=inline, truncado=truncado)
                sesion.estado.side_effect = [respuesta, voz.FalloMCP("Pendiente"),
                                            respuesta, {"transcripts":[{"words":buenas}]}]
                with patch.object(voz, "SesionLarga") as conectar:
                    conectar.return_value.__enter__.return_value = sesion
                    with self.assertRaisesRegex(voz.FalloMCP, "Pendiente"):
                        voz.locucion(base, carpeta, TEXTO)
                    _, marcas = voz.locucion(base, carpeta, TEXTO)
                    self.assertEqual(voz.locucion(base, carpeta, TEXTO)[1], marcas)
                self.assertEqual(marcas, buenas)
                self.assertEqual([c.args[0] for c in sesion.llamar.call_args_list],
                                 ["creative_generate_speech", "creative_transcribe_audio"])
                self.assertEqual(sesion.estado.call_args.args, (TRABAJO_TRANSCRIPCION,))

    def test_reserva_sin_acuse_no_se_repite(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            carpeta = una_toma(base)
            sesion = MagicMock()
            sesion.llamar.side_effect = [TRABAJO_VOZ, voz.FalloMCP("Sin respuesta")]
            sesion.estado.return_value = respuesta_voz(inline=[], truncado=True)
            with patch.object(voz, "SesionLarga") as conectar:
                conectar.return_value.__enter__.return_value = sesion
                with self.assertRaisesRegex(voz.FalloMCP, "Sin respuesta"):
                    voz.locucion(base, carpeta, TEXTO)
                with self.assertRaisesRegex(voz.FalloMCP, "sin confirmar"):
                    voz.locucion(base, carpeta, TEXTO)
            solicitud = voz.leer(carpeta/"solicitud-voz.json")
            self.assertIs(solicitud["transcripcion_reservada"], True)
            self.assertNotIn("transcripcion", solicitud)
            self.assertEqual(sesion.llamar.call_count, 2)

    def test_marcas_inline_completas_evitan_la_transcripcion(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            carpeta = una_toma(base)
            sesion = MagicMock()
            sesion.llamar.return_value = TRABAJO_VOZ
            marcas = tiempos(TEXTO)
            sesion.estado.return_value = respuesta_voz(inline=marcas)
            with patch.object(voz, "SesionLarga") as conectar:
                conectar.return_value.__enter__.return_value = sesion
                self.assertEqual(voz.locucion(base, carpeta, TEXTO)[1], marcas)
            self.assertEqual(sesion.llamar.call_count, 1)

    def test_transcripcion_confirmada_incompatible_se_propaga_para_apartar(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            carpeta = una_toma(base)
            sesion = MagicMock()
            sesion.llamar.side_effect = [TRABAJO_VOZ, TRABAJO_TRANSCRIPCION]
            sesion.estado.side_effect = [respuesta_voz(inline=[]),
                                         {"transcripts":[{"words":tiempos("Otra frase") }]}]
            with patch.object(voz, "SesionLarga") as conectar:
                conectar.return_value.__enter__.return_value = sesion
                with self.assertRaises(voz.AlineacionIncompatible):
                    voz.locucion(base, carpeta, TEXTO)
            self.assertTrue((carpeta/"toma.mp3").is_file())
            self.assertEqual(voz.leer(carpeta/"solicitud-voz.json")["transcripcion"],
                             TRABAJO_TRANSCRIPCION)
            with patch.object(produccion, "fondo", return_value=Path("pista-ficticia")), \
                 patch.object(produccion.pistas, "comprobar_corte"), \
                 patch.object(produccion, "locucion",
                              side_effect=voz.AlineacionIncompatible("Toma confirmada incompatible.")):
                with self.assertRaises(produccion.TomaIncompatible):
                    produccion.producir(base, "capitulo", episodio(), base, "pista-ficticia")

    def test_acelera_solo_la_primera_escena_y_conserva_sincronia(self):
        ficha = episodio()
        texto = " ".join(e["voz"] for e in ficha["escenas"])
        marcas = tiempos(texto, paso_gancho=.51)
        hz = produccion.montaje.HZ
        inicio_pico = round(marcas[4]["start"]*hz)
        audio = np.full((round((marcas[-1]["end"]+.2)*hz), 1), .05, dtype=np.float32)
        audio[inicio_pico:inicio_pico+480] = .15
        audio.flags.writeable = False

        def remuestrear(tramo, velocidad):
            indices = np.minimum((np.arange(round(len(tramo)/velocidad))*velocidad).astype(int),
                                 len(tramo)-1)
            return tramo[indices]

        with patch.object(produccion.montaje, "pcm", return_value=audio), \
             patch.object(produccion.montaje, "ajustar", side_effect=remuestrear) as ajustar:
            salida, acciones, datos, _ = produccion.entorno_voz(Path("toma-ficticia"), marcas, ficha)
        velocidades = [c.args[1] for c in ajustar.call_args_list]
        self.assertEqual(len(velocidades), 8)
        self.assertLess(velocidades[1], velocidades[0])
        self.assertLessEqual(velocidades[0], min(1.25, velocidades[1]*1.15))
        self.assertEqual(velocidades[1:], [velocidades[1]]*7)
        self.assertEqual(salida.shape, (120*hz, 1))
        self.assertAlmostEqual(np.argmax(salida[:, 0])/hz, datos["palabras"][4]["start"], places=3)
        self.assertLessEqual(acciones[0]["fin_gancho"], 3)
        self.assertEqual(acciones[0]["fin_gancho"], datos["palabras"][4]["end"])
        self.assertEqual([i for i, escena in enumerate(acciones) if escena["activar"]], [0, 6])
        self.assertEqual(acciones[-1]["fin"], 120)

    def test_gancho_y_duracion_irrecuperables_conservan_la_toma(self):
        ficha = episodio()
        texto = " ".join(e["voz"] for e in ficha["escenas"])
        for marcas, motivo in ((tiempos(texto, paso_gancho=1), "gancho excede"),
                               (tiempos(texto, paso=.26), "fuera del margen")):
            with self.subTest(motivo=motivo):
                audio = np.broadcast_to(np.float32(.05),
                                        (round((marcas[-1]["end"]+.2)*produccion.montaje.HZ), 1))
                with patch.object(produccion.montaje, "pcm", return_value=audio), \
                     patch.object(produccion.montaje, "ajustar") as ajustar:
                    with self.assertRaisesRegex(produccion.TomaIncompatible, motivo):
                        produccion.entorno_voz(Path("toma-ficticia"), marcas, ficha)
                ajustar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
