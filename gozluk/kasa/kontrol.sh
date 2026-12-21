#!/bin/bash
# Çakışma ve katlanma kontrolleri: her kontrol iki parçanın kesişimini çıkarır (openscad) ve hacmini ölçer.
# Kullanım: ./kontrol.sh            (varsayılan: Remi CC0 çerçeve, stil=0)
#           ./kontrol.sh hepsi      (+ 30 eski çerçeve varyantı)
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
  echo "bos k_acik"                                         # açık sap çerçeveye gömülmüyor
  for a in 10 30 60 90; do echo "bos k_katla -D kat=$a"; echo "bos k_kutu -D kat=$a"; done   # içe katlanma serbest
  echo "dolu k_katla -D kat=-4"                             # dışa 4°: yanak durdurucuya dayanır
  echo "bos k_cam"; echo "bos k_kamera"                     # cam ↔ kanal; kamera/LED delikleri ↔ cam kanalı
  if [ "$1" = "hepsi" ]; then
    for s in $(seq 1 30); do echo "bos k_acik -D stil=$s"; echo "bos k_katla -D stil=$s -D kat=90"; echo "bos k_cam -D stil=$s"; echo "bos k_kamera -D stil=$s"; done
  fi
} | xargs -P "$(nproc)" -L1 ./kontrol.sh tek > "${TMPDIR:-/tmp}/kontrol_$$.txt"
sort -k2 "${TMPDIR:-/tmp}/kontrol_$$.txt"; s=$(grep -c "^SORUN\|^HATA" "${TMPDIR:-/tmp}/kontrol_$$.txt")
echo "---- $(wc -l < "${TMPDIR:-/tmp}/kontrol_$$.txt") kontrol, $s sorun"; rm -f "${TMPDIR:-/tmp}/kontrol_$$.txt"; [ "$s" = 0 ]
