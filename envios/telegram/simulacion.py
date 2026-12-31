"""Ejercicio reproducible de las validaciones editoriales sin operaciones externas."""
from importlib import import_module

from reals import correcciones
from . import pedido


def demostrar():
    print("Simulación local · respuestas de ejemplo · sin claves, red, render ni envíos.")
    motor = import_module(correcciones.MOTORES["roblox-ia"])
    comedia, aula = motor.ORIGINALES
    texto = "En el minuto 1, segundo 15 no me gustó esa parte."
    pregunta = "¿Querés modificar el encuadre, la expresión de Sheyla o la frase que dice?"
    historial = [{"rol": "titular", "texto": texto}]
    vacio = dict(accion="preguntar", texto=pregunta, tipos=[], desde_ms=None, hasta_ms=None,
                 solo_cuadro=False, lineas=[], campos_imagen=[], caras=[], tono="")
    print("Titular ·", texto)
    try:
        pedido.analizar(None, comedia, historial, (), lambda *_: vacio)
    except pedido.Pregunta as duda:
        print("Asistente ·", duda)
        historial.append({"rol": "asistente", "texto": str(duda)})
    else:
        raise ValueError("Faltó aclarar el alcance.")

    instruccion = "Acercá la cámara un 8 % solo en ese plano de Sheyla."
    historial.append({"rol": "titular", "texto": instruccion})
    decision = dict(vacio, accion="editar", texto=instruccion, tipos=["imagen"], desde_ms=75000,
                    campos_imagen=["zoom"])
    orden = pedido.analizar(None, comedia, historial, (), lambda *_: decision)
    ficha = pedido.para_codex(comedia, orden)
    desde, hasta = ficha["ventana_ms"]
    visual = dict(desde_ms=desde, hasta_ms=hasta, zoom=1.08, x=0, y=0, luz=1,
                  personaje="ninguno", expresion="original", transicion_ms=180)
    correcciones.validar_plan(comedia, ficha, orden, dict(pregunta="", visuales=[visual], dialogos=[]))
    print("Titular ·", instruccion)
    print(f"Plan válido · {comedia.titulo} V1 · cuadro {ficha['cuadro_indice_cero']} · plano {desde}–{hasta} ms.")

    frase = next(x for x in ficha["intervenciones"] if x["id"] == 18)
    casos = [("voz", "En 01:15, que Sheyla hable más tranquila.", frase["texto"], "tranquilo"),
             ("guion", "En 01:15, que Sheyla diga «Ya casi termino, me quedan unos detalles».",
              "Ya casi termino, me quedan unos detalles.", "original")]
    for tipo, instruccion, linea, tono in casos:
        decision = dict(decision, texto=instruccion, tipos=[tipo], lineas=[18], campos_imagen=[],
                        tono=tono if tipo == "voz" else "")
        historia = [{"rol": "titular", "texto": instruccion}]
        orden = pedido.analizar(None, comedia, historia, (), lambda *_: decision)
        ajuste = dict(id=18, texto=linea, tono=tono)
        plan = dict(pregunta="", visuales=[], dialogos=[ajuste])
        correcciones.validar_plan(comedia, ficha, orden, plan)
        print(f"Plan de {tipo} válido · {frase['personaje']} · intervención 18 · {linea}")
        print(f"  Codex → MCP de ElevenLabs · tono {tono} · toma simulada.")
    try:
        pedido.analizar(None, aula, historial[:1], (), lambda *_: vacio)
    except pedido.Pregunta as duda:
        print("Otra revisión ·", duda)
    else:
        raise ValueError("No se detectó la marca fuera de tiempo.")

    historia = [{"rol": "titular", "texto": "Minuto 1.20, cuando Sheyla está limando."},
                {"rol": "asistente", "texto": "¿Qué detalle de la mano querés cambiar?"},
                {"rol": "titular", "texto": "Que las uñas de Sheyla sean almendradas."}]
    orden = pedido.analizar(None, comedia, historia, (), lambda *_: vacio)
    ficha = pedido.para_codex(comedia, orden)
    desde, hasta = ficha["ventana_ms"]
    ajuste = dict(visual, desde_ms=desde, hasta_ms=hasta, zoom=1, transicion_ms=0, unas="almendradas")
    correcciones.validar_plan(comedia, ficha, orden, dict(pregunta="", visuales=[ajuste], dialogos=[]))
    print(f"Plan válido · {orden['texto']} Cuadro {ficha['cuadro_indice_cero']} · plano {desde}–{hasta} ms.")

    for texto, aclaracion in [
            ("Mejorá las salteñas en todos los frames donde aparecen.", "Sí, todas las salteñas."),
            ("Quiero que le cambies el color del pelo a Julio por negro.", "Todo el video porfavor."),
            ("Mejorá todas las salteñas y poné el pelo de Julio negro.", "Todas las apariciones.")]:
        historia = [{"rol": "titular", "texto": texto}, {"rol": "asistente", "texto": "¿En qué instante?"},
                    {"rol": "titular", "texto": aclaracion}]
        orden = pedido.analizar(None, comedia, historia[:1], (), lambda *_: vacio)
        if orden != pedido.analizar(None, comedia, historia, (), lambda *_: vacio):
            raise ValueError("Se perdió el alcance en la aclaración.")
        ficha = pedido.para_codex(comedia, orden)
        if ficha["ventana_ms"] != [0, comedia.fin]:
            raise ValueError("El ajuste global no abarca toda la revisión.")
        ajuste = dict(visual, desde_ms=0, hasta_ms=comedia.fin, zoom=1, transicion_ms=0,
                      unas="original", aspecto=orden["aspecto"])
        correcciones.validar_plan(comedia, ficha, orden, dict(pregunta="", visuales=[ajuste], dialogos=[]))
        print(f"Plan válido · {orden['texto']} Duración {comedia.fin} ms.")

    def sin_modelo(*args):
        raise ValueError("La sugerencia de Responder requiere interpretación externa.")

    for v in correcciones.originales():
        if not v.edicion:
            continue
        historia = [{"rol": "titular", "texto": v.ejemplo}]
        orden = pedido.analizar(None, v, historia, (), sin_modelo)
        ficha = pedido.para_codex(v, orden)
        plan = v.motor.plan_local(ficha["ventana_ms"], orden["aspecto"])
        correcciones.validar_plan(v, ficha, orden, plan)
        print(f"Responder · {v.titulo} V{v.version} · {v.ejemplo} · plan válido.")
