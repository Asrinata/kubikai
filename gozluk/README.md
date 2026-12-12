# Remi Gözlük

Ekransız akıllı gözlük: ESP32-C3 Super Mini + INMP441 mikrofon + PAM8302 hoparlör.
Gözlük telefona BLE ile bağlanır; dinleme, yazıya çevirme, Remi'ye sorma ve seslendirme
telefondaki **Remi Gözlük** uygulamasında (`GozlukServis`) yapılır. Ses, BLE üzerinden
16 kHz IMA-ADPCM olarak gider gelir (yaklaşık 8 KB/s).

## Bağlantılar

| Parça | Pin | ESP32-C3 |
|---|---|---|
| INMP441 | SCK | GPIO6 |
| INMP441 | WS | GPIO5 |
| INMP441 | SD | GPIO4 |
| INMP441 | L/R | GND |
| INMP441 | VDD / GND | 3V3 / GND |
| Hoparlör hattı | PDM çıkış | GPIO7 → 1 kΩ → PAM8302 A+ ; A+ ile GND arasına 22 nF (mercimek) |
| PAM8302 | A− | GND |
| PAM8302 | SD (isteğe bağlı) | GPIO21 |
| PAM8302 | VIN / GND | Pil + (TP4056 OUT+) / GND |
| TTP223 | OUT | GPIO3 (uykudan uyandırır) |
| Pil ölçümü (isteğe bağlı) | 100k + 100k bölücü orta noktası | GPIO1 |

Pil, TP4056'nın B+/B− uçlarına; ESP32-C3'ün 5V pinine TP4056 OUT+ bağlanır.

## Derleme

- Arduino IDE, ESP32 çekirdeği 3.x, kart: **ESP32C3 Dev Module**, *USB CDC On Boot: Enabled*
- Kütüphane: **NimBLE-Arduino 2.x**
- `RemiGozluk/RemiGozluk.ino` dosyasını yükle.

## Kullanım

- **Basılı tut:** konuş, bırakınca Remi cevaplar (bas-konuş).
- **1 / 2 / 3 dokunuş:** uygulamadaki Ayarlar > Dokunma'dan seçilir (varsayılan: tekrar et, müzik oynat/durdur, günün özeti).
- Gelen aramada 1 dokunuş sessize alır, 2 dokunuş reddeder.
- Telefondan 10 dakika ayrı kalırsa gözlük uykuya geçer; dokunarak uyanır.

## Yerleşik komutlar (internet / yapay zekâ gerekmeden telefonda çalışır)

saat ve tarih · pil durumu · "beni 10 dakika sonra / saat 15:30'da / yarın ... hatırlat" ·
"zamanlayıcı 5 dakika" · "not al ..." / "notlarımı oku" · "neredeyim" · hava durumu ·
"bugün takvimde ne var" · bildirimleri oku · "cevap ver ..." (iki dokunuşla onay) ·
rahatsız etmeyin aç/kapat · müzik oynat/durdur/sonraki/önceki, "ne çalıyor" ·
ses aç/kıs · "İngilizce çeviri modu" (10 dil) · "telefonumu bul" · "tekrar et" · "gözlüğü kapat" · "yardım".

Bunların dışındaki her şey Remi'ye (Kübit anahtarıyla `/api/kubit/sor`) gider.

Ayrıca: takvim etkinlikleri 10 dakika önce, gelen aramalar ve seçili uygulamalardaki mesajlar
sesli okunur. Pil azalınca uyarır, telefon gözlükten uzaklaşınca ("gözlüğü unuttun") bildirir.

## Kasa

3D baskı kasa `Asrinata/Claude` deposunda, `gozluk/kasa` klasöründe. Remi logosundaki kırmızı nokta
ayrı bir parça (`remi_nokta.stl`); kırmızı filamentle basıp sol sapın cebine yapıştırılır.
