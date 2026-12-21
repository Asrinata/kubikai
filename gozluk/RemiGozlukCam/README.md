# Remi Gözlük v2 firmware (ESP32-CAM)

Eski ESP32-C3 gözlüğün yazılımı AI-Thinker ESP32-CAM'e taşındı, üstüne kamera eklendi. Pinler, güç ve BLE
protokolü için ortak plan: [`../KAMERA_PLAN.md`](../KAMERA_PLAN.md).

**Telefon uygulaması eski haliyle çalışır:** servis ve karakteristik UUID'leri, ses paketleri (16 kHz IMA-ADPCM,
244 bayt), KONTROL komutları ve cevapları aynıdır. Fotoğraf yalnız yeni `5e3a0005` karakteristiğine abone olan
uygulamada devreye girer.

| Dosya | Ne |
|---|---|
| `RemiGozlukCam.ino` | firmware |
| `remi_cekirdek.h` | donanımsız saf mantık: ADPCM, CRC-32, fotoğraf parçalama/birleştirme, FOTO komutu, pil, ortanca |
| `test/` | `remi_cekirdek.h` için masaüstü birim testleri |

## Pinler

Yalnız ESP32-CAM'in başlıklarına çıkan pinler kullanılır (SMD lehim yok).

| İş | GPIO | Not |
|---|---|---|
| INMP441 SCK / WS / SD | 14 / 15 / 13 | I2S1 (I2S0 kamerada). L/R → GND |
| Ses çıkışı | 1 (U0T) | sigma-delta → 1 kΩ → PAM8302 A+, A+–GND 22 nF; A− → GND |
| PAM8302 SD | 3 (U0R) | açılıştan sonra çıkış |
| TTP223 OUT | 2 | ext0 ile uykudan uyandırır |
| Pil ölçümü | 12 (ADC2_CH5) | pil+ → 82 kΩ → GPIO12 → 100 kΩ → GND, 100 nF GND'ye |
| Gizlilik ışığı | 4 | kart üstü flaş LED, yalnız kamera açıkken, %0.8 PWM |
| Kırmızı LED | 33 | kart üstü, kayıt sırasında yanar (eskisi gibi) |
| Kamera | 0, 5, 18, 19, 21, 22, 23, 25, 26, 27, 32 (PWDN), 34, 35, 36, 39 | AI-Thinker standardı |

## Derleme

```sh
arduino-cli core install esp32:esp32@3.3.13        # 3.x çekirdek (ESP-IDF 5.5)
arduino-cli lib install NimBLE-Arduino@2.6.1
arduino-cli compile --fqbn esp32:esp32:esp32cam --warnings all gozluk/RemiGozlukCam
```

`esp32cam` kart tanımı PSRAM'i ve "Huge APP" bölümlemesini kendisi seçer. Derleme uyarı vermez.

Derleme bayrakları (örnek: `--build-property "compiler.cpp.extra_flags=-DHATA_AYIKLA=1"`):

- `HATA_AYIKLA=1`: seri günlük (115200 baud) GPIO1'den akar. **Hoparlör bu derlemede susar**, çünkü ses de
  GPIO1'den çıkıyor. Yalnız masada hata ayıklamak için kullan. Varsayılan 0: seri günlük ve sürücü günlükleri kapalı.
- `PIL_BOLUCU=0`: bölücü takılı değil, `PIL:0|-1|k1` gider.

Birim testleri (masaüstü, g++):

```sh
sh gozluk/RemiGozlukCam/test/calistir.sh
```

Testler şunları denetler:

- ADPCM eski kodla bit bit aynı çıkıyor.
- CRC-32 zlib ile aynı.
- Her MTU ve boyutta parçalanan fotoğraf birleşiyor ve CRC'si tutuyor.
- Eksik, yinelenen ya da bozuk parça yakalanıyor.

## Yükleme

ESP32-CAM PCB'ye düz lehimlenir, ESP32-CAM-MB takılamaz. PCB'deki 1×5 programlama başlığı:
**5V, GND, U0R, U0T, IO0**. Yanında IO0'ı GND'ye çeken bir jumper ya da düğme vardır.
Bunlara 3.3 V mantıklı bir USB-seri dönüştürücü (CP2102, CH340 vb.) bağlanır:

| Dönüştürücü | Başlık |
|---|---|
| GND | GND |
| 5V | 5V (yüklerken kartı bu besler) |
| TX | U0R |
| RX | U0T |

