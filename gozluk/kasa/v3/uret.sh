#!/bin/bash
# Bütün çıktıları yeniden üretir: STL'ler, cam.svg, cam_cc0.svg, görseller (xvfb-run gerekir).
#   ./uret.sh          hepsi
#   ./uret.sh stl      yalnız STL + SVG
set -e; cd "$(dirname "$0")"; O="openscad -q"
st(){ $O -o "stl/$1.stl" -D "part=\"$2\"" "${@:3}" gozluk.scad; echo "stl/$1.stl"; }
mkdir -p stl
st cerceve cerceve; st cerceve_v22 cerceve -D stil=22; st cerceve_v26 cerceve -D stil=26; st cerceve_v29 cerceve -D stil=29
st sag_sap sag_sap; st sol_sap sol_sap; st remi_nokta remi_nokta
svg(){ $O -o $1.svg -D "part=\"$2\"" gozluk.scad
  sed -i 's/stroke="black" fill="lightgray" stroke-width="0.5"/stroke="#ff0000" fill="none" stroke-width="0.1"/; s#<title>OpenSCAD Model</title>#<title>'"$1"' (mm, gozluk.scad)</title>#' $1.svg; echo $1.svg; }
svg cam cam; svg cam_cc0_ham lens_cc0
[ "$1" = "stl" ] && exit 0
p(){ xvfb-run -a -s "-screen 0 1920x1080x24" $O -o "$1" -D "part=\"$2\"" --imgsize=$3 --colorscheme=Tomorrow --camera=$4 "${@:5}" gozluk.scad; echo "$1"; }
p montaj_on.png   montaj  1600,800  0,0,10,90,0,180,250 --projection=o
p render_3d.png   montaj  1600,1000 0,0,0,62,0,215,330 --autocenter
p katli.png       katli   1600,1000 0,0,0,55,0,200,300 --autocenter
p kamera_kose.png montaj  1200,900  62,0,12,80,0,200,70
p mentese.png     katli   1200,900  60,-8,0,60,0,-25,90
p logo_sol.png    montaj  1200,600  -70,-40,0,90,0,-90,90
