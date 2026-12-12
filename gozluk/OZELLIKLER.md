# Remi AI Glasses: 100 özellik

Bu liste uygulamadaki **Neler yapabilir** sayfasıyla aynı kaynaktan (`android/app/src/main/assets/gozluk/ozellikler.js`) üretilir.

Hazır: **80** (36 tanesi bu sürümde yeni) · Yakında: 5 · Bu donanımda olmayan: 15

Kamera, ekran ve klasik Bluetooth isteyen özellikler, karşılaştırma için listede duruyor. Bu gözlük ekransız ve kamerasız; ESP32-C3 de yalnız BLE destekliyor.

## Remi

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 1 | Basılı tut, konuş: Remi’ye her şeyi sor | ✅ var | Sapa basılı tut, sorunu söyle, bırak. |
| 2 | Sesli cevap (Remi’nin sesi) | ✅ var | Cevap gözlüğün hoparlöründen gelir. |
| 3 | Konuşmayı hatırlama | 🆕 yeni | “Peki yarın?” gibi devam soruları anlaşılır. |
| 4 | Saat, tarih ve şehri bilen Remi | 🆕 yeni | Soruların bulunduğun yere ve zamana göre cevaplanır. |
| 5 | Uygulamadan yaz, cevap gözlükten gelsin | ✅ var | Remi sekmesindeki yazı kutusu. |
| 6 | Konuşma geçmişi | ✅ var | Tüm soru ve cevaplar Remi sekmesinde. |
| 7 | Son cevabı tekrar et | ✅ var | “Tekrar et” ya da tek dokunuş. |
| 8 | Son cevabı nota kaydet | 🆕 yeni | “Bunu kaydet”. |
| 9 | Konuşurken tek dokunuşla sustur | ✅ var |  |
| 10 | Dokun-konuş: susunca kendiliğinden biter | ✅ var | Bir dokunuşa “Dinle” atayabilirsin. |
| 11 | Bildirimleri Remi ile özetle | 🆕 yeni | “Bildirimleri özetle”. |
| 12 | “Hey Remi” ile eller serbest uyandırma | ⏳ yakında | Sürekli dinleme pili çok yer; gözlük yazılımına eklenecek. |

## Dil ve hesap

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 13 | Çeviri modu (10 dil) | ✅ var | “Çeviri modu Almanca”. |
| 14 | Karşılıklı canlı çeviri | ⏳ yakında | İki dili sırayla tanımak için. |
| 15 | Kelime anlamı, yazım, eş anlam | ✅ var | Remi’ye sor. |
| 16 | Hesap makinesi | 🆕 yeni | “12 artı 5 çarpı 3”. İnternetsiz çalışır. |
| 17 | Yüzde, indirim, bahşiş, KDV | 🆕 yeni | “350 liraya yüzde 10 bahşiş”. |
| 18 | Hesabı bölüştür | 🆕 yeni | “600 lirayı 4 kişiye böl”. |
| 19 | Birim çevirme | 🆕 yeni | km, mil, inç, kilo, pound, litre, galon, derece. |
| 20 | Döviz kuru | 🆕 yeni | “100 euro kaç lira”, “dolar kaç”. |
| 21 | Dünya saatleri | 🆕 yeni | “New York’ta saat kaç”. |

