# Remi Gözlük v2 firmware (ESP32-CAM)

Eski ESP32-C3 gözlüğün yazılımının AI-Thinker ESP32-CAM'e taşınmış hali, üstüne kamera. Ortak plan
(pinler, güç, BLE protokolü): [`../KAMERA_PLAN.md`](../KAMERA_PLAN.md).

**Telefon uygulaması eski haliyle çalışır:** servis ve karakteristik UUID'leri, ses paketleri (16 kHz IMA-ADPCM,
244 bayt), KONTROL komutları ve cevapları aynıdır. Fotoğraf yalnız yeni `5e3a0005` karakteristiğine abone olan
uygulamada devreye girer.

| Dosya | Ne |
|---|---|
| `RemiGozlukCam.ino` | firmware |
| `remi_cekirdek.h` | donanımsız saf mantık: ADPCM, CRC-32, fotoğraf parçalama/birleştirme, FOTO komutu, pil yüzdesi |
| `test/` | `remi_cekirdek.h` için masaüstü birim testleri |

## Pinler

| İş | GPIO | Not |
|---|---|---|
| INMP441 SCK / WS / SD | 14 / 15 / 13 | I2S1 (I2S0 kamerada). L/R → GND |
| Ses çıkışı | 12 | sigma-delta → 1 kΩ → PAM8302 A+, A+–GND 22 nF; A− → GND |
| PAM8302 SD | 3 (U0RXD) | açılıştan sonra çıkış. Seri günlük TX'ten (1) akar |
| TTP223 OUT | 2 | ext0 ile uykudan uyandırır |
| Pil ölçümü | 33 | pil+ → 82 kΩ → GPIO33 → 100 kΩ → GND, 100 nF GND'ye |
| Kamera | 0, 5, 18, 19, 21, 22, 23, 25, 26, 27, 32 (PWDN), 34, 35, 36, 39 | AI-Thinker standardı |
| Flaş LED | 4 | hep kapalı tutulur (uykuda da) |

## Derleme

```sh
arduino-cli core install esp32:esp32@3.3.13        # 3.x çekirdek (ESP-IDF 5.5)
arduino-cli lib install NimBLE-Arduino@2.6.1
arduino-cli compile --fqbn esp32:esp32:esp32cam --warnings all gozluk/RemiGozlukCam
```

`esp32cam` kartı PSRAM'i ve "Huge APP" bölümlemesini kendisi seçer. Derleme uyarısızdır.
Derleme seçenekleri (`--build-property "compiler.cpp.extra_flags=-DPIL_BOLUCU=0"` gibi):

- `PIL_BOLUCU=0`: bölücü takılı değil. GPIO33 yine kırmızı LED olur (kayıtta yanar), `PIL:0|-1|k1` gider.
- `GUNLUK=0`: seri günlüğü kapatır.

Birim testleri (masaüstü, g++):

```sh
sh gozluk/RemiGozlukCam/test/calistir.sh
```

ADPCM'in eski koddan bit bit aynı çıktığını, CRC-32'nin zlib ile aynı olduğunu, her MTU ve boyutta parçalanan
fotoğrafın birleşip CRC'sinin tuttuğunu, eksik/yinelenen/bozuk parçanın yakalandığını denetler.

## Yükleme (ESP32-CAM-MB ile)

