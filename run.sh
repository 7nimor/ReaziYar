#!/usr/bin/env bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$ROOT/.tkdeps/usr/lib/python3.12:$ROOT/.tkdeps/usr/lib/python3.12/lib-dynload:${PYTHONPATH:-}"
export LD_LIBRARY_PATH="$ROOT/.tkdeps/usr/lib/x86_64-linux-gnu:$ROOT/.tkdeps/usr/lib:${LD_LIBRARY_PATH:-}"
export TCL_LIBRARY="$ROOT/.tkdeps/usr/share/tcltk/tcl8.6"
export TK_LIBRARY="$ROOT/.tkdeps/usr/share/tcltk/tk8.6"
cd "$ROOT"
exec "$ROOT/.venv/bin/python" "$ROOT/main.py" "$@"
