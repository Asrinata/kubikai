# Remi Gözlük v2: kameralı, PCB'li (ortak plan)

Bu belge bütün bulut oturumlarının ortak sözleşmesidir. Pin, ölçü ya da BLE protokolü değişirse
**önce bu belgeyi güncelle**, sonra kendi işini. Eski (kamerasız) gözlüğün dosyaları depodan
kaldırıldı ama git geçmişinde duruyor:

```
git show fa83b60^:gozluk/HER_SEY.md
git show fa83b60^:gozluk/RemiGozluk/RemiGozluk.ino
git show fa83b60^:gozluk/kasa/gozluk.scad
```

## 1. Neden ESP32-CAM

- Eldeki **ESP32-C3'ün kamera (DVP) arayüzü yok**; OV2640 doğrudan bağlanamaz.
- Tek ek parça: **ESP32-CAM (AI-Thinker) + OV2640** (Türkiye'de ~₺220–530). İçinde kendi ESP32'si,
  4 MB PSRAM'i ve kamerası var; gözlüğün beyni olur, C3 yedekte kalır.
- Diğer her şey eskisinden: INMP441, PAM8302 + hoparlör, TTP223, TP4056 (R3 = 10 kΩ), LiPo, anahtar.
- Alternatif (bütçe dışı ~₺950): XIAO ESP32S3 Sense. Çok daha küçük, şarj devresi üstünde. Bütçe
  artarsa PCB'yi buna göre ikinci varyant olarak çiz.

## 2. Pinler (ESP32-CAM, AI-Thinker)

Kameranın kullandıkları (dokunma): 0, 5, 18, 19, 21, 22, 23, 25, 26, 27, 32 (PWDN), 34, 35, 36, 39.
PSRAM: 16, 17. Flaş LED: 4. Kırmızı LED: 33. Seri: 1 (TX), 3 (RX).

| İş | GPIO | Not |
|---|---|---|
| INMP441 SCK | 14 | I2S1 |
| INMP441 WS | 15 | I2S1 (açılışta yüksek olması sorun değil) |
| INMP441 SD | 13 | giriş |
| Ses çıkışı | 12 | LEDC PWM ya da sigma-delta → 1 kΩ → PAM8302 A+, A+–GND arası 22 nF. **GPIO12 açılış pini:** kartı ilk yüklemede `espefuse.py set_flash_voltage 3.3V` ile sabitle (geri alınamaz, ESP32-CAM'in flaşı zaten 3.3 V) |
| TTP223 OUT | 2 | RTC pini, ext0 ile uykudan uyandırır |
| PAM8302 SD | 3 (RX) | isteğe bağlı, açılıştan sonra çıkış olarak kullanılır; seri günlük TX'ten (1) akmaya devam eder |
| Kamera güç kesme | 32 | PWDN, fotoğraf yokken kamera kapalı |
| Pil ölçümü | 33 | ADC1_CH5. Pil+ (anahtardan sonra) → **82 kΩ** → GPIO33 → **100 kΩ** → GND, GPIO33–GND arası **100 nF**. Kart üstü kırmızı LED artık LED olarak kullanılmaz (ayrıntı: `RemiGozlukCam/README.md`, "Pil ölçümü") |

I2S0 kamerada, mikrofon **I2S1**'de. Klasik ESP32'de PDM TX yalnız I2S0'da olduğu için ses çıkışı PWM/sigma-delta.

## 3. Güç

```
LiPo ─ TP4056 (B+/B−) ─ OUT+ ─ anahtar ─┬─ [J1 seçimi] ─ ESP32-CAM
                                         └─ PAM8302 VIN
J1 = A: pil → ESP32-CAM 5V pini (karttaki AMS1117 ile). Ek parça yok. Pil ~3.6 V altına inince kararsız olabilir.
J1 = B: pil → HT7333 (TO-92, ~₺10) → ESP32-CAM 3V3 pini. Düşük düşümlü; A çalışmazsa buna geç.
```

PCB'de ikisinin de yeri olsun (3 pinli jumper ya da lehim köprüsü), HT7333 için 100 µF + 10 µF delikli elektrolitik.

## 4. PCB kuralları

- **Sadece delikli (THT) parça.** Hazır modüller (ESP32-CAM, INMP441, PAM8302, TTP223, TP4056) zaten
  dizili geldiği için sorun değil; bizim lehimleyeceğimiz her şey delikli olsun (1 kΩ, 22 nF, HT7333, elektrolitikler, jumper).
- Önce **tek yüz bakır** dene (evde ütü/toner ile de çıkabilsin); olmazsa 2 kat, JLCPCB'ye hazır gerber.
- Sağ sapa girer. ESP32-CAM 27 × 40.5 mm, en ince montaj: kart PCB'ye pinleriyle düz lehimlenir (dişi header yok).
  Sap içi kalınlık bütçesi ~9 mm (ESP32-CAM + PCB + kapak). Kesin dış hat KiCad oturumunda çıkar, buraya yazılır:
  `gozluk/pcb/dis_hat.svg` + aşağıdaki ölçü tablosu.
- Kamera lensi gözlüğün **önüne** bakmalı (menteşe yanından). OV2640'ın kısa kablosu yetmezse 75 mm kablolu
  OV2640 (AliExpress ~₺150–250) kullanılır.
- Saplar arasında yine sadece 2 kablo: + (anahtardan sonra) ve GND.

| Ölçü | Değer |
|---|---|
| PCB dış hat | (KiCad oturumu dolduracak) |
| PCB kalınlığı | 0.8 mm (tercih) |
| Montaj delikleri | (KiCad oturumu dolduracak) |

## 5. BLE protokolü (eskisi aynen + fotoğraf)

Servis ve eski karakteristikler değişmez (`5e3a0001..0004-7265-6d69-2d67-6f7a6c756b00`). Eklenen:

| UUID | Ne | Yön |
|---|---|---|
| `5e3a0005-7265-6d69-2d67-6f7a6c756b00` | Fotoğraf parçaları | notify, gözlük → telefon |

- Telefon KONTROL'e `FOTO` (ya da `FOTO:QVGA` / `FOTO:VGA` / `FOTO:SVGA`) yazar. Varsayılan VGA, JPEG kalite 12.
- Gözlük KONTROL'den `FOTO+ <bayt> <crc32 hex>` gönderir, sonra 0005'ten parçalar: 2 bayt sıra no (LE) + veri
  (MTU − 5'e kadar). Bitince KONTROL'den `FOTO.` ; hata olursa `FOTO! <neden>`.
- Gözlükte 2 dokunuş (ayarlanabilir) → `FOTO` isteğini gözlük kendisi başlatır; telefon "ne görüyorsun"
  için Remi'nin görüntü modeline sorar ve cevabı seslendirir.
- Ses akışı fotoğraf gönderilirken durur. Kayıt sürüyorsa `KAYIT:BITTI|FOTO`, çalma sürüyorsa `CALMA:KESILDI` gelir.
- `<bayt>` onluk, `<crc32 hex>` 8 haneli küçük harf; CRC-32 = IEEE 802.3 / zlib (`java.util.zip.CRC32` ile aynı).
- Sıra no 0'dan başlar, her parçada 1 artar; telefon eksik/yinelenen sıra görürse fotoğrafı atar.
- Parça boyu bağlantıdaki MTU'ya göre değişir (MTU 247 → 242 bayt veri); telefon boyu sabit varsaymasın.
- `FOTO! <neden>` nedenleri: `ABONE` (0005'e abone olunmamış), `BOYUT` (bilinmeyen boyut), `PIL` (pil kamera için
  fazla düşük), `BELLEK` (PSRAM yok / yer yok), `KAMERA` (kamera açılamadı), `CEKIM` (kare alınamadı), `ZAMAN`
  (gönderim 20 sn'de bitmedi ya da bir parça 3.5 sn takıldı). Bağlantı koparsa mesaj gönderilemez; telefon yarım fotoğrafı atar.
- Aktarım sürerken yeni `FOTO` gelirse gözlük eskisini sessizce bırakır (`FOTO.`/`FOTO!` göndermez) ve yeniyi
  baştan, yeni `FOTO+` ile gönderir.
- Dokunuşla fotoğraf: yalnız telefon 0005'e **abone olmuşsa** çalışır (eski uygulama abone olmadığı için onun için
  her şey eskisi gibi: `DOKUN:n` gider). Abone varken ayarlı dokunuş sayısında `DOKUN:n` yerine önce `FOTO:DOKUN`
  satırı, sonra normal `FOTO+ ...` akışı gelir. Telefon bunu "ne görüyorsun" diye yorumlar.
- Ayar: telefon KONTROL'e `FOTODOKUN:<0..3>` yazar (0 = kapalı, varsayılan 2). Gözlük bunu hatırlar.

## 6. Görev dağılımı (bulut oturumları)

| # | Oturum | Dal | Çıktı |
|---|---|---|---|
| 1 | PCB (KiCad) | `claude/gozluk-pcb` | `gozluk/pcb/` KiCad projesi, ERC/DRC temiz, gerber zip, BOM, dış hat SVG, STEP |
| 2 | Firmware | `claude/gozluk-firmware` | `gozluk/RemiGozlukCam/` ESP32-CAM için port + kamera, `arduino-cli` ile derlenir |
| 3 | Kasa | `claude/gozluk-kasa` | `gozluk/kasa/` eski scad'den sağ sap v2 + kamera penceresi + cam yuvası, STL'ler |
| 4 | Android | `claude/gozluk-android` | Remi Gözlük: fotoğraf alma, "ne görüyorsun", galeri; `./gradlew assembleDebug` geçer |

Sıra: 1 ve 2 hemen başlar. 3, PCB dış hattı yazılınca kesinleşir (ESP32-CAM ölçüsüyle taslak başlayabilir).
4, protokol bölüm 5'e göre hemen başlar. Gerçek kart elde denenince çıkan sorunlar
`gozluk/DENEME_NOTLARI.md`'ye yazılır ve ilgili oturuma iletilir.

## 7. Lens (gözlük camı)

- **En kolay:** herhangi bir optikçiye çerçeveyi (ya da çerçevenin cam şablonunu) götür, "numarasız organik cam,
  bu çerçeveye kesin" de. İstersen mavi ışık filtreli ya da güneş camı.
- **En ucuz:** ucuz numarasız şeffaf gözlük al, camını sök, çerçevenin cam yuvasını o cama göre ölçüp bas.
- **Prototip:** 2 mm şeffaf pleksi, lazer kesimciye `cam.svg` ile kestir (optik olarak zayıf, deneme için).
- Kamera lensi OV2640 ile birlikte gelir; geniş açı (120°/160°) istenirse 75 mm kablolu modül o seçenekle alınır.