Başlıkta EN (reset) yok, kart elle indirme kipine alınır:

1. Gözlüğün anahtarını **kapat**. Kart yüklemede dönüştürücünün 5V'undan beslenir, pil ile aynı anda beslenmesin.
2. IO0 jumper'ını tak (ya da düğmeyi basılı tut).
3. Dönüştürücüyü USB'ye tak. Kart indirme kipinde açılır.
4. **İlk kez, bir kerelik ve zorunlu olarak** flaş gerilimini sabitle. Ayrıntısı aşağıda.
5. Yükle:

   ```sh
   arduino-cli upload --fqbn esp32:esp32:esp32cam -p /dev/ttyUSB0 gozluk/RemiGozlukCam
   ```

   esptool'un "reset" adımı başlıkta DTR/RTS olmadığı için bir şey yapmaz. Kart zaten indirme kipinde olduğundan
   yükleme yine de çalışır.
6. Jumper'ı çıkar, USB'yi çek, anahtarı aç: yazılım başlar.

Yüklerken U0T (ses hattı) ve U0R (amfi SD) seri veriyle oynar, **hoparlörden cızırtı gelmesi normaldir**.
Açılışta ESP32'nin ROM yazıları da U0T'den kısa bir cızırtı yapabilir, zararsızdır.
Hata ayıklama için `HATA_AYIKLA=1` ile derle, `arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200` ile izle.
Açılışta `Remi Gözlük k1, PSRAM var, pil 4012 mV` gibi bir satır görürsün.

### Flaş gerilimi eFuse'u (zorunlu)

GPIO12 bir açılış (strapping) pinidir. Açılışta yüksekse ESP32 flaşı 1.8 V sanar ve **açılmaz**.
Pil bölücüsü GPIO12'yi açılışta her zaman yüksek tutar: 4.2 V'luk pilde ~2.3 V. Bu yüzden kart PCB'de ilk kez
çalıştırılmadan önce flaş gerilimi eFuse ile 3.3 V'a sabitlenmelidir:

```sh
espefuse.py --port /dev/ttyUSB0 set_flash_voltage 3.3V
```

> ⚠️ **Geri alınamaz.** eFuse bir kez yakılır. ESP32-CAM'in flaşı ve PSRAM'i zaten 3.3 V olduğu için bu
> kart için doğru ayardır. Başka bir ESP32 kartında **çalıştırma**. Komut onay ister, `BURN` yaz.
> `espefuse.py` çekirdekle gelen esptool'un içindedir (`~/.arduino15/packages/esp32/tools/esptool_py/*/`).
> Yeni esptool sürümlerinde adı `espefuse` olabilir. Kontrol için `espefuse.py --port /dev/ttyUSB0 summary`
> çıktısında `XPD_SDIO_FORCE = True`, `XPD_SDIO_REG = True`, `XPD_SDIO_TIEH = True` görünmeli.
> Elinde ESP32-CAM-MB varsa bu adımı kartı PCB'ye lehimlemeden önce MB ile yapmak en kolayıdır.
> Yoksa yukarıdaki başlıktan, indirme kipinde yapılır.

## Nasıl çalışır

**Ses girişi.** INMP441 I2S1'de, 16 kHz, 32 bit sol kanal. Mikrofona yalnız kayıtta saat verilir, boşta uyur.
Paketler eskisi gibidir: 30 ms = 480 örnek → 4 bayt başlık + 240 bayt ADPCM.

**Ses çıkışı: GPIO1'de sigma-delta (LEDC PWM değil).** Klasik ESP32'de PDM TX yalnız I2S0'da, o da kamerada.
Kalan iki seçenekten sigma-delta seçildi:

- 8 bit LEDC PWM 312.5 kHz'te tek ve güçlü bir taşıyıcı üretir. 1 kΩ/22 nF süzgeç (köşe 7.2 kHz) bunu yalnız
  ~33 dB bastırır. PAM8302'nin kendi ~300 kHz anahtarlamasıyla karışınca duyulur bir fark tonu (vınlama) çıkabilir.
  Daha fazla çözünürlük için 10 bit'e çıkılırsa taşıyıcı 78 kHz'e iner, bastırma ~21 dB'ye düşer.
- Sigma-delta 10 MHz'te çalışır. Gürültüyü tek bir frekansta toplamaz, MHz bandına yayar. En düşük "boşta tonu"
  bile 10 MHz / 256 ≈ 39 kHz'tedir: duyulur bandın da amfinin anahtarlamasının da çok dışında.