1. ESP32-CAM'i ESP32-CAM-MB alt kartına tak, USB'yi bilgisayara bağla. (MB kartı GPIO0'ı kendisi yönetir;
   olmazsa yüklerken **IO0** düğmesini basılı tutup **RST**'ye bas.)
2. **İlk kez, bir kerelik: flaş gerilimini sabitle.** GPIO12 açılışta okunan bir pindir: yüksekse ESP32 flaşı
   1.8 V sanar ve açılmaz. Bizim ses çıkışımız (ve kartın kendi çekme direnci) açılışta bu pini yüksek tutabilir.
   eFuse ile 3.3 V'a sabitle:

   ```sh
   espefuse.py --port /dev/ttyUSB0 set_flash_voltage 3.3V
   ```

   > ⚠️ **Geri alınamaz.** eFuse bir kez yakılır. ESP32-CAM'in flaşı ve PSRAM'i zaten 3.3 V olduğu için bu
   > kart için doğru ayardır; başka bir ESP32 kartında **çalıştırma**. Komut onay ister, `BURN` yaz.
   > `espefuse.py` çekirdekle gelen esptool'un içindedir (`~/.arduino15/packages/esp32/tools/esptool_py/*/`).
   > Yeni esptool sürümlerinde adı `espefuse` olabilir. Kontrol: `espefuse.py --port /dev/ttyUSB0 summary`
   > çıktısında `XPD_SDIO_FORCE = True`, `XPD_SDIO_REG = True`, `XPD_SDIO_TIEH = True` görünmeli.

3. Yükle:

   ```sh
   arduino-cli upload --fqbn esp32:esp32:esp32cam -p /dev/ttyUSB0 gozluk/RemiGozlukCam
   ```

4. Seri izleme (115200): `arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200`. Açılışta
   `Remi Gözlük k1, PSRAM var, pil 4012 mV` gibi bir satır görmelisin.

PCB'ye lehimlendikten sonra yeniden yüklemek için U0TXD (1), U0RXD (3), GPIO0, EN, GND ve 3V3'e erişim gerekir;
GPIO3 bizde amfi SD'si olduğundan yükleme sırasında amfi kısa süre cızırdayabilir, zararsızdır.

## Nasıl çalışır

**Ses girişi.** INMP441 I2S1'de, 16 kHz, 32 bit sol kanal. Yalnız kayıtta saat verilir (boşta mikrofon uyur).
Paketler eskisi gibi: 30 ms = 480 örnek → 4 bayt başlık + 240 bayt ADPCM.

**Ses çıkışı: sigma-delta (LEDC PWM değil).** Klasik ESP32'de PDM TX yalnız I2S0'da ve o kamerada. Kalan iki
seçenekten sigma-delta seçildi:

- 8 bit LEDC PWM 312.5 kHz'te tek ve güçlü bir taşıyıcı üretir. 1 kΩ/22 nF (köşe 7.2 kHz) bunu yalnız ~33 dB
  bastırır; PAM8302'nin kendi ~300 kHz anahtarlamasıyla karışınca duyulur bir fark tonu (vınlama) çıkabilir.
  Daha fazla çözünürlük için 10 bit'e çıkılırsa taşıyıcı 78 kHz'e iner ve bastırma ~21 dB'ye düşer.
- Sigma-delta 10 MHz'te çalışır, gürültüyü tek bir frekansta toplamaz, MHz bandına yayar; en düşük "boşta tonu"
  bile 10 MHz / 256 ≈ 39 kHz'te, duyulur bandın ve amfinin anahtarlamasının çok dışındadır.
- İkisi de 8 bit verir. Yazılımda birinci derece hata geri beslemesi (`remi::yogunluga`) nicemleme gürültüsünü
  konuşmanın ağırlıklı olduğu düşük frekanslardan yukarı iter. 16 kHz'lik bir zamanlayıcı kesmesi 4096 örneklik
  (256 ms) tampondan her örneği sigma-delta'ya yazar; çalma başında ~120 ms biriktirilir.
- Açılış/kapanış patlaması için önce süzgeç orta gerilime oturur, sonra amfi açılır (kapanışta tersi).
  Bu yüzden PAM8302 SD'yi GPIO3'e bağlamak önerilir.

**Kamera.** Fotoğraf yokken OV2640 PWDN'de (GPIO32 yüksek), XCLK ve DMA kapalı. `FOTO` gelince:
ses akışı durur → CPU 240 MHz'e çıkar (klasik ESP32'de kamera verisini işlemci toplar; 80 MHz'te kare taşar) →
kamera açılır, 3 kare atılır (pozlama otursun), JPEG PSRAM'e kopyalanır → kamera tamamen kapanır, CPU 80 MHz'e
döner → CRC-32 hesaplanır, `FOTO+ <bayt> <crc>` ve parçalar gider, sonunda `FOTO.`. VGA, JPEG kalite 12 tipik
olarak 20–50 KB; MTU 247'de parça başına 242 bayt.
Aktarım sürerken yeni `FOTO` gelirse eskisi sessizce bırakılır, yenisi baştan gönderilir (telefon eksik ya da
bozuk fotoğrafta bir kez yeniden `FOTO` ister). Bir parça 3.5 sn gönderilemezse ya da toplam 20 sn aşılırsa
`FOTO! ZAMAN`; bunlar telefonun 4 sn / 45 sn zaman aşımlarının içinde kalır.

**MTU.** Gözlük 247 önerir. Telefon 800 ms içinde MTU değişimi başlatmazsa gözlük kendisi başlatır. Bağlantıda
veri uzunluğu genişletmesi (DLE, 251 bayt) da istenir. Parça boyu her fotoğrafta o anki MTU'dan hesaplanır.

**Brownout.** Kamera açılırken kısa bir akım tepesi olur; zayıf pilde gerilim düşüp ESP32 sıfırlanabilir.
Önlemler: (1) pil 3450 mV altındaysa kamera hiç açılmaz (`FOTO! PIL`); (2) amfi ve ses kapalı; (3) PWDN önce
bırakılır, 30 ms beklenir; (4) yalnız `esp_camera_init` süresince (~0.3–0.5 sn) brownout dedektörü susturulur ve
hemen eski değerine döner; (5) kamera açıldıktan sonra pil yük altında yeniden ölçülür, 3300 mV altına düştüyse
kamera kapatılır (`FOTO! PIL`). Susturma süresinde flaşa yazma yapılmaz, bu yüzden veri bozulma riski yoktur.

**Uyku.** 10 dk bağlantı yoksa (ya da `KAPAN`) derin uyku. TTP223 GPIO2'den ext0 ile uyandırır; uyandıran dokunuş
hareket sayılmaz (eski kodda hata bipi çalardı). Uykuda kamera PWDN'de, flaş LED ve amfi SD kapalı tutulur
(`gpio_hold`), GPIO12 yalıtılır. Boşta CPU 80 MHz.

> Not: AI-Thinker ESP32-CAM kartı derin uykuda bile birkaç mA çeker (kart üstü AMS1117 ve kamera
> regülatörleri). Asıl tasarruf J1 = B (HT7333 → 3V3, AMS1117 devre dışı) ile gelir; gerçek akım ölçülmeli.

## Pil ölçümü (GPIO33)

ESP32-CAM'de boş ADC1 pini yok; GPIO33 (ADC1_CH5) kart üstü kırmızı LED'e bağlı (LED anodu 3V3'te, katodu
dirençle GPIO33'te). Bölücüyü bu pine koyunca okumayı bozan tek şey LED'den pine akan kaçak akım olur.

Seçilen bölücü **82 kΩ / 100 kΩ** (oran 0.549), + 100 nF:

| Pil | GPIO33 | LED üstündeki gerilim (3V3 − pin) | Durum |
|---|---|---|---|
| 4.20 V | 2.31 V | ~1.0 V | LED tamamen kapalı |
| 3.70 V | 2.03 V | ~1.3 V | LED kapalı (kırmızı LED ~1.6 V altında nA düzeyi) |
| 3.30 V | 1.81 V | ~1.4 V (3V3 düşmeye başlar) | kaçak < 0.1 µA × 45 kΩ ≈ 5 mV, < %0.3 |

- Pin gerilimi en fazla 2.31 V: ESP32 ADC'nin 11 dB kipinde kalibreli ve doğrusal olduğu 0.15–2.45 V aralığında.
  `analogReadMilliVolts` eFuse kalibrasyonunu kullanır; 16 okuma ortalanır.
- Bölücü oranı küçük tutulmazsa (ör. eski 100k/100k) 3.3 V'ta pin 1.65 V'a iner, LED üstünde ~1.65 V kalır ve
  LED akmaya başlar: okuma yukarı kayar. Bu yüzden 82k/100k.
- ADC1 Bluetooth ile birlikte çalışır (Wi-Fi ile sorun yaşayan ADC2'dir).
- Beklenen doğruluk ±50 mV civarı (≈ ±%6 yüzde). Gösterge için yeterli, "güvenilir" kabul edildi.
- Bölücü uykuda ~23 µA çeker; kartın kendi uyku akımının yanında önemsiz.
- Kırmızı LED artık LED olarak kullanılmaz (pin hep giriş).
- **Bölücü takılı değilse** pin LED üzerinden ~1.5–2 V'ta yüzer ve yanlış olarak "pil 3.3–3.6 V" gibi okunur;
  yazılım bunu ayırt edemez. O durumda `PIL_BOLUCU=0` ile derle: yüzde `-1` gider, LED eski işine döner.
- `PIL:<mV>|<yüzde>|<sürüm>` biçimi eskisiyle aynı; aralık dışı ölçüm (bölücü kopuk vb.) `-1` verir.

## BLE özeti

Servis `5e3a0001-7265-6d69-2d67-6f7a6c756b00`; KONTROL `…0002` (write + notify, metin), SES_UP `…0003`
(notify), SES_DN `…0004` (write no response), **FOTO `…0005` (notify)**.

Eski komutlar (aynen): `CAL:BASLA`, `CAL:BITTI`, `DUR`, `BIP:1..5`, `SES:0..100`, `UYKU:0|1`, `MIK:0..4`,
`DINLE`, `DINLEME`, `DURUM`, `BUL`, `KAPAN`. Gözlükten: `KAYIT:BASLA`, `KAYIT:BITTI|<neden>`,
`CALMA:BITTI`, `CALMA:KESILDI`, `DOKUN:1..3`, `PIL:<mV>|<yüzde>|k1`.

Yeni: `FOTO`, `FOTO:QVGA|VGA|SVGA`, `FOTODOKUN:0..3` → `FOTO+ <bayt> <crc32>`, `FOTO.`, `FOTO! <neden>`,
`FOTO:DOKUN`. Ayrıntı ve hata nedenleri: KAMERA_PLAN.md bölüm 5. `KAYIT:BITTI` için yeni nedenler: `FOTO`, `UYKU`.
Telefon tarafının birleştirme mantığı için başvuru: `remi_cekirdek.h` → `Birlestirici`.

## Deneme adımları (gerçek kartta)

1. **Açılış:** seri günlükte PSRAM "var", pil makul. Hoparlörden "bağlandı" bipi (3 nota) gelmeli.
2. **Eski uygulama:** eski Remi uygulamasıyla bağlan. `PIL:` satırı, bağlanınca 2. bip, basılı tut-konuş,
   Remi'nin cevabının çalınması, 1/2/3 dokunuş, `SES:`, `MIK:`, `BUL`, `KAPAN` eskisi gibi çalışmalı.
   2 dokunuş eski uygulamada fotoğraf **çekmemeli** (0005'e abone değil), `DOKUN:2` gitmeli.
3. **Ses kalitesi:** konuşma ve bipler cızırtısız mı, vınlama var mı; çalma başı/sonunda "pıt" sesi var mı.
   Mikrofon kaydı sessizse INMP441 L/R pininin GND'de olduğunu kontrol et.
4. **Fotoğraf:** nRF Connect ile 0002 ve 0005'e abone ol, 0002'ye `FOTO` yaz: `FOTO+ …`, parçalar, `FOTO.`
   gelmeli. `FOTO:QVGA`, `FOTO:SVGA`, `FOTO:XYZ` (→ `FOTO! BOYUT`) dene. 0005'e abone olmadan `FOTO`
   → `FOTO! ABONE`. Arka arkaya 20 fotoğraf çek (kamera aç/kapa kararlılığı). `FOTO` yazıp `FOTO+` gelene
   kadar geçen süre 8 sn'nin çok altında olmalı. Aktarım ortasında yeniden `FOTO` yaz: eskisi kesilip yeni `FOTO+` gelmeli.
5. **Kayıt sırasında `FOTO`:** `KAYIT:BITTI|FOTO` gelmeli; çalma sırasında `CALMA:KESILDI`.
6. **Dokunuşla fotoğraf:** 0005'e abone iken 2 dokunuş → `FOTO:DOKUN` + fotoğraf. `FOTODOKUN:0` ile kapanmalı.
7. **Pil:** multimetreyle pil gerilimini ölç, `DURUM` cevabıyla karşılaştır (±50 mV hedef). 3.5 V civarında
   (ayarlı güç kaynağıyla) fotoğraf çek: çökmemeli, gerekirse `FOTO! PIL` vermeli.
8. **Uyku:** `UYKU:1`, bağlantıyı kes, 10 dk bekle (ya da `KAPAN`). Uyku akımını ölç; dokununca uyanmalı ve
   uyandıran dokunuş hata bipi çalmamalı. Uykuda flaş LED ve amfi kapalı olmalı.
9. Sorunları `gozluk/DENEME_NOTLARI.md`'ye yaz.
