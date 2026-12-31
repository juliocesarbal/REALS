#!/bin/sh
set -eu

case "${1:-}" in
    manana|mediodia|tarde|piloto) ;;
    *) printf '%s\n' 'Indicá manana, mediodia, tarde o piloto.' >&2; exit 2 ;;
esac

turno=$1
shift
agente=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
raiz=$(CDPATH= cd -- "$agente/../.." && pwd -P)
export PATH="$HOME/.local/bin:$HOME/bin:$PATH"
export PYTHONUNBUFFERED=1
export PYTHONUTF8=1
python_reals=${REALS_MINECRAFT_PYTHON:-"$raiz/.venv/bin/python"}
cd "$raiz"
if [ ! -x "$python_reals" ]; then
    printf '%s\n' 'Falta el Python configurado para Minecraft IA.' >&2
    exit 2
fi
exec "$python_reals" -B "$agente/lote.py" --turno "$turno" "$@"
