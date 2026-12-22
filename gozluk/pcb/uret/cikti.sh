#!/bin/bash
# Bütün üretim dosyalarını yeniden çıkarır. ERC/DRC temiz değilse durur.
set -e; cd "$(dirname "$0")/.."; K=gozluk_kart; mkdir -p uretim/gerber gorsel; rm -f uretim/gerber/*
kicad-cli sch erc $K.kicad_sch --severity-all --exit-code-violations -o uretim/ERC.rpt
kicad-cli pcb drc $K.kicad_pcb --severity-all --schematic-parity --exit-code-violations -o uretim/DRC.rpt
kicad-cli pcb export gerbers $K.kicad_pcb -o uretim/gerber/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.SilkS,B.SilkS,Edge.Cuts --subtract-soldermask >/dev/null
kicad-cli pcb export drill $K.kicad_pcb -o uretim/gerber/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2 >/dev/null
rm -f uretim/${K}_gerber.zip; (cd uretim/gerber && python3 -c "import zipfile,glob;z=zipfile.ZipFile('../${K}_gerber.zip','w',8);[z.write(f) for f in sorted(glob.glob('*')) if 'map' not in f]")
kicad-cli pcb export step --subst-models -f -o uretim/$K.step $K.kicad_pcb >/dev/null
kicad-cli pcb export pos $K.kicad_pcb --format csv --units mm -o uretim/${K}_konum.csv >/dev/null
kicad-cli sch export pdf $K.kicad_sch -o uretim/sema.pdf >/dev/null
kicad-cli pcb export pdf $K.kicad_pcb -l F.Cu,F.Mask,F.Fab,Edge.Cuts --mode-single --drill-shape-opt 2 -o uretim/1e1_sakak_yuzu.pdf >/dev/null
kicad-cli pcb export pdf $K.kicad_pcb -l B.Cu,B.Mask,B.Fab,Edge.Cuts --mode-single --mirror --drill-shape-opt 2 -o uretim/1e1_dis_yuz.pdf >/dev/null
python3 uret/bom.py; python3 uret/dis_hat.py
for y in top bottom; do kicad-cli pcb render --side $y --background opaque -w 2400 -h 900 --zoom 2.1 --quality high -o gorsel/3b_$y.png $K.kicad_pcb >/dev/null 2>&1; done
kicad-cli pcb render --rotate "-45,0,20" --perspective --background opaque -w 2000 -h 1100 --zoom 1.6 --quality high -o gorsel/3b_egik.png $K.kicad_pcb >/dev/null 2>&1
ls uretim uretim/gerber