- İkisi de 8 bit verir. Yazılımdaki birinci derece hata geri beslemesi (`remi::yogunluga`) nicemleme gürültüsünü
  konuşmanın ağırlıklı olduğu düşük frekanslardan yukarı iter.
- 16 kHz'lik bir zamanlayıcı kesmesi 4096 örneklik (256 ms) tampondan her örneği sigma-delta'ya yazar.
  Çalma başında ~120 ms biriktirilir.
- Açılış/kapanış patlamasına karşı önce süzgeç orta gerilime oturur, sonra amfi açılır. Kapanışta sıra terstir.
  Bu yüzden PAM8302 SD'nin GPIO3'e bağlanması önerilir.

**Kamera ve gizlilik ışığı.** Fotoğraf yokken OV2640 PWDN'dedir (GPIO32 yüksek), XCLK ve DMA kapalıdır.
`FOTO` gelince sırasıyla:

1. Ses akışı durur.
2. CPU 240 MHz'e çıkar. Klasik ESP32'de kamera verisini işlemci toplar, 80 MHz'te kareler taşar.
3. Kamera açılır. Açılış tepesi geçince flaş LED'i %0.8 PWM ile hafifçe yanar: gizlilik ışığı.
4. Pozlama otursun diye 3 kare atılır, sonraki kare JPEG olarak PSRAM'e kopyalanır.
5. Kamera ve ışık tamamen kapanır, CPU 80 MHz'e döner.
6. CRC-32 hesaplanır. KONTROL'den `FOTO+ <bayt> <crc>`, 0005'ten parçalar, sonunda `FOTO.` gider.

Işığın doluluğu koddaki sabit `ISIK_DOLULUK = 8`'dir (10 bit). Tam parlaklığa çıkaran bir yol yoktur. VGA, JPEG
kalite 12 tipik olarak 20–50 KB tutar. MTU 247'de parça başına 242 bayt gider.

**Aktarım ortasında yeni `FOTO`.** Telefon eksik parça, CRC hatası ya da zaman aşımında **bir kez** düz `FOTO`
yazarak fotoğrafı yeniden ister. Bu istek aktarım sürerken gelirse gözlük eski aktarımı hemen bırakır. Eski
fotoğraf için `FOTO.` ya da `FOTO!` göndermez, kamerayı yeniden açar ve yeni fotoğrafı yeni bir `FOTO+` ile
baştan gönderir. Sıra no yeniden 0'dan başlar.

**Zaman aşımları.** Bir parça 3.5 sn gönderilemezse ya da gönderim toplam 20 sn'yi aşarsa `FOTO! ZAMAN` gelir.
İkisi de telefonun zaman aşımlarının içinde kalır: `FOTO+` için 8 sn, parçalar arası 4 sn, toplam 45 sn.
Kamera açılışı ve yakalama ~1–2 sn sürer.

**MTU.** Gözlük 247 önerir. Telefon 800 ms içinde MTU değişimini başlatmazsa gözlük kendisi başlatır.
Bağlantıda veri uzunluğu genişletmesi (DLE, 251 bayt) da istenir. Parça boyu her fotoğrafta o anki MTU'dan
hesaplanır.

**Dokunuşla fotoğraf.** Varsayılan kapalıdır (`FOTODOKUN` = 0). Telefon her bağlanışta `FOTODOKUN:<n>` gönderir.
Açıkken ve telefon 0005'e aboneyken ayarlı dokunuş sayısında `DOKUN:n` gitmez. Onun yerine önce `FOTO:DOKUN`,
sonra normal fotoğraf akışı gider.

**Brownout önlemleri.** Kamera açılırken kısa bir akım tepesi olur; zayıf pilde gerilim düşüp ESP32 sıfırlanabilir.

1. Pil 3450 mV'un altındaysa kamera hiç açılmaz: `FOTO! PIL`.
2. Amfi ve ses kapalıdır.
3. PWDN önce bırakılır, 30 ms beklenir.
4. Yalnız `esp_camera_init` süresince (~0.3–0.5 sn) brownout dedektörü susturulur, sonra hemen eski değerine
   döner. Bu sürede flaşa yazma yapılmaz, veri bozulma riski yoktur.
5. Gizlilik ışığı açılış tepesinden sonra yanar.
6. Kamera açıldıktan sonra pil yük altında yeniden ölçülür. 3300 mV'un altına düştüyse kamera kapatılır:
   `FOTO! PIL`.

