# Remi Gözlük

**Her şey tek belgede (parça listesi, bağlantılar, baskı, montaj): [HER_SEY.md](HER_SEY.md)**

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

### Pil: 3.7V 180mAh LiPo

- **TP4056 şarj akımını düşür.** Kart 1 A şarj edecek şekilde gelir (üstteki R3 / "PROG" direnci 1.2 kΩ, üstünde `122` yazar).
  180mAh pil için bu çok fazla: pil ısınır, şişer, ömrü kısalır. Direnci **10 kΩ** (`103`) ile değiştir → yaklaşık 130 mA
  (0.7C, güvenli). Lehim yapamıyorsan en azından şarj ederken gözlüğü takma ve pilin ısınıp ısınmadığını kontrol et.
- Korumalı pil kullan (pilde küçük koruma devresi olan).
- Tahmini kullanım: sürekli bağlı ve ara ara konuşarak **2–3 saat**, çoğunlukla beklemede (dokununca uyanır) **bir gün civarı**.
  Sürekli müzik/konuşma 1.5–2 saat. Tam şarj ~1.5 saat.
- Pil yüzdesi gerilimden hesaplanır (4.15 V = %100, 3.3 V = %0); kapasite değişince yazılımda bir şey değiştirmek gerekmez.

## Derleme

- Arduino IDE, ESP32 çekirdeği 3.x, kart: **ESP32C3 Dev Module**, *USB CDC On Boot: Enabled*
- Kütüphane: **NimBLE-Arduino 2.x**
- `RemiGozluk/RemiGozluk.ino` dosyasını yükle.

## Kullanım

- **Basılı tut:** konuş, bırakınca Remi cevaplar (bas-konuş).
- **1 / 2 / 3 dokunuş:** uygulamadaki Ayarlar > Dokunma'dan seçilir (varsayılan: tekrar et, müzik oynat/durdur, günün özeti).
- Gelen aramada 1 dokunuş sessize alır, 2 dokunuş reddeder.
- Telefondan 10 dakika ayrı kalırsa gözlük uykuya geçer; dokunarak uyanır.

## Deneme gözlüğü (gözlük olmadan test)

Remi'de **yönetici hesabıyla** giriş yapmışken Remi Gözlük uygulamasının eşleme ekranında telefonu birkaç kez salla.
"Yakında bir gözlük bulundu" penceresi çıkar, **Bağlan**'a basınca uygulama gerçek gözlüğe bağlıymış gibi çalışır:
- Mikrofon ve hoparlör olarak telefonunki kullanılır.
- Gözlük kartının altına bir **sap kumandası** gelir: basılı tut-konuş, 1, 2 ve 3 dokunuş.
- Pil, sürüm ve bağlantı durumu gözlükten geliyormuş gibi gösterilir.

Yönetici olmayan hesaplarda sallamak hiçbir şey yapmaz. **Eşlemeyi kaldır** ya da gerçek gözlüğü eşlemek deneme modunu kapatır.

## Yerleşik komutlar (internet / yapay zekâ gerekmeden telefonda çalışır)

saat ve tarih · pil durumu · "beni 10 dakika sonra / saat 15:30'da / yarın ... hatırlat" ·
"zamanlayıcı 5 dakika" · "not al ..." / "notlarımı oku" · "neredeyim" · hava durumu ·
"bugün takvimde ne var" · bildirimleri oku · "cevap ver ..." (iki dokunuşla onay) ·
rahatsız etmeyin aç/kapat · müzik oynat/durdur/sonraki/önceki, "ne çalıyor" ·
ses aç/kıs · "İngilizce çeviri modu" (10 dil) · "telefonumu bul" · "tekrar et" · "gözlüğü kapat" · "yardım".

**Yeni:** günaydın özeti · hesap makinesi, yüzde/bahşiş/bölüştürme · birim çevirme · "100 euro kaç lira" ·
"Londra'da saat kaç" · kronometre · "sabah 7'de uyandır" · "hatırla anahtarlar çekmecede" → "anahtarlarım nerede" ·
"25 dakika odaklan" · "yarın yağmur yağacak mı" · gün batımı · "arabamı park ettim" / "arabam nerede" ·
"Kadıköy'e yol tarifi" · "en yakın eczane" · "annemi ara" · "Ali'ye mesaj at geliyorum" · "kim aradı" ·
"konumumu anneme gönder" · "acil durum" · "feneri aç" · "telefonu titreşime al" · "kaç adım attım" · "Spotify'ı aç" ·
"30 saniye geri sar" · "bildirimleri özetle" · "bunu kaydet". Remi artık son birkaç soruyu, saati ve şehri de biliyor.

100 özelliğin tam listesi: [OZELLIKLER.md](OZELLIKLER.md).

Bunların dışındaki her şey Remi'ye (Kübit anahtarıyla `/api/kubit/sor`) gider.

Ayrıca: takvim etkinlikleri 10 dakika önce, gelen aramalar ve seçili uygulamalardaki mesajlar
sesli okunur. Pil azalınca uyarır, telefon gözlükten uzaklaşınca ("gözlüğü unuttun") bildirir.

## Kasa

3D baskı kasa bu depoda, [`gozluk/kasa`](kasa) klasöründe (çerçeve varyantları, STL dosyaları, montaj notları). Remi logosundaki kırmızı nokta
ayrı bir parça (`remi_nokta.stl`); kırmızı filamentle basıp sol sapın cebine yapıştırılır.
