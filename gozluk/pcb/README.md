# Remi Gözlük kartı (kameralı, sağ sap)

46 × 14,5 mm, 2 kat, 0,8 mm kalınlık. ERC 0, DRC 0, şema-kart farkı 0 (`uretim/ERC.rpt`, `uretim/DRC.rpt`).
**Bu kart henüz basılmadı ve denenmedi.** Temiz ERC/DRC çizimin tutarlı olduğunu gösterir, çalıştığını kanıtlamaz.

| | |
|---|---|
| ![](gorsel/3b_top.png) | ![](gorsel/3b_bottom.png) |
| Şakak yüzü (modül) | Dış yüz (dokunma) |

## Dosyalar

| Dosya | Ne |
|---|---|
| `uretim/gozluk_kart_gerber.zip` | Üreticiye gidecek dosya (gerber + delik) |
| `uretim/BOM.md`, `BOM.csv` | Parça listesi, fiyat, bağlantı |
| `uretim/gozluk_kart_konum.csv` | Dizgi koordinatları |
| `uretim/1e1_sakak_yuzu.pdf`, `1e1_dis_yuz.pdf` | 1:1 baskı (dış yüz, o yüze bakıldığı gibi) |
| `uretim/gozluk_kart.step`, `dis_hat.svg` | Kasa tasarımı için 3B model ve ölçülü çizim |
| `uretim/sema.pdf` | Şema |
| `uret/` | Her şeyi üreten betikler. Devre tek listede: `uret/devre.py`. Yeniden üretmek: `python3 sema.py && python3 kart.py && ./cikti.sh` |

## Sipariş vermeden önce (atlama)

1. **Modülü al, 1:1 PDF'i "gerçek boyut" ayarıyla bas, modülü üstüne koy.** Modülün pad ölçüleri ürün fotoğrafından çıkarıldı; üretici çizimi bulunamadı. Kâğıtta kart 46,0 mm ölçülmeli ve bütün kenar pad'leri oturmalı.
2. **ÖLÇ:** modülün yüksekliğini kumpasla ölç. Çizimdeki 2,6 mm **tahmindir**, kasayı kesinleştirmeden önce şart.
3. FPC soketini ve USB-C'yi de aynı kâğıtta dene.
4. Mikrofonun (ICS-43434) bacakları altındadır, havyayla olmaz. Fabrikaya dizdir ya da sıcak hava + krem lehim kullan.
   - **Üretimi bitmiş bir parça.** DigiKey 22.12.2026'da "Obsolete" gösteriyor, 42.285 adet kalmış (3,92 $). LCSC'de o gün 4.461 adet vardı. Aynı ayak izine uyduğu doğrulanmış bir yedek **bulamadım**; birkaç yedekle birlikte al.
   - Pratik PCB sitesinde prototipten seri üretime SMD dizgi yaptığını yazıyor. En az adet, yalnız tek parça dizme, müşterinin getirdiği parçayı kabul etme ve dizgi fiyatı **sitede yazmıyor**; siparişten önce sorulmalı.

Sipariş ayarı: 2 kat, 0,8 mm, en küçük iz/aralık 0,20, delik 0,35, via pad 0,70. Yerli üretim 0,90 via pad isterse bu kart uymaz; yurt dışı üretim seçilmeli.

## Lehim sırası

İnce uç, bol flux, 0,5 mm lehim. 3. adımdan sonra her adımda kısa devre ölç (aşağıdaki tablo).

1. **MK1 mikrofon** (fabrika dizmediyse): sıcak hava. Deliğine flux ve lehim kaçmasın; sonra delik bantla kapalı kalsın.
2. **U6 amfi**: altındaki ısı pad'ini ince lehimle, sıcak havayla oturt, sonra 8 bacağı lehimle. Nokta USB'nin aksi tarafında, alt kenara yakın.
3. **Dış yüz**: U2, U3, U4, U5 (dördü de SOT-23-5; **birbirine çok benzer, tek tek çıkarıp tak**), sonra dirençler ve kondansatörler.
4. **J1 kamera soketi**: iki yan pad'i tuttur, hizala, 24 bacağı sürükleyerek lehimle; köprüleri örgüyle al.
5. **J2 USB-C**: önce gövde ayakları, sonra 6 bacak.
6. **D1 LED**: eksi (katot, yeşil çizgi/üçgen ucu) alt kenara bakar.
7. **U1 modül**: anten arka uca. Bir köşeyi tuttur, hizala, karşı köşe, sonra kenarlar. Altındaki orta pad lehimlenmez.
8. **Kablolar en son**: hoparlör H+ / H-, pil + / - (menteşe tarafı; arka uçtaki çift yedektir, ikisi birbirine bağlıdır). **Pil bağlamadan aşağıdaki ölçümleri bitir.**

## Enerji vermeden önce multimetre

