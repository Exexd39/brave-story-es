#!/bin/sh
# Abre el editor de Brave Story en el navegador.
exec python3 "$(dirname "$0")/editor.py" "$@"