## Zaman

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 22 | Saat ve tarih | ✅ var |  |
| 23 | Hatırlatıcı | ✅ var | “20 dakika sonra çayı hatırlat”, “yarın saat 9’da”. |
| 24 | Zamanlayıcı | ✅ var | “Zamanlayıcı 5 dakika”. |
| 25 | Kronometre | 🆕 yeni | Başlat, kaç oldu, durdur, sıfırla. |
| 26 | Çalar saat | 🆕 yeni | “Sabah 7 buçukta uyandır”. Telefonun saat uygulamasına kurar. |
| 27 | Hatırlatıcıları oku ve sil | ✅ var |  |
| 28 | Not al, notları oku, sil | ✅ var | “Not al süt alınacak”. |
| 29 | Hafıza: bir şeyi nereye koyduğunu sor | 🆕 yeni | “Hatırla anahtarlar çekmecede” → “anahtarlarım nerede”. |
| 30 | Bugünün takvimi | ✅ var | “Bugün takvimde ne var”. |
| 31 | Toplantıdan 10 dakika önce haber | ✅ var |  |
| 32 | Günaydın özeti | 🆕 yeni | Hava, takvim, hatırlatıcılar ve bildirimler tek seferde. |
| 33 | Otomatik sabah özeti | 🆕 yeni | Sabah gözlüğü ilk taktığında bir kez. |
| 34 | Odak modu | 🆕 yeni | “25 dakika odaklan”: bildirimler susar, bitince haber verir. |
| 35 | Mola ve su hatırlatması | 🆕 yeni | Ayarlardan açılır, saatte bir. |
| 36 | Konuma göre hatırlatma | ⏳ yakında | “Eve gelince hatırlat”. |

## Hava ve yer

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 37 | Anlık hava durumu | ✅ var |  |
| 38 | Yarının havası | 🆕 yeni | “Yarın hava nasıl”. |
| 39 | Şemsiye gerekir mi | 🆕 yeni | “Yağmur yağacak mı”. |
| 40 | Gün doğumu ve gün batımı | 🆕 yeni | “Güneş ne zaman batıyor”. |
| 41 | Neredeyim | ✅ var | Yaklaşık adres. |
| 42 | Park yerini kaydet | 🆕 yeni | “Arabamı park ettim”. |
| 43 | Arabam nerede (yön ve mesafe) | 🆕 yeni | “Araban kuzeydoğuda, 350 metre”. |
| 44 | Yol tarifi | 🆕 yeni | “Kadıköy’e yol tarifi”, “yürüyerek”. Haritalar sesli yönlendirir. |
| 45 | Yakındaki yerler | 🆕 yeni | “En yakın eczane”. |
| 46 | Konumunu paylaş | 🆕 yeni | “Konumumu anneme gönder” (SMS, iki dokunuşla onay). |

## İletişim

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 47 | Bildirimleri sesli oku | ✅ var | Hangi uygulamaların okunacağını sen seçersin. |
| 48 | Mesaja sesle cevap | ✅ var | “Cevap ver geliyorum”, iki dokunuşla gönder. |
| 49 | Arayanı söyle | ✅ var |  |
| 50 | Aramayı sessize al | ✅ var | Bir dokunuş. |
| 51 | Aramayı reddet | ✅ var | İki dokunuş. |
| 52 | Rehberden ara | 🆕 yeni | “Annemi ara”. Vazgeçmek için 3 saniye içinde dokun. |
| 53 | SMS gönder | 🆕 yeni | “Ali’ye mesaj at geliyorum”, iki dokunuşla onay. |
| 54 | Cevapsız aramalar | 🆕 yeni | “Kim aradı”. |
| 55 | Rahatsız etmeyin | ✅ var |  |
| 56 | Acil durum | 🆕 yeni | “Acil durum”: acil kişiye konum SMS’i ve arama. |
| 57 | Aramayı gözlükten konuşma | 📷 donanım gerekir | Klasik Bluetooth (HFP) ister; ESP32-C3 yalnız BLE. |
| 58 | WhatsApp’a sesli mesaj gönderme | ⏳ yakında | Şimdilik gelen mesaja cevap verilebiliyor. |

## Müzik

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 59 | Oynat ve duraklat | ✅ var |  |
| 60 | Sonraki ve önceki şarkı | ✅ var |  |
| 61 | Ne çalıyor | ✅ var |  |
| 62 | İleri ve geri sarma | 🆕 yeni | “30 saniye geri sar”. Podcast için ideal. |
| 63 | Gözlük ses seviyesi | ✅ var | “Sesi aç”, “sesi kıs”. |
| 64 | Gözlükten müzik dinleme | 📷 donanım gerekir | A2DP ister; ESP32-C3 desteklemiyor. |

