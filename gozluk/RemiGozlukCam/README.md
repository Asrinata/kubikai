# Remi Gözlük v3 firmware (LilyGO T-Micro32 Plus)

ESP32-PICO-V3-02 (8 MB flash + 2 MB PSRAM) üzerinde: Remi ile konuşma, fotoğraf, müzik (A2DP), arama (HFP), kaydırmalı dokunma,
takınca algılama. Pinler, güç ve BLE protokolü için ortak plan: [`../KAMERA_PLAN.md`](../KAMERA_PLAN.md).
Eski ESP32-CAM sürümü: `git show 64e2fd7:gozluk/RemiGozlukCam/RemiGozlukCam.ino`.

> **Durum: kart henüz yok, hiçbir şey gerçek donanımda denenmedi.** Yapılanlar: uyarısız derleme (3 ayar) ve masaüstü
> birim testleri. Geri kalan her davranış "denenmedi"; listesi en altta.

**Telefon uygulaması eski haliyle çalışacak şekilde yazıldı:** UUID'ler, ses paketleri, KONTROL komutları ve cevapları aynı.

| Dosya | Ne |
|---|---|
| `RemiGozlukCam.ino` | firmware |
| `remi_cekirdek.h` | donanımsız saf mantık: ADPCM, CRC-32, fotoğraf parçalama, pil, PCM halkası, dokunma/kaydırma/takma |
| `test/` | `remi_cekirdek.h` için masaüstü testleri |
| `derle.sh` | doğru kart ayarlarıyla derler |

## Pinler

| İş | GPIO |
|---|---|
| Kamera Y2…Y9 | 20, 32, 39, 19, 38, 22, 34, 36 |
| XCLK / PCLK / VSYNC / HREF | 26 / 5 / 13 / 37 |
| SIOD / SIOC | 25 / 21 (PWDN ve RESET yok) |
| KAM_EN | **2**, yüksek = açık, kartta 100k aşağı çekme var. Uyarı LED'i aynı hatta, yazılım söndüremez |
| I2S BCK / WS | 8 / 15 |
| **Mikrofon SD / amfi DIN** | **7 / 0** |
| Amfi CTRL | **4**, yüksek = açık |
| Dokunma ön / orta / arka | 27 / 12 / 33 (T7 / T5 / T8) |
| Takınca algılama | 14 (T6) |
| Pil | 35 (ADC1), 100k/100k |
| TX / RX | 1 / 3 |

**Mikrofon ve amfi pini PCB onaylayana kadar tek yerden değişir:** `.ino`'nun başındaki `MIK_SD` ve `AMFI_DIN`.
Eski çizimdeki gibi (0 ve 7) gerekirse yalnız o iki sayı değişir.

IO 7, 8 ve 20 aynı çipi kullanan Adafruit Feather ESP32 V2'de de sıradan pin olarak kullanılıyor (çekirdekteki kart
tanımından kontrol edildi).

## Derleme

```sh
arduino-cli core install esp32:esp32@3.3.13        # başka kütüphane gerekmez (NimBLE kalktı)
sh gozluk/RemiGozlukCam/derle.sh                   # derle
sh gozluk/RemiGozlukCam/derle.sh -u -p /dev/ttyUSB0   # derle ve yükle
sh gozluk/RemiGozlukCam/test/calistir.sh           # birim testleri
```

Kart ayarı: `esp32:esp32:esp32:PSRAM=enabled,FlashSize=8M,FlashMode=dio,PartitionScheme=default_8MB`.

Bayraklar (`--build-property "compiler.cpp.extra_flags=-D..."`): `HATA_AYIKLA=1` seri günlük (115200, ses pinleriyle çakışmaz),
`KLASIK_BT=0` müzik ve aramayı çıkarır, yalnız BLE kalır.

## Yükleme

Test pad'lerine 3.3 V mantıklı bir USB-seri dönüştürücü bağlanır: GND–GND, TX→IO3, RX→IO1. IO0'ı GND'ye çek, EN'i kısa süre GND'ye
değdirip bırak: kart yükleme kipine girer. Yükle, IO0'ı bırak, EN'e yine değdir.

- **IO0** yazılım çalışırken amfinin veri hattıdır, yüklerken hoparlörden cızırtı gelebilir.
- **IO12** açılışta düşük olmalı. Yazılım bu pine çekme ya da tutma uygulamaz.

