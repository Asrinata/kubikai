#!/bin/bash
# Çakışma ve katlanma kontrolleri: her kontrol iki parçanın kesişimini çıkarır (openscad) ve hacmini ölçer.
# Kullanım: ./kontrol.sh          
# İşler paralel koşar (çekirdek sayısı kadar).
cd "$(dirname "$0")"
if [ "$1" = "tek" ]; then   # tek <beklenen: bos|dolu> <ad> <ek -D parametreleri...>
  bek=$2; ad=$3; shift 3; T=$(mktemp -d); v=0
  if openscad -o "$T/k.stl" -D "part=\"$ad\"" "$@" gozluk.scad >"$T/log" 2>&1 && [ -s "$T/k.stl" ]; then
    v=$(python3 hacim.py "$T/k.stl")
  elif ! grep -q "empty\|No top level" "$T/log"; then echo "HATA     $ad $*"; tail -3 "$T/log"; rm -rf "$T"; exit 1; fi
  rm -rf "$T"; dolu=$(python3 -c "print(1 if $v > 0.001 else 0)")
  if [ "$bek" = bos ] && [ $dolu = 0 ]; then echo "tamam    $ad $* (boş/temas)"
  elif [ "$bek" = dolu ] && [ $dolu = 1 ]; then echo "tamam    $ad $* (beklenen temas $v mm³: durdurucu çalışıyor)"
  else echo "SORUN    $ad $* ($v mm³, beklenen: $bek)"; exit 1; fi
  exit 0
fi
{
  for a in 0 15 30 45 60 75 90; do
    echo "bos k_katla -D kat=$a"; echo "bos k_katla_sol -D kat=$a"      # açık ve içe katlanırken sap+kapak ↔ çerçeve
    echo "bos k_kamkap -D kat=$a"                                       # ↔ kamera, kamera kapağı, ışık çubuğu
    echo "bos k_fpc -D kat=$a"                                          # kameranın yassı kablosu ↔ her şey
  done
  echo "dolu k_katla -D kat=-3"; echo "dolu k_katla_sol -D kat=-3"      # dışa 3°: durdurucu tutuyor
  echo "bos k_iki"                                                      # iki sap katlıyken birbirine değmiyor
  for s in false true; do echo "bos k_parca -D sol=$s"; echo "bos k_kapak -D sol=$s"; echo "bos k_takma -D sol=$s"; done
  for p in k_cam k_kamera k_modul k_kablo; do echo "bos $p"; done
} | xargs -P "$(nproc)" -L1 ./kontrol.sh tek | tee "${TMPDIR:-/tmp}/kontrol_$$.txt"
f="${TMPDIR:-/tmp}/kontrol_$$.txt"; n=$(wc -l < "$f"); s=$(grep -c "^SORUN\|^HATA" "$f"); rm -f "$f"
echo "---- $n satır, $s sorun"; [ "$s" = 0 ]
