#!/bin/sh
# Gözlük yazılımını derler. Ek argümanlar arduino-cli'ye gider (ör. -u -p /dev/ttyUSB0 → derle ve yükle).
# Örnek: sh derle.sh --build-property "compiler.cpp.extra_flags=-DHATA_AYIKLA=1"
exec arduino-cli compile --fqbn esp32:esp32:esp32:PSRAM=enabled,FlashSize=8M,FlashMode=dio,PartitionScheme=default_8MB \
  --warnings all "$@" "$(cd "$(dirname "$0")" && pwd)"
