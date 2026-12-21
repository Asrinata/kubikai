# Taslak — ESP32-CAM taşıyıcı kart (iptal olabilir)

Bu klasör yarım kalmış bir taslaktır. Ana oturumun uyarısıyla durduruldu: sap normal
gözlük sapı kadar ince olacak, 27×40 mm ESP32-CAM sığmıyor; kart büyük ihtimalle
değişecek (XIAO ESP32S3 Sense düşünülüyor).

Durum:
- `uret/fp_esp32cam.py`, `uret/fp_ozel.py`: footprint üreticileri (ESP32-CAM düz lehim,
  yatık elektrolitik/TO-92/disk kondansatör, tel pedleri). `fp_esp32cam.py` içindeki
  `duplicate_pad_numbers_are_jumpers` denemesi KiCad 9.0.9'da çalışmıyor, geri alınmalı.
- `uret/devre.py`: KAMERA_PLAN.md'nin son haline göre güncellenmiş parça/net listesi
  (ses GPIO1 → 1k → PAM A+, pil ölçümü GPIO12 82k/100k/100n, PROG 1×5 + BOOT köprüsü).
- `uret/kart.py`: yerleşim + elle iz üreticisi; yeni net listesine göre yeniden
  planlanmadı. DRC/ERC henüz yapılmadı, gerber üretilmedi.
- `uret/yonlendir.py`: basit ızgara yönlendirici denemesi (kullanılmıyor).
