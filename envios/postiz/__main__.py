"""Postiz autoalojado para la serie de Minecraft. Ninguna orden de este módulo publica."""
import argparse
import sys

from . import configuracion as cfg, mcp
from .cliente import ErrorPostiz


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    acciones = parser.add_subparsers(dest="accion", required=True)
    alta = acciones.add_parser("activar", help="Vincular los tres canales, verificar el MCP y habilitar Aprobar.")
    alta.add_argument("--url", required=True, help="URL HTTPS del backend terminada en /api.")
    acciones.add_parser("comprobar", help="Consultar los canales y el MCP sin cargar ni publicar archivos.")
    acciones.add_parser("pausar", help="Mantener la revisión privada, la clave y los recibos.")
    args = parser.parse_args(argv)
    if args.accion == "pausar":
        cfg.pausar()
        print("Postiz en pausa. Una petición que ya salió del VPS puede completarse.")
        return
    alta = args.accion == "activar"
    if alta:
        perfil = cfg.configurar(args.url)
    else:
        perfil, _ = cfg.conectar()
    for red in cfg.REDES:
        print(cfg.NOMBRES[red], "·", perfil["canales"][red]["nombre"])
    cantidad = mcp.comprobar(perfil, registrar=alta)
    print(f"Codex · MCP postiz conectado · {cantidad} herramientas disponibles.")
    if alta:
        cfg.activar(perfil)
    if cfg.habilitado():
        print("Aprobar una nueva tarjeta de publicación solicita el envío inmediato a los tres canales.")
    else:
        print("Publicación en pausa.")
    print("No se inició ningún servicio ni se envió contenido.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (ErrorPostiz, ValueError) as exc:
        codigo = getattr(exc, "codigo", None)
        sys.exit(f"Postiz · HTTP {codigo}. Revisá el acceso al backend." if codigo else str(exc))
    except (Exception, KeyboardInterrupt) as exc:
        sys.exit(f"Verificación pendiente · {type(exc).__name__}. Revisá el perfil y la clave del usuario.")
