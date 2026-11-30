#!/bin/sh
# Regenera los STL y las vistas del manual de ensamble. Requiere openscad (y xvfb-run sin pantalla).
set -e
cd "$(dirname "$0")"
run() { if [ -z "$DISPLAY" ] && command -v xvfb-run >/dev/null; then xvfb-run -a openscad "$@"; else openscad "$@"; fi; }
for p in carro cubo base_clamp clamp_correa polea_gt2 soporte_motor soporte_encoder_x pata pata_home soporte_motor_home soporte_encoder_pata; do
  run -D "parte=\"$p\"" -o "stl/$p.stl" pendulo.scad
done
img=../docs/img/ensamble
# paso, rotación x y z de la cámara, tamaño, distancia (vacía = ajustar a la pieza)
for v in "1 70 205 1400,1000" "2 70 25 1400,1000" "3 70 25 1400,1000" "4 65 210 1400,1000" "5 65 200 1400,1000" "6 75 30 1400,1000" "7 60 205 1800,1000 1350" "8 75 210 1000,1200" "9 60 205 1800,1000 1350"; do
  set -- $v
  vista=--viewall; [ -n "$5" ] && vista=""
  run -D "paso=$1" -o "$img/paso0$1.png" --imgsize=$4 $vista --autocenter --colorscheme=Tomorrow \
      --camera=0,0,0,$2,0,$3,${5:-0} ensamble.scad
done
