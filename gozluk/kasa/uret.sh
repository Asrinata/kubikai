#!/bin/bash
# Bütün çıktıları yeniden üretir: STL'ler, cam.svg, pcb_sinir.svg, görseller (xvfb-run gerekir).
#   ./uret.sh          hepsi
#   ./uret.sh stl      yalnız STL + SVG
set -e; cd "$(dirname "$0")"; O="openscad -q"
st(){ $O -o "stl/$1.stl" -D "part=\"$2\"" "${@:3}" gozluk.scad; echo "stl/$1.stl"; }
mkdir -p stl
st cerceve cerceve; st cerceve_v22 cerceve -D stil=22; st cerceve_v26 cerceve -D stil=26; st cerceve_v29 cerceve -D stil=29
st sag_sap sag_sap; st sag_kapak sag_kapak
st kamera_kapsul kamera_kapsul; st kamera_kapsul_120 kamera_kapsul -D kamTip=120; st kamera_kapsul_160 kamera_kapsul -D kamTip=160
st sol_sap sol_sap; st sol_kapak sol_kapak; st remi_nokta remi_nokta
for f in cam pcb_sinir; do
  $O -o $f.svg -D "part=\"$f\"" gozluk.scad
  sed -i 's/stroke="black" fill="lightgray" stroke-width="0.5"/stroke="#ff0000" fill="none" stroke-width="0.1"/; s#<title>OpenSCAD Model</title>#<title>'"$f"' (mm, gozluk.scad)</title>#' $f.svg
  echo $f.svg
done
[ "$1" = "stl" ] && exit 0
p(){ xvfb-run -a -s "-screen 0 1920x1080x24" $O -o "$1" -D "part=\"$2\"" --imgsize=$3 --colorscheme=Tomorrow --camera=$4 "${@:5}" gozluk.scad; echo "$1"; }
p montaj_on.png   montaj   1600,800  0,0,10,90,0,180,250 --projection=o
p montaj_ust.png  gorus    1600,1000 0,0,0,0,0,0,360 --projection=o --autocenter -D kamTip=160
p render_3d.png   montaj   1600,1000 0,0,0,62,0,215,330 --autocenter
p ic_sag.png      acik_sag 1600,900  60,-5,0,25,0,15,280
p kapsul.png      montaj   1200,900  75,8,12,68,0,140,95