Pil ve USB takılı değilken. Eksi uç hep GND (dış yüzde IO0 ile TX arasındaki yazısız yuvarlak pad ya da pil -).

| Ölçüm | Yer | Olması gereken |
|---|---|---|
| Pil + ↔ GND | menteşe tarafı pedleri | bip yok; yaklaşık 200k (ilk anda değer yükselir) |
| 3V3 ↔ GND | "3V3" pad'i | bip yok |
| 5V ↔ GND | C1'in iki ucu | bip yok |
| Kamera 2,8 V ↔ GND | C9'un iki ucu | bip yok |
| Kamera 1,2 V ↔ GND | C10'un iki ucu | bip yok |
| Pil + ↔ 3V3 | | bip yok |
| Pil + ↔ 5V | | bip yok |
| Kamera 2,8 V ↔ 1,2 V | C9 ↔ C10 | bip yok |
| H+ ↔ H-, H+ ↔ GND, H- ↔ GND (hoparlörsüz) | | bip yok |
| J1'de komşu bacaklar | | bip yok |

## Kamera kablosunun yönü (mutlaka, enerjisiz)

Soket iki yüzden de temas eder, yani **ters takılan kablo da "oturur"** ve kamerayı yakabilir.
Testi kablo **sokete takılı değilken** yap (sokette 2 ve 15 kartın üstünde zaten bağlıdır, takılıyken hep bip verir):

1. Kablo ucundaki 24 şeridi bir baştan say. **2. ve 15.** şerit toprak olmalı; kamera modüllerinde genelde birbirine bağlıdır ve bip verir.
2. Bip yoksa öbür baştan sayıp tekrar dene. Bip veren sayımda başladığın uç **1 numaradır**.
3. 1 numaralı uç kartta "1" yazan tarafa (menteşe tarafı) gelecek.
4. İki sayımda da bip yoksa ya da ikisinde de varsa **takma**; satıcının pin çizimini J1 ile (`uretim/sema.pdf`) karşılaştır. Çizim zaten elindeyse yine karşılaştır.

## İlk çalıştırma

1. Kamera, hoparlör ve pil yokken menteşe pil pedlerine **akım sınırı 100 mA, 3,8 V** ayarlı güç kaynağı bağla. Kaynak yoksa bu adımı atlama, bir tane ödünç al: pilde akım sınırı yoktur.
2. "3V3" pad'i 3,2–3,4 V olmalı. Kaynak sınıra dayanıyorsa hemen kes, kısa devre ara.
3. Akım sınırını 500 mA yap. 3,3 V'luk USB-seri çevirici: GND↔GND, çevirici TX↔kart **RX**, çevirici RX↔kart **TX**. Çeviricinin 3V3/5V çıkışını **bağlama**.
4. Yükleme kipi: IO0'ı GND'ye değdir, EN'i GND'ye değdirip bırak, sonra IO0'ı bırak.
5. Çip görünüyor mu:
   ```
   esptool.py --port /dev/ttyUSB0 flash_id
   ```
6. **Flaş gerilimini sabitle. DİKKAT: BU KOMUT GERİ ALINAMAZ.** Çipin içinde bir sigorta yakar; yanlış komut modülü çöpe atar. Hiçbir betik bunu kendiliğinden çalıştırmaz, elle yazılır. Önce 3V3 pad'inde **en az 3,3 V** ölç (çip belgesi sigorta yakarken bunu ister; regülatör ±%2 oynayabilir, 3,3'ün altındaysa bu adımı atla ve sor).
   ```
   espefuse.py --port /dev/ttyUSB0 summary                 # yalnız okur, zararsız
   espefuse.py --port /dev/ttyUSB0 set_flash_voltage 3.3V  # KALICI
   ```
   Onay için `BURN` yazman istenir. Windows'ta port `COM3` gibidir.
   - *Neden:* GPIO12 (orta dokunma) açılışta yüksek okunursa flaş 1,8 V'la beslenir ve kart açılmaz.
   - *Sigorta yakılmadan önce ilk açılış:* pad'e yalnız çipin kendi aşağı çekmesi bağlı, hiçbir şey onu yukarı çekmez; bu yüzden düşük kalması beklenir. Parmak değse bile hesaba göre eşiğe (0,8 V) ulaşmaz. Yine de ilk açılışta pad'e dokunma. Bu bir hesap, kartta denenmedi.
7. Yazılımı yükle, KAM_EN'i (IO2) aç: kırmızı LED yanmalı, C9'da 2,8 V, C10'da 1,2 V ölçülmeli. **Bu iki gerilimi görmeden kamerayı takma.**
8. Enerjiyi kes, kamerayı ve hoparlörü tak, tekrar dene.
9. En son pil. Kutupları kabloda **ölçerek** bağla; kablo rengine güvenme. Ters pil kartı yakar.
10. USB'yi tak: şarj akımı yaklaşık 100 mA. İlk şarjda pilin başında dur; ısınırsa çek.

