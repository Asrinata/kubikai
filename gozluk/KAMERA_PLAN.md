# Remi Gözlük v3: ince kameralı gözlük, kendi kartımız ve kendi kasamızla (ortak plan)

Bu belge bütün bulut oturumlarının ortak sözleşmesidir. **Tek sahibi ana oturumdur**
(`claude/jolly-cannon-it47nx`). Diğer oturumlar değişikliği mesajla önerir.

> **22 Aralık 2026 kararı:** Hazır gözlük alınmıyor, kart ve kasa bizim. ESP32-CAM'li tasarım **iptal**
> (27 × 40 mm, ince sapa sığmıyor). SMD serbest ama **elle kolay lehimlenen** ve **kolay bulunan** parça şart.
> Kart büyük ihtimalle **Pratik PCB**'de basılacak. Eski plan: `git show 185a8dd:gozluk/KAMERA_PLAN.md`

> **Tasarım kuralı (kullanıcı kararı):** Kasa yasal ve bize ait olacak. Meta, Ray-Ban ya da Blink'in çerçevesi
> **kopyalanmaz, izlenmez, modeli kullanılmaz**; yükleyen "CC BY" yazsa bile. Yalnız CC0, MIT ya da atıflı CC BY gibi serbest
> kaynaklardan, marka kopyası olmayanlar ve kendi çizimimiz. Her biçimin kaynağı ve lisansı `gozluk/kasa/README.md`'ye yazılır.

Aşağıda **[doğrulandı]** yazmayan ölçü ve pinler öneridir; ilgili oturum veri sayfasından kontrol eder.

## 1. Beyin: LilyGO T-Micro32 Plus

- İçinde ESP32-PICO, **8 MB flash + 2 MB PSRAM**. Klasik Bluetooth var; müzik (A2DP) ve arama (HFP) bunu ister,
  ESP32-S3 ve C3'te yok.