**Uyku.** 10 dk bağlantı yoksa (ya da `KAPAN` gelirse) gözlük derin uykuya geçer.

- TTP223 GPIO2'den ext0 ile uyandırır. Uyandıran dokunuş hareket sayılmaz; eski kodda hata bipi çalardı.
- Uykuda kamera PWDN'de tutulur, flaş LED ve amfi SD kapalı tutulur (`gpio_hold`), GPIO12 yalıtılır.
- Boştayken CPU 80 MHz'te çalışır.

> Not: AI-Thinker ESP32-CAM kartı derin uykuda bile birkaç mA çeker (kart üstü AMS1117 ve kamera
> regülatörleri). Asıl tasarruf J1 = B ile gelir (HT7333 → 3V3, AMS1117 devre dışı). Gerçek akım ölçülmeli.

## Pil ölçümü (GPIO12, ADC2)

Başlıklara çıkan boş ADC1 pini yok, o yüzden ölçüm ADC2_CH5'te (GPIO12) yapılır.

**ADC2 + Bluetooth.** Klasik ESP32'de ADC2'yi Wi-Fi sürücüsü kullanır. ESP-IDF belgesi ve SSS yalnız Wi-Fi
çakışmasını anlatır. Wi-Fi başlatılmadıkça ADC2 serbesttir.
([oneshot sürücüsü](https://docs.espressif.com/projects/esp-idf/en/stable/api-reference/peripherals/adc/adc_oneshot.html),
[ESP SSS](https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/peripherals/adc.html))

Kullandığımız ESP-IDF 5.5 kütüphanelerinde kontrol ettim: ADC2 kilidini (`adc2_wifi_acquire`) yalnız Wi-Fi yığını
(`libnet80211`) alıyor. Bluetooth denetleyicisi bu kilidi kullanmıyor. Espressif çalışanları da forumda BT
denetleyicisinin ADC2'yi kullanmadığını yazmış.
([1](https://esp32.com/viewtopic.php?p=12226), [2](https://esp32.com/viewtopic.php?p=126130))

Buna karşın BLE açıkken ADC2 okumalarının bozulduğunu bildiren kullanıcı yazıları da var. Bu yüzden ölçüm
temkinli yapılır:

- 16 okuma alınır. Her okumanın dönüş değeri denetlenir (`adc_oneshot_read`, `adc_cali_raw_to_voltage`).
- Ortalama yerine ortanca kullanılır: radyo yayını anına denk gelen tek tük sapmalar dışlanır.
- 12'den az okuma başarılıysa ya da sonuç 2.8–4.6 V dışındaysa yüzde `-1` gider. Telefon bu durumda yüzde göstermez.
- Kalibrasyon eFuse'tan "line fitting" ile yapılır, zayıflatma 12 dB'dir. 82k/100k ile pin en fazla 2.31 V görür
  ve ADC'nin doğrusal bölgesinde (≤ 2.45 V) kalır.

Beklenen doğruluk ±50 mV civarı, yüzdede yaklaşık ±%6. Bu, gerçek kartta multimetreyle doğrulanmalı (aşağıdaki
deneme adımı 7). Bağlıyken okuma tutarsız çıkarsa `PIL_BOLUCU=0` ile yüzde kapatılır.

Diğer notlar:

- GPIO12 açılış pinidir, bölücü onu açılışta yüksek tutar. Bu yüzden eFuse adımı **zorunludur**.
- Bölücü sürekli ~23 µA çeker. Kartın kendi uyku akımının yanında önemsizdir.
- `PIL:<mV>|<yüzde>|<sürüm>` biçimi eskisiyle aynıdır.

## BLE özeti

Servis `5e3a0001-7265-6d69-2d67-6f7a6c756b00`. Karakteristikler:

- KONTROL `…0002`: write + notify, metin satırları
- SES_UP `…0003`: notify
- SES_DN `…0004`: write no response
- **FOTO `…0005`: notify**

Eski komutlar aynen çalışır: `CAL:BASLA`, `CAL:BITTI`, `DUR`, `BIP:1..5`, `SES:0..100`, `UYKU:0|1`, `MIK:0..4`,
`DINLE`, `DINLEME`, `DURUM`, `BUL`, `KAPAN`. Gözlükten gidenler de aynı: `KAYIT:BASLA`, `KAYIT:BITTI|<neden>`,
`CALMA:BITTI`, `CALMA:KESILDI`, `DOKUN:1..3`, `PIL:<mV>|<yüzde>|k1`.

Yeni komutlar `FOTO`, `FOTO:QVGA|VGA|SVGA` ve `FOTODOKUN:0..3`'tür (varsayılan 0). Gözlükten yeni gelenler
`FOTO+ <bayt> <crc32>`, `FOTO.`, `FOTO! <neden>` ve `FOTO:DOKUN`'dur. Ayrıntılar ve hata nedenleri
KAMERA_PLAN.md bölüm 5'te. `KAYIT:BITTI` için iki yeni neden var: `FOTO` ve `UYKU`.
Telefon tarafındaki birleştirme mantığı için başvuru: `remi_cekirdek.h` → `Birlestirici`.

## Deneme adımları (gerçek kartta)

1. **eFuse ve açılış:** eFuse adımından sonra kart bölücü takılıyken de açılmalı. `HATA_AYIKLA=1` ile derleyip
   PSRAM "var" ve pil değeri makul mü bak. Sonra normal derlemeye dön. Açılışta hoparlörden "bağlandı" bipi
   (3 nota) gelmeli.
2. **Eski uygulama:** eski Remi uygulamasıyla bağlan. Şunlar eskisi gibi çalışmalı:
   - `PIL:` satırı ve bağlanınca 2. bip
   - basılı tut-konuş ve Remi'nin cevabının çalınması
   - 1/2/3 dokunuş
   - `SES:`, `MIK:`, `BUL`, `KAPAN`

   2 dokunuş fotoğraf **çekmemeli**, `DOKUN:2` gitmeli.
3. **Ses kalitesi (GPIO1):** konuşma ve bipler cızırtısız mı, vınlama var mı? Çalma başında ya da sonunda "pıt"
   sesi var mı? Mikrofon kaydı sessizse INMP441'in L/R pininin GND'de olduğunu kontrol et.
4. **Fotoğraf:**
   - nRF Connect ile 0002 ve 0005'e abone ol, 0002'ye `FOTO` yaz. Sırayla `FOTO+ …`, parçalar ve `FOTO.` gelmeli.
     Kamera açıkken flaş LED'i hafifçe yanmalı (göz almamalı), bitince sönmeli.
   - `FOTO:QVGA` ve `FOTO:SVGA` çalışmalı. `FOTO:XYZ` → `FOTO! BOYUT`.
   - 0005'e abone olmadan `FOTO` → `FOTO! ABONE`.
   - Arka arkaya 20 fotoğraf çek: kamera açma/kapama kararlı olmalı.
   - `FOTO` ile `FOTO+` arasındaki süre 8 sn'nin çok altında olmalı.
   - Aktarım ortasında yeniden `FOTO` yaz: eski aktarım kesilip yeni bir `FOTO+` gelmeli.
5. **Kayıt sırasında `FOTO`:** `KAYIT:BITTI|FOTO` gelmeli. Çalma sırasında `FOTO` → `CALMA:KESILDI`.
6. **Dokunuşla fotoğraf:** `FOTODOKUN:2` yaz, 0005'e aboneyken 2 dokun. `FOTO:DOKUN` ve ardından fotoğraf gelmeli.
   `FOTODOKUN:0` ile kapanmalı.
7. **Pil (ADC2 + BLE):** multimetreyle pil gerilimini ölç, bağlıyken `DURUM` cevabıyla karşılaştır (hedef ±50 mV).
   Ses çalarken ve fotoğraf gönderirken de tekrarla. Değer sıçrıyorsa ya da `-1` geliyorsa
   `gozluk/DENEME_NOTLARI.md`'ye yaz. Ayarlı güç kaynağıyla ~3.5 V'ta fotoğraf çek: kart çökmemeli,
   gerekirse `FOTO! PIL` vermeli.
8. **Uyku:** `UYKU:1` yaz, bağlantıyı kes, 10 dk bekle (ya da `KAPAN` yaz). Uyku akımını ölç. Dokununca uyanmalı,
   uyandıran dokunuş hata bipi çalmamalı. Uykuda flaş LED'i ve amfi kapalı olmalı.
9. **Yükleme:** 1×5 başlık ve IO0 jumper'ıyla yükleme çalışıyor mu bak. Sorunları `gozluk/DENEME_NOTLARI.md`'ye yaz.