## Bacak tablosu (yazılım için)

| İş | GPIO |
|---|---|
| Kamera XCLK / SIOD / SIOC / PCLK / VSYNC / HREF | 26 / 25 / 21 / 5 / 13 / 37 |
| Kamera Y2…Y9 | 20, 32, 39, 19, 38, 22, 34, 36 |
| Kamera PWDN / RESET | yok (-1 / -1) |
| Kamera beslemesi (KAM_EN) | **2**, 1 = açık (LED de yanar) |
| I2S BCK / WS | 8 / 15 |
| Mikrofon verisi (giriş) | **7** |
| Amfi verisi (çıkış) | **0** |
| Amfi aç | **4**, 1 = açık |
| Dokunma ön / orta / arka / takınca | 27 / 12 / 33 / 14 |
| Pil gerilimi | 35, ölçülen × 2 |
| Seri TX / RX | 1 / 3 |

- Mikrofon **sol** kanalda, amfi **sağ** kanalı çalar.
- IO0 açılışta okunur ve düşükse çip yükleme kipinde kalır. Bu yüzden ona hattı sürebilen mikrofon değil, yalnız dinleyen amfi girişi bağlıdır. Mikrofon hattında (IO7) 100k aşağı çekme var (R13).
- IO2 ve IO4 açılışta düşüktür: kamera ve amfi kapalı başlar. IO2'de ayrıca 100k aşağı çekme var (R6).
- Uykuya geçerken IO2 ve IO4'ü 0 yap ve `gpio_hold_en` ile tut; açık amfi boşta yaklaşık 13 mA çeker.
- Kamerayı kapatmadan önce kamera bacaklarını giriş ya da 0 yap; yoksa kapalı kameraya bacaklardan akım sızar.
- LED donanımla kamera beslemesine bağlıdır, yazılım LED'i söndürüp kamerayı açık tutamaz.

## Pil hattı ve kapanma gerilimi (yazılım için)

Pil sol sapta, hat gidiş-dönüş yaklaşık 2 × 25 cm. Kartta 3 × 10 uF + 1 uF var; bunlar yalnız mikrosaniyelik tepeleri karşılar, uzun akımı kablo taşır.

| Varsayım (ölçülmedi) | Değer |
|---|---|
| Kablo, AWG30 (0,34 ohm/m) × 0,5 m | 0,17 ohm |
| Pil + koruma devresi + lehimler | ~0,33 ohm |
| **Toplam** | **~0,5 ohm** |
| ESP32 + Bluetooth tepe | 200 mA |
| Kamera | 80 mA |
| Hoparlör yüksek seste tepe | 320 mA |

| Durum | Akım | Hatta düşüm | Kartta kalması gereken | Pilin boştaki gerilimi en az |
|---|---|---|---|---|
| Fotoğraf + Bluetooth | 280 mA | 0,14 V | 3,26 V | **3,40 V** |
| Hepsi birden, yüksek ses | 600 mA | 0,30 V | 3,26 V | **3,56 V** |

3,26 V'un nedeni: çip en az 3,0 V ister, ME6211C33 200 mA'de 0,26 V düşürür (tipik). Pil 3,56 V'un altına inince 3V3 hattı artık tam 3,3 V olmaz ama çip 3,0 V'a kadar çalışır.

Yazılım kuralı (IO35, kamera ve ses kapalıyken, birkaç ölçümün ortalaması):
- **3,60 V altı:** ses ile kamerayı aynı anda çalıştırma, sesi kıs.
- **3,50 V altı:** fotoğraf çekme, "pil az" de.
- **3,40 V altı:** kapan (derin uyku). Yeniden açılma 3,60 V üstünde; yoksa aç-kapa döngüsüne girer.

AWG28 kablo (0,21 ohm/m) düşümü 0,065 ohm azaltır. Gerçek düşümü ilk kartta ölçüp eşikleri düzelt.

## Bilinen sınırlar

- Açma/kapama anahtarı yok. Gözlük uykuyla kapanır.
- USB yalnız şarj eder, veri taşımaz. **Pilsiz USB ile çalıştırma**: şarj çipi 100 mA verir, yetmez.
- Kartta ters pil ve aşırı deşarj koruması yok; pil **koruma devreli** olmalı.
- Dokunma pedleri kasanın altında kalır. Parça yüksekliği (1,45 mm'ye kadar) araya boşluk bırakır; kapağın içine bakır folyo yapıştırıp pad ortasındaki açık bakıra telle bağlamak gerekir. "Takınca" pad'i de aynı.
- Arka uçtaki 2,7 mm anten bölgesidir: yakınına pil, hoparlör, vida, folyo koyma.
- ESP32-PICO-V3-02 "yeni tasarım için önerilmiyor" durumunda; modülden yedek almak iyi olur.
