#!/bin/sh
# para probar sin molestar: abre la ISO en PPSSPP en el escritorio 9, sin foco, sin sonido, sin mando y con el control remoto activado
R="$(cd "$(dirname "$0")/.." && pwd)"; C="$HOME/.var/app/org.ppsspp.PPSSPP/config/ppsspp/PSP/SYSTEM/ppsspp.ini"
cp "$R/herramientas/ppsspp.ini" "$C"
O="nice -n 10 flatpak run --user --nodevice=all --device=dri org.ppsspp.PPSSPP ${1:-$R/salida/Brave_Story_ES.iso}"
hyprctl eval "hl.dispatch(hl.dsp.exec_cmd('$O', { workspace = '9 silent' }))"
