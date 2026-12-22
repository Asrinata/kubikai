#!/bin/bash
# Bütün çıktıları yeniden üretir: STL'ler, cam.svg, görseller (xvfb-run gerekir).
#   ./uret.sh          hepsi          ./uret.sh stl      yalnız STL + SVG
set -e; cd "$(dirname "$0")"; O="openscad -q"; mkdir -p stl; pids=()
for p in cerceve sag_sap sag_kapak sol_sap sol_kapak kamera_kapagi remi_nokta; do $O -o stl/$p.stl -D "part=\"$p\"" gozluk.scad & pids+=($!); done
for i in "${pids[@]}"; do wait $i; done; ls stl
$O -o cam.svg -D 'part="cam"' gozluk.scad
sed -i 's/stroke="black" fill="lightgray" stroke-width="0.5"/stroke="#ff0000" fill="none" stroke-width="0.1"/; s#<title>OpenSCAD Model</title>#<title>cam (mm, gozluk.scad)</title>#' cam.svg
[ "$1" = "stl" ] && exit 0
Y=$(mktemp -d); cp stl/cerceve.stl $Y/; pids=()
for p in sag sagk sol solk; do $O -o $Y/$p.stl -D "part=\"y_$p\"" gozluk.scad & pids+=($!); done
for i in "${pids[@]}"; do wait $i; done
p(){ xvfb-run -a -s "-screen 0 1920x1200x24" $O -o "$1.png" -D "g=\"$2\"" -D "d=\"$Y\"" --imgsize=$3 --colorscheme=Tomorrow --camera=$4 "${@:5}" gorunum.scad; echo "$1.png"; }
p onden   montaj  1600,700  0,0,-3,90,0,180,230 --projection=o
p yandan  montaj  1600,700  0,-60,0,90,0,90,230 --projection=o
p capraz  montaj  1600,1000 0,-55,0,65,0,215,400
p katli   montaj  1600,1000 0,-8,0,55,0,25,330 -D aR=90 -D aL=76
p sag_ic  sag_ic  1600,800  60,-18,0,0,0,0,260 --projection=o
p sol_ic  sol_ic  1600,800  60,-18,0,0,0,0,260 --projection=o
p arka    arka    1600,800  0,0,0,75,0,12,330
p mentese mentese 1300,900  62,-12,11,25,0,-10,95 -D aR=60
rm -rf "$Y"