## Telefon

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 65 | Telefonumu bul | ✅ var | Telefon sessizde de olsa alarm çalar. |
| 66 | Telefon pili | ✅ var |  |
| 67 | Telefon pili azaldı uyarısı | 🆕 yeni | %15’in altında bir kez söyler. |
| 68 | Fener | 🆕 yeni | “Feneri aç”. |
| 69 | Zil modu | 🆕 yeni | “Telefonu titreşime al”. |
| 70 | Adım sayısı | 🆕 yeni | “Bugün kaç adım attım”. |
| 71 | Uygulama aç | 🆕 yeni | “Spotify’ı aç”. |

## Gözlük

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 72 | Pil göstergesi | ✅ var |  |
| 73 | Düşük pil uyarısı | ✅ var |  |
| 74 | Gözlüğü bul (bip) | ✅ var |  |
| 75 | Unutma uyarısı | ✅ var | Bağlantı koparsa telefona bildirim. |
| 76 | Otomatik yeniden bağlanma | ✅ var |  |
| 77 | Kendiliğinden uyku, dokununca uyanma | ✅ var |  |
| 78 | Dokunma hareketlerini özelleştir | ✅ var | Bir, iki ve üç dokunuş. |
| 79 | Mikrofon hassasiyeti | ✅ var |  |
| 80 | Konuşma hızı | ✅ var |  |
| 81 | Sesle kapatma | ✅ var | “Gözlüğü kapat”. |
| 82 | Kablosuz yazılım güncelleme | ⏳ yakında | BLE üzerinden OTA. |
| 83 | Takınca ve çıkarınca otomatik duraklatma | 📷 donanım gerekir | Yakınlık sensörü gerekir. |
| 84 | Deneme gözlüğü | 🆕 yeni | Yönetici hesabında eşleme ekranında telefonu salla. |

## Gizlilik

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 85 | Ses kaydı saklanmaz | ✅ var | Yalnız yazıya dökülmüş konuşma geçmişi tutulur. |
| 86 | Geçmişi silme | ✅ var |  |
| 87 | Okunacak uygulamaları seç | ✅ var |  |
| 88 | Kayıt sırasında ışık | ✅ var | Gözlük dinlerken LED yanar. |

## Kamera ve ekran

| # | Özellik | Durum | Nasıl |
|---|---|---|---|
| 89 | Fotoğraf çekme | 📷 donanım gerekir | Kamera gerekir. |
| 90 | Video kaydı | 📷 donanım gerekir | Kamera gerekir. |
| 91 | “Ne görüyorsun?” görsel soru | 📷 donanım gerekir | Kamera gerekir. |
| 92 | Tabela ve menü okuma | 📷 donanım gerekir | Kamera gerekir. |
| 93 | QR kod okuma | 📷 donanım gerekir | Kamera gerekir. |
| 94 | Canlı yayın | 📷 donanım gerekir | Kamera gerekir. |
| 95 | Gözünden görüntülü arama | 📷 donanım gerekir | Kamera gerekir. |
| 96 | Ekranda altyazı ve çeviri | 📷 donanım gerekir | Ekran gerekir. |
| 97 | Ekranda yol tarifi | 📷 donanım gerekir | Ekran gerekir. |
| 98 | Bileklikle el hareketi kontrolü | 📷 donanım gerekir | EMG bileklik gerekir. |
| 99 | Görsel hafıza (“bunu nereye koydum”) | 📷 donanım gerekir | Kamera gerekir; şimdilik sesli hafıza var. |
| 100 | Işığa göre koyulaşan cam | 📷 donanım gerekir | Fotokromik cam takılabilir. |