> ⚠️ **İsteğe bağlı ve GERİ ALINAMAZ:** açılış IO12'den hiç etkilenmesin istenirse flaş gerilimi eFuse ile 3.3 V'a sabitlenebilir:
> `espefuse.py --port /dev/ttyUSB0 set_flash_voltage 3.3V`. Yazılımda eFuse yakan hiçbir şey yoktur ve `derle.sh` de bunu yapmaz.
> Kart IO12 yüzünden açılmıyorsa ve sebebi ölçüldüyse elle çalıştırılır. Başka bir ESP32 kartında çalıştırma.

## Bellek: hepsi birlikte sığıyor mu?

**Kısa cevap:** Flash'a rahat sığıyor. RAM'e **hesapta sığıyor ama pay dar** (tahmini 30–40 KB boş). Kesin cevabı ancak
ilk kart verir: uygulamadan ya da nRF Connect'ten `BELLEK` yazınca gerçek sayılar gelir.

### Ölçülen (derleme çıktısından)

| | Müzik + arama + BLE + kamera | `KLASIK_BT=0` |
|---|---|---|
| Program | 1.235.702 bayt, uygulama bölümünün %36'sı | 1.230.110 bayt |
| Sabit RAM (.data + .bss) | 58.856 bayt | 58.816 bayt |
| Açılışta boş iç RAM (ELF'ten hesap) | **232.520 bayt (227 KB)** | hesaplanmadı |

Klasik Bluetooth'u çıkarmak flash'ta neredeyse hiçbir şey kazandırmaz: çekirdeğin hazır Bluetooth kütüphanesi bütün olarak bağlanıyor.
Bluetooth denetleyicisinin sabit 56 KB'ı 227 KB'ın dışındadır, zaten düşülmüştür.

### Tahmin (kart olmadan)

| İç RAM kullanan | KB | Kaynak |
|---|---|---|
| Kamera için ayrılan kesintisiz yer | 38 | kod: sürücü her açılışta tek parça 32 KB DMA ister |
| I2S DMA (iki yön) + ses görevi | 16 | kod |
| Sistem görevleri (loop, zamanlayıcı, boşta…) | ~30 | sdkconfig + pay |
| Bluetooth denetleyicisi, sabit yerin üstü | ~64 | Espressif: iki kipli toplam 120 KB, 56'sı sabit |
| Bluedroid görev yığınları | 16 | sdkconfig |
| Bluedroid A2DP/AVRCP/SDP, sabit kısım dışında | ~55 | Espressif: çalışırken toplam 85 KB, 14'ü sabit, 16'sı yığın |
| GATT sunucusu + HFP eki | ~15 | **kendi tahminim, yayımlanmış sayı bulamadım** |
| **Toplam** | **~234** | 227 KB'tan **fazla** |

Yani hiçbir önlem alınmazsa ~7 KB **sığmıyor**. Kazandıran önlem: son iki satır (~70 KB) sıradan `malloc` ile ayrılıyor. Yazılım
256 bayttan büyük `malloc`'ları PSRAM'e yönlendiriyor. Espressif, Bluedroid'i PSRAM'e almanın "neredeyse 50 KB" kazandırdığını yazıyor.
Buna göre **30–40 KB boş** kalması beklenir.
([Espressif'in bellek sayıları](https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/bt/ble.html))

PSRAM bol: 2 MB'ın ~70 KB'ı ses tamponları, fotoğraf anında ek ~100–250 KB.

### Aynı anda çalışmayanlar

| İkili | Sonuç | Neden |
|---|---|---|
| **Kamera + arama** | arama varken `FOTO! ARAMA` | radyo, işlemci ve RAM payı; arama sesi kesilmesin |
| **Kamera + müzik** | müzik duraklar, fotoğraf bitince sürer | aynı |
| Remi sesi + müzik | müzik duraklar, cevap bitince sürer | tek I2S, tek örnekleme hızı |
| Remi sesi + arama | arama önceliklidir | aynı |

Bunlar aynı anda **bağlı** durabilir, yalnız aynı anda **çalışmazlar**. İlk kartta `BELLEK` kötü çıkarsa (en büyük blok 38 KB'ın altında
kalıp `FOTO! BELLEK` gelirse) ayrılması gereken ikili **kamera ile klasik Bluetooth** olur: fotoğraf anında müzik/arama bağlantısı
kapatılıp sonra açılır. BLE her durumda kalır.

`BELLEK` cevabı: `BELLEK:<boş iç RAM>|<en büyük DMA bloğu>|<açılıştan beri en az>|<boş PSRAM>` (bayt).

## Nasıl çalışır

**Bluetooth.** NimBLE klasik Bluetooth ile birlikte çalışmadığı için BLE de Bluedroid'e taşındı. Telefon gözlüğü iki kez görür: Remi
uygulaması BLE'den, telefonun Bluetooth ayarları kulaklık olarak. Kulaklık eşleşmesi:

- Eşli telefon yokken gözlük kendiliğinden görünür, ayarlardan "Remi Gozluk" seçilir.
- Eşleştikten sonra gizlenir. İkinci telefon için uygulamadan `ESLES` gönderilir (2 dk görünür).
- Görünür değilken gelen yeni eşleşme silinir. Ekran olmadığı için eşleşmede şifre sorulmaz.
- Açılışta ve uygulama bağlanınca gözlük eşli telefonu kendisi arar.

**Ses.** Tek I2S (I2S1; I2S0 kamerada), iki yön birlikte. 32 bit stereo: mikrofon soldan okunur, hoparlör iki kanala da yazılır.
Remi 16 kHz, müzik 44,1/48 kHz, arama 8/16 kHz. Öncelik: arama > Remi > müzik. Telefonla saat farkı, blok başına en çok bir örnek atılarak
ya da yinelenerek kapatılır. **Yankı giderme yok**: aramada karşı taraf kendi sesini duyarsa hoparlör sesi kısılmalı.

**Dokunma.**

| Hareket | Remi bağlıyken | Aramada | Yalnız müzik bağlıyken |
|---|---|---|---|
| Basılı tut | konuş | – | – |
| 1 / 2 / 3 dokunuş | `DOKUN:n` (ya da fotoğraf) | gelen: 1 aç, 2+ reddet · sürerken: 2+ kapat | çal-duraklat / sonraki / önceki |
| Arkadan öne kaydır | ses artar | ses artar | ses artar |
| Önden arkaya kaydır | ses azalır | ses azalır | ses azalır |

Taban değeri kendini sıcaklığa ve neme göre ayarlar. 30 sn'den uzun "dokunma" su/ter sayılır ve taban yenilenir. Eşik %8 (`DOKUN_AC`)
bir **tahmin**: gerçek kasada `PED` komutuyla ölçülüp ayarlanmalı (`PED:<ham>/<taban>|…`, sırayla ön, orta, arka, takma).

**Takınca algılama.** 1 sn kararlı olunca `TAKILI:1`, çıkarınca `TAKILI:0`. Çıkarınca müzik durur, takınca kendiliğinden başlamaz.

**Kamera.** Boşta beslemesi kesik. Açılış: KAM_EN yüksek → 30 ms → sürücü → 3 kare at → çek. Kapanış: sürücü kapanır → **bütün kamera
hatları giriş ve çekmesiz** → KAM_EN düşük. Pil 3500 mV'un altındaysa `FOTO! PIL`. ESP32-CAM'deki brownout susturma kaldırıldı.

**Düşük pil.** Eşikler tek yerde, `remi_cekirdek.h`'nin pil bölümünde. İlk kartta ölçülüp ayarlanacak.

| Pil (kamera ve ses kapalıyken) | Ne olur |
|---|---|
| 3,60 V altı | Ses ile kamera birlikte çalışmamalı. Bu yazılımda zaten hiçbir gerilimde birlikte çalışmazlar, ek denetim yok |
| 3,50 V altı | Fotoğraf yok: `FOTO! PIL` |
| 3,40 V altı, 10 sn arayla 3 ölçüm üst üste | Uyarı sesi + `KAPANIYOR:PIL`, sonra derin uyku. `UYKU:0` bunu engellemez |

- Düşük pilden kapandıysa pil **3,60 V'un üstüne** çıkmadan açılmaz: dokununca yalnız uyarı sesi verip yeniden uyur. Bu bilgi
  flaşta durur, güç kesilse de unutulmaz. Şarj olunca kendiliğinden değil, dokununca açılır.
- Okuma 0 ya da 2,8–4,6 V dışındaysa (kopuk kablo, ölçüm hatası) hiçbir karar verilmez: ne kapanır ne fotoğrafı engeller.
- Müzik ya da arama sürerken ölçüme 50 mV eklenir (hattın ~0,5 Ω'luk düşüşü). Remi konuşurken ve fotoğrafta ölçülmez.
- Telefondaki yüzdede %0 = kapanma eşiği (`PIL_KAPAN`), %100 = 4,15 V. Eşik değişince yüzde de kendiliğinden kayar.
  Eski gözlükte %0 = 3,30 V'tu, yani aynı gerilimde yüzde artık biraz daha düşük görünür.

**İşlemci hızı.** Boşta 80, fotoğraf/müzik/aramada 160 MHz. Eski sürüm fotoğrafta 240'a çıkıyordu; bu, radyonun da kullandığı
PLL'i yeniden kurar ve Bluetooth açıkken güvenli değildir. 80 ↔ 160 geçişi PLL'e dokunmaz.

**Uyku.** 10 dk hiçbir bağlantı yoksa ya da `KAPAN` gelirse. Sırasıyla: amfi ve I2S kapanır → kamera kapanır → Bluetooth kapanır → derin uyku.
Üç kaydırma pad'inden biri uyandırır; takma pad'i uyandırmaz. Uyandıran dokunuş hareket sayılmaz. KAM_EN ve CTRL uykuda düşük tutulur.

## BLE'ye eklenenler (eski uygulama yok sayar)

| Yön | Satır |
|---|---|
| gözlük → telefon | `KAYDIR:ILERI\|<Remi sesi>`, `KAYDIR:GERI\|<Remi sesi>`, `TAKILI:0\|1`, `KAPANIYOR:PIL`, `BELLEK:…`, `PED:…` |
| telefon → gözlük | `ESLES`, `BELLEK`, `PED` |
| yeni nedenler | `FOTO! ARAMA`, `KAYIT:BITTI\|ARAMA`, `KAYIT:BITTI\|HATA` |

`KAYDIR` yalnız **Remi sesi gerçekten değişince** gider. Müzik ya da arama sesi kaydırıldığında gitmez: telefon kendi
göstergesini müzikte AVRCP, aramada HFP bildirimiyle günceller. Ses zaten 0 ya da 100'deyken de gitmez.

Sürüm `PIL:` satırında `t1`.

## Denenecekler (hepsi DENENMEDİ)

1. **Açılış ve PSRAM:** `HATA_AYIKLA=1` ile `PSRAM var`, makul pil değeri ve `BELLEK` satırı. Kart parmak dokunma pad'indeyken de açılmalı.
2. **Bellek:** her durumda `BELLEK` yaz: boşta, müzik çalarken, aramada, 20 fotoğraftan sonra. Üçüncü sayı 15 KB'ın üstünde kalmalı.
3. **Mikrofon/amfi pinleri (7/0):** bip duyuluyor mu, kayıt geliyor mu. Düşük hızda (8/16 kHz) mikrofon gürültüsü.
4. **Eski uygulama:** bağlanma, konuş-cevap, 1/2/3 dokunuş, `SES:`, `MIK:`, `BUL`, `KAPAN`.
5. **Fotoğraf:** QVGA/VGA/SVGA, arka arkaya 20 kez, aktarım ortasında yeni `FOTO`. 160 MHz'te kare bozuluyor mu? KAM_EN kapanınca 2,8 V hattı
   gerçekten 0'a iniyor mu, LED sönüyor mu?
6. **Müzik:** eşleşme, 1 saat kesintisiz çalma, BLE bağlıyken takılma, telefondan ses ayarı.
7. **Arama:** gelen/giden, aç/reddet/kapat, iki yönde ses, yankı.
8. **Geçişler:** müzik çalarken Remi'yle konuş, fotoğraf çek, arama al. Müzik geri geliyor mu?
9. **Dokunma:** kasanın içinden `PED` değerleri, eşik, kaydırma yönü, yanlış tetik (saç, ter, şarj kablosu).
10. **Takma:** tak/çıkar, takılıyken açma.
11. **Uyku:** akım, üç pad'den uyanma, uyanınca açılışta takılmama (IO0, IO12).
12. **Pil:** multimetreyle karşılaştır; müzik ve fotoğraf sırasında gerilim düşüp kart sıfırlanıyor mu.
    Ayarlı güç kaynağıyla 3,45 V'ta `FOTO! PIL`, 3,35 V'ta ~30 sn'de kapanma, 3,55 V'ta açılmama, 3,65 V'ta açılma. Pil hattını
    yük altında ölç, eşikleri buna göre düzelt.