- **Kenarları delikli (castellated)**, havya ile elle lehimlenir **[doğrulandı: ürün fotoğrafı]**. Kendi seramik anteni var.
- LilyGO mağazasında 6,54 $, stokta (22 Aralık 2026) **[doğrulandı]**. Türkiye'deki üç mağazada bulunamadı.
- Genişlik ~13,2 mm, boy ~19,2 mm. Fotoğraf oranı bununla uyumlu, **kesin ölçü ve yükseklik LilyGO çiziminden alınacak**.
- **Yedek:** ESP32-WROVER (Türkiye'de stokta, ₺375–540). O da kenardan lehimlenir ama 18 mm geniş; sap ~21 mm olur.

## 2. Pin önerisi

Modülde çıkan pinler **[doğrulandı: LilyGO pin şeması]**: 0, 1, 2, 3, 4, 5, 7, 8, 12, 13, 14, 15, 19, 20, 21, 22, 25, 26, 27,
32, 33 ve yalnız giriş olan 34–39.

| İş | GPIO | Not |
|---|---|---|
| Kamera Y2–Y7 | 34, 35, 36, 37, 38, 39 | yalnız giriş pinleri |
| Kamera Y8, Y9 | 25, 26 | |
| PCLK, VSYNC, HREF, XCLK | 21, 5, 19, 20 | |
| SIOD, SIOC | 8, 7 | |
| **KAM_EN** | 22 | Kamera regülatörünü açar. **Uyarı LED'i aynı hatta**: kamera açıkken LED yazılımla söndürülemez |
| I2S BCK, WS | 13, 15 | mikrofon ve amfi ortak (I2S1; I2S0 kamerada) |
| I2S amfi DIN | 4 | |
| I2S mikrofon SD | 2 | açılışta yüksek olmamalı |
| Kaydırmalı dokunma | 32, 33, 27 | T9, T8, T7: sap dışına bakan 3 bakır pad |
| Takınca algılama | 12 | T5: şakağa bakan bakır pad. Açılışta düşük kalmalı |
| Pil ölçümü | 14 | ADC2, yalnız Wi-Fi kapalıyken okunur |
| Programlama | 0, 1, 3, EN | test pad'leri: 3V3, GND, TX, RX, IO0, EN |

Boş pin kalmıyor. PCB oturumu açılış (strapping) kurallarını kontrol edip kesin tabloyu ana oturuma yollar.

## 3. Devre parçaları

Seçim sırası: Türkiye'de var mı → bacakları dışarıda mı (SOT-23, SOP-8, 0603) → sığıyor mu. **QFN/BGA yok, 0402 yok.**

| İş | Parça | Kılıf | Bulunurluk |
|---|---|---|---|
| Şarj | MCP73831T, Rprog 10 kΩ = 100 mA | SOT-23-5 | Motorobit ₺21, Direnç.net ₺57,60 |
| USB-C (yalnız şarj) | 6 pin dişi | SMD | Motorobit ₺5,25. CC1 ve CC2'ye 5,1 kΩ |
| 3,3 V | RT9013-33 / ME6211C33 / AP2112K-3.3 | SOT-23-5 | bakılan 3 mağazada yok |
| Kamera 2,8 V ve 1,2 V | XC6206 ya da ME6211 ailesi, EN'li olan | SOT-23(-5) | bakılan 3 mağazada yok |
| Amfi | NS4168 (I2S) | SOP-8 tipi | bakılan 3 mağazada yok |
| Mikrofon | INMP441 | altı pad'li | Eldeki modül ~14 mm yuvarlak. Çıplak çip havya ile olmaz: ya modül, ya dizgiyi Pratik PCB yapar |
| Kamera | OV2640, 24 pin 0,5 mm uçlu, uzun kablolu | FPC | Motorobit'te Deneyap OV2640 ₺276 (kablo boyu bakılacak) |
| Kamera soketi | 24 pin 0,5 mm FPC | SMD | bakılan 3 mağazada yok |
| Hoparlör | ~15 × 11 × 3,5 mm, 8 Ω | telle/yaylı | Eldeki 20 × 30 mm sapa **sığmaz** |
| Pil | 250 mAh korumalı LiPo, en çok 5 × 12 × 45 mm | | ölçüsü araştırılacak |

24 pin FPC soketinin gövdesi ~16 mm; 14,5 mm karta **enine sığmaz, boyuna konur** (kablo 90° katlanır).

## 4. Kart ve sap ölçüleri

| Ölçü | Sınır |
|---|---|
| Kart | en çok **14,5 × 46 mm**, 2 kat, 0,8 mm |
| Üst yüz (modül tarafı) / alt yüz parça yüksekliği | modül yüksekliği / en çok 1,4 mm |
| Sağ sap, elektronik bölgesi | dıştan en çok **17,5 mm yüksek, 7,5 mm kalın**; arkaya doğru ~10 mm'ye incelir |
| Sol sap | pil burada: en çok 7,5 mm kalın × 15 mm yüksek, kulağa doğru ~10 mm'ye incelir. Kendi kapağı var |
| Anten ucu | altında ve çevresinde bakır, pil ve hoparlör yok |

**Yerleşim (22 Aralık 2026, kasa ölçümüyle kesinleşti):** kart ve hoparlör sağ sapta, **pil sol sapta**. Üçü tek sapa
sığmıyor: 111,4 mm gerekiyor, kulak kıvrımına kadar 96 mm var. Sağda sıra: menteşe → kart → hoparlör (kulağın yanında).

- Dışarıda kablo yok. Sağ menteşeden kameranın yassı kablosu ve pil hattı, sol menteşeden yalnız pil hattı geçer.
- Pil hattı 2 damarlı, çok telli, silikon kılıflı ince kablo; çerçevenin arkasında gömülü kanalda. Menteşede her katlamada
  büküldüğü için tek telli ya da emaye tel **kullanılmaz**, iki yanda kabloya gerilme payı bırakılır.
- Pil **kendi koruma devresi olan** (PCM) hücre olacak: hat çerçevede ezilip kısa devre olursa akımı pilin yanında keser.
- Kablo kanalı köprünün derinliğini 8 mm'nin altına indirmez; gerekirse köprü kanal kadar kalınlaştırılır.
- Kartta BAT+/BAT− pad'leri **menteşe tarafındaki uçta** şart, öbür uçta da durabilir.

**Kamera ve LED** sağ ön köşede. LED kartın ön kenarında, ışığı 2–3 mm şeffaf çubukla öne taşınır (tel yok). Kamera
ve LED tek yuvada, köşe tasarımı bize özgü; sol köşede sahte halka yok.

### Ön gövde ve sağlamlık

Kullanıcı görünümü onayladı (22 Aralık 2026): `gozluk/kasa_govde/on_govde.stl`. Kaynağı Marius.Eder, CC BY 4.0; atıf
şartı `gozluk/kasa_govde/KAYNAK.md`'de. Kullanıcı isteği: **"kalın ve kaliteli olsun, çıt diye kırılmasın."**

- Köprü derinliği en az 8 mm. Cam kanalı ve kamera cebi açıldıktan sonra hiçbir taşıyıcı duvar 2 mm'nin altına inmez.
- Hesap yükü: menteşeden 100 mm geride yana **20 N**. Hiçbir kesitte 35 MPa aşılmaz (PETG için).
- **Katlanma "asıl Remi" gibi** (kullanıcı isteği, 22 Aralık 2026): dışarıdan düz yüz ve tek ince dikey derz, kulak ya da vida
  görünmez. Örnek geometri ve test: `gozluk/kasa_govde/mentese.py`, görüntü `mentese.png`.
  - İlk Remi'nin (v1) menteşesi içe katlanamıyordu: iç durdurucu 90°'de 329 mm³ çakışıyor. Bu yüzden pim **iç yüze** alındı.
  - Sap açılınca dış yüzler alın alına dayanır, durdurucu budur (dışa 1,5°'de temas). İçe 0–90° çakışma yok.
  - Sol menteşe 6,5 mm geride: sağ sap 90°, sol sap 85° katlanınca üst üste yatar, değmez.
  - Her yanda üstten ve alttan iki kısa **çelik** pim (Ø2 mm), ortada kablo penceresi (sağda 8,7 mm, solda 3 mm).
  - Pim filament olmaz. Boğum duvarı en az 2 mm. Sağ menteşe sınırda: 20 N'da duvar 37 MPa, pim yatağı 46 MPa; kasa güçlendirecek.
- İçi boş sağ sap: duvar en az 1,4 mm (yalnız dokunma ve algılama pad'lerinin önünde 1 mm), kapak vidalı ya da yapıştırmalı.
- İç köşelerde en az 1 mm yuvarlatma. Malzeme PETG ya da naylon (PA12); **PLA değil**, kırılgan.
- Ön gövde ön yüzü tablaya, saplar yan yatık basılır ki katmanlar yük yönünde ayrılmasın.
- Kart siparişinden bağımsız ilk deneme: yalnız köprü parçası basılıp elle bükülerek denenir.

### Pratik PCB kuralları **[doğrulandı: pratikpcb.com/pcb-tasarim-sablonu]**

| | Yurt dışı üretim | Yerli üretim (en çok 2 kat) | Bizim hedef |
|---|---|---|---|
| İz genişliği | 0,10 (önerilen 0,16) | 0,20 (0,25) | **0,20** |
| İz aralığı | 0,20 (0,25) | 0,20 (0,25) | **0,20** |
| Delik | 0,30 (0,35) | 0,35 (0,45) | **0,35** |
| Via pad | 0,55 (0,70) | 0,90 (1,00) | **0,70**, yer varsa 0,90 |
| Bakır dolgu boşluğu | 0,15 (0,25) | 0,25 (0,30) | **0,25** |

Siteye göre 5–10 adet prototip Çin'de üretiliyor, yani soldaki sütun geçerli. En az 5 adet. Sitedeki fiyat kayıtlarında
2 kat, 0,8 mm, küçük kart örneklerinin çoğu **₺1.800–2.400** (5 adet, KDV dahil). Büyük panelde 0,8 mm çok pahalı: panel yapma.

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
  (gönderim 20 sn'de bitmedi). Bağlantı koparsa mesaj gönderilemez; telefon yarım fotoğrafı atar.
- Dokunuşla fotoğraf: yalnız telefon 0005'e **abone olmuşsa** çalışır (eski uygulama abone olmadığı için onun için
  her şey eskisi gibi: `DOKUN:n` gider). Abone varken ayarlı dokunuş sayısında `DOKUN:n` yerine önce `FOTO:DOKUN`
  satırı, sonra normal `FOTO+ ...` akışı gelir. Telefon bunu "ne görüyorsun" diye yorumlar.
- Ayar: telefon KONTROL'e `FOTODOKUN:<0..3>` yazar (0 = kapalı, **varsayılan 0**). Gözlük bunu hatırlar.

Telefon tarafı (Android oturumu, ayrıntı `gozluk/ANDROID_KAMERA.md`):

- 0005 yoksa gözlük eski (kamerasız) sayılır; kamera özellikleri uygulamada gizlenir.
- Zaman aşımı: `FOTO` sonrası `FOTO+` için 8 sn, parçalar arası 4 sn sessizlik, toplam 45 sn.
- Eksik parça, CRC hatası ya da zaman aşımında telefon **bir kez** yeniden düz `FOTO` ister. Gözlük aktarım
  ortasında yeni `FOTO` alırsa eldekini bitirir ya da bırakır, sonra yenisini baştan gönderir.
- Aktarım sürerken telefon 0004'ten ses göndermez.
- **`FOTODOKUN` varsayılanı 0 (kapalı).** Telefon her bağlanışta ve ayar değişince `FOTODOKUN:<n>` gönderir:
  kamera açık ve bir dokunuşa "Fotoğraf çek" atanmışsa n o dokunuş sayısı, değilse 0. Böylece kamera uygulamada
  kapalıyken gözlük dokunuşla fotoğraf çekmez ve 2 dokunuşun eski eylemi (müzik vb.) bozulmaz.

## 6. Görev dağılımı (bulut oturumları)

| # | Oturum | Dal | Şimdi ne yapıyor |
|---|---|---|---|
| 1 | PCB (KiCad) | `claude/gozluk-pcb` | Yeni kart: bölüm 1–4. ERC/DRC temiz, gerber, BOM (mağaza bağlantılı), STEP, `dis_hat.svg` |
| 2 | Kasa | `claude/gozluk-kasa` | Kasa v4: onaylanan ön gövde (`gozluk/kasa_govde/`), çelik pimli menteşe, içi boş sağ sap |
| 3 | Firmware | `claude/gozluk-firmware` | **Bekliyor**: kesin pin tablosu gelince T-Micro32 Plus'a taşıma, A2DP ve HFP |
| 4 | Android | `claude/gozluk-android` | Bitti, BLE protokolü aynı kaldığı için değişiklik yok |

**Sipariş verilmeden önce:** ERC ve DRC temiz, kart STEP'i sapın içinde çakışmasız, kartın 1:1 kâğıt çıktısı gerçek
parçalarla denenmiş olmalı. Klasik Bluetooth + BLE + kameranın 2 MB PSRAM ile birlikte çalışması **kanıtlanmadı**; ilk kart bunun denemesi.

## 7. Lens (gözlük camı)

- **En kolay:** herhangi bir optikçiye çerçeveyi (ya da çerçevenin cam şablonunu) götür, "numarasız organik cam,
  bu çerçeveye kesin" de. İstersen mavi ışık filtreli ya da güneş camı.
- **En ucuz:** ucuz numarasız şeffaf gözlük al, camını sök, çerçevenin cam yuvasını o cama göre ölçüp bas.
- **Prototip:** 2 mm şeffaf pleksi, lazer kesimciye `cam.svg` ile kestir (optik olarak zayıf, deneme için).
- Kamera lensi OV2640 ile birlikte gelir; geniş açı (120°/160°) istenirse 75 mm kablolu modül o seçenekle alınır.
