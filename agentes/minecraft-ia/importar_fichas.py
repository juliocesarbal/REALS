"""Copiar la referencia editorial pública de Roblox a Minecraft."""
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[1]
ROBLOX = RAIZ / "agentes" / "roblox-ia"
DESTINO = BASE / "investigacion" / "roblox" / "fichas"


def importar():
    prefijo = (ROBLOX / "fichas").relative_to(RAIZ).as_posix()
    listados = subprocess.check_output(
        ["git", "ls-files", "-z", "--", prefijo], cwd=RAIZ,
    ).decode("utf-8").split("\0")
    total = 0
    for nombre in filter(None, listados):
        origen = RAIZ / nombre
        if origen.suffix not in {".md", ".json", ".tsv", ".csv"}:
            continue
        destino = DESTINO / origen.relative_to(ROBLOX / "fichas")
        destino.parent.mkdir(parents=True, exist_ok=True)
        if origen.suffix == ".md":
            datos = origen.read_text(encoding="utf-8-sig")

            def enlace(m):
                ruta, ancla = m[1], m[2] or ""
                apuntado = (origen.parent / ruta).resolve()
                if not apuntado.is_relative_to(ROBLOX) or apuntado.is_relative_to(ROBLOX / "fichas"):
                    return m[0]
                relativos = [".."] * len(destino.parent.relative_to(RAIZ).parts)
                relativo = "/".join(relativos + list(apuntado.relative_to(RAIZ).parts))
                return "](" + quote(relativo, safe="/") + ancla + ")"

            datos = re.sub(r"\]\(((?:\.\.?/)[^#():\s]+)(#[^\s)]*)?\)", enlace, datos)
            destino.write_text(datos, encoding="utf-8", newline="\n")
        else:
            destino.write_bytes(origen.read_bytes())
        total += 1
    return total


if __name__ == "__main__":
    print(f"{importar()} archivos editoriales importados.")
