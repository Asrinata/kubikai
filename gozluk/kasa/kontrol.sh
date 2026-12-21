#!/bin/bash
# Çakışma kontrolleri: her kontrol iki parçanın kesişimini çıkarır; boş çıkarsa TAMAM.
# Kullanım: ./kontrol.sh            (varsayılan kontroller)
#           ./kontrol.sh hepsi      (+ 30 çerçeve varyantı ve 3 kamera tipi)
cd "$(dirname "$0")"
T=$(mktemp -d); hata=0
k(){  # k <ad> <ek -D parametreleri...>
  ad=$1; shift
  if openscad -o "$T/k.stl" -D "part=\"$ad\"" "$@" gozluk.scad >"$T/log" 2>&1 && [ -s "$T/k.stl" ]; then
    v=$(python3 hacim.py "$T/k.stl"); if python3 -c "import sys; sys.exit(0 if $v > 0.001 else 1)"; then echo "ÇAKIŞMA  $ad $* ($v mm³)"; hata=1; else echo "tamam    $ad $* (yalnız temas)"; fi
  elif grep -q "empty\|No top level" "$T/log"; then echo "tamam    $ad $*"
  else echo "HATA     $ad $*"; tail -3 "$T/log"; hata=1; fi
  rm -f "$T/k.stl"
}
for a in k_esp_sap k_tas_sap k_parca_sap k_parca_parca k_kapak_sap k_kapsul_sap k_kamera k_fpc k_lif k_cam; do k $a; done
k k_cerceve_sag
for a in 30 60 85; do k k_katla -D kat=$a; done   # kapsül, sap içe katlanırken çerçeveye değmemeli
if [ "$1" = "hepsi" ]; then
  for t in 120 160; do k k_kamera -D kamTip=$t; k k_kapsul_sap -D kamTip=$t; k k_cerceve_sag -D kamTip=$t; done
  for s in $(seq 1 30); do k k_cerceve_sag -D stil=$s; k k_cam -D stil=$s; done
fi
rm -rf "$T"; exit $hata
