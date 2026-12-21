#!/bin/sh
# Saf mantık birim testleri (masaüstü). Kullanım: sh gozluk/RemiGozlukCam/test/calistir.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
OUT=${TMPDIR:-/tmp}/remi_test_cekirdek
${CXX:-g++} -std=c++17 -O2 -Wall -Wextra -Werror -o "$OUT" "$D/test_cekirdek.cpp" -lm
"$OUT"
