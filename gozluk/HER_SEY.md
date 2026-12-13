# Remi Gözlük: her şey tek yerde

Bir gün her şey kaybolsa bile gözlüğü baştan yapabilmen için yazıldı. Sırayla:
nerede ne var → parça listesi → bağlantılar → 3D baskı → montaj → yazılım → uygulama → sorun giderme.

---

## 1. Nerede ne var

| Ne | Nerede |
|---|---|
| Her şey (uygulama, gözlük yazılımı, kasa, site) | GitHub: `Asrinata/kubikai`, `main` dalı |
| Gözlük yazılımı (ESP32-C3) | `gozluk/RemiGozluk/RemiGozluk.ino` |
| Gözlük notları, pinler, komutlar | `gozluk/README.md`, 100 özellik: `gozluk/OZELLIKLER.md` |
| 3D kasa (OpenSCAD + STL) | `gozluk/kasa/` (STL'ler `gozluk/kasa/stl/`) |
| Android uygulaması (Remi + Remi Gözlük) | `android/` |
| Gözlük ayar ekranı (uygulama içi) | `android/app/src/main/assets/gozluk/index.html` |
| Web sitesi | Deponun kökü (`index.html`, `app.js` ...), GitHub Pages ile `main`'den yayında |
| Sunucu | `https://kubik-ai.asrinatayilmazok.workers.dev` |
| Kasanın yedeği | `Asrinata/Claude`, `ccr-be4c6a58-o7tr3b` dalı, `gozluk/kasa/` |

---

## 2. Parça listesi

### Elektronik

| Adet | Parça | Not |
|---|---|---|
| 1 | **ESP32-C3 Super Mini** | Beyin. BLE ile telefona bağlanır. ~22.5 × 18 mm |
| 1 | **INMP441** I2S mikrofon modülü | Yuvarlak, ~14.5 mm |
| 1 | **PAM8302** mono amfi modülü | ~20 × 16 mm |
| 1 | **Hoparlör 8Ω, 1–1.5W, 20 × 30 mm** | İnce olanı al (≤ 4.5 mm) |
| 1 | **TTP223** dokunmatik sensör modülü | Sapa dokununca algılar ~15 × 11 mm |
| 1 | **TP4056 Type-C** şarj modülü | **Korumalı** olanı al (üstünde DW01 + 8205 çipleri olan, OUT+/OUT− uçlu) |
| 1 | **LiPo pil 3.7V 180mAh** | 402030 / 502030 gibi, en fazla ~34 × 20.5 × 5.2 mm. Korumalı olsun |
| 1 | **Mini sürgülü anahtar** | Açma/kapama. Yuva 4.8 × 2.2 mm (MSK-12C02 gibi minik olanlardan) |

### Küçük parçalar

| Adet | Parça | Ne için |
|---|---|---|
| 1 | 1 kΩ direnç | GPIO7 → PAM8302 A+ (ses hattı) |
| 1 | 22 nF seramik kondansatör ("223" yazan mercimek ya da 0805/0603) | A+ ile GND arası. 1 kΩ ile birlikte ~7 kHz alçak geçiren filtre: cızırtıyı keser |
| 1 | 10 kΩ SMD direnç (0603, üstünde `103`) | TP4056'daki R3'ün (1.2 kΩ, `122`) yerine. Şarj akımı 1 A → ~130 mA. **180mAh pil için şart** |
| 2 | 100 kΩ direnç | İsteğe bağlı: pil yüzdesi ölçümü (GPIO1) |
| 1 | 1 µF kondansatör | İsteğe bağlı: 1 kΩ'dan sonra seri, DC engeller |
| — | 30 AWG silikon kablo (2–3 renk) | Saplar arası 2 kablo + içteki bağlantılar |
| — | 1.75 mm filament parçası (23 mm) | Menteşe pimi, 2 adet |

### Sarf

Lehim, makaron (ısıyla daralan), sıcak silikon, bir damla süper yapıştırıcı, ince sünger (pil ve hoparlör arkası), izole bant.

### Aletler

Havya (ince uç), kumpas, pense, ataş (pimi itmek için), USB-C kablo, 3D yazıcı.

---

## 3. Bağlantılar

### Sinyal

| Parça | Pin | ESP32-C3 |
|---|---|---|
| INMP441 | SCK | GPIO6 |
| INMP441 | WS | GPIO5 |
| INMP441 | SD | GPIO4 |
| INMP441 | L/R | GND |
| INMP441 | VDD / GND | 3V3 / GND |
| Ses çıkışı | PDM | GPIO7 → 1 kΩ → PAM8302 **A+** (A+ ile GND arasına 22 nF) |
| PAM8302 | A− | GND |
| PAM8302 | SD | GPIO21 (isteğe bağlı; boş kalırsa amfi hep açık) |
| PAM8302 | Hoparlör + / − | Hoparlöre |
| TTP223 | OUT | GPIO3 (gözlüğü uykudan uyandırır) |
| TTP223 | VCC / GND | 3V3 / GND |
| Pil ölçümü | 100k + 100k bölücünün ortası | GPIO1 (isteğe bağlı) |

Kartın üstündeki LED GPIO8'de, yazılım kullanıyor; bir şey bağlama.

### Güç

```
LiPo + ──► TP4056 B+          TP4056 OUT+ ──► anahtar ──►─┬─► ESP32-C3  5V
LiPo − ──► TP4056 B−          TP4056 OUT− ──────────────►─┼─► ESP32-C3  GND
                                                          ├─► PAM8302  VIN / GND
                                                          └─► (bölücü: + → 100k → GPIO1 → 100k → GND)
```

- **Sol sap:** pil, TP4056 ve anahtar. **Sağ sap:** her şeyin geri kalanı.
- Saplar arasında **sadece 2 kablo** var: anahtardan sonraki **+** ve **GND**.
  Sol menteşenin yanındaki delikten çıkar, ön çerçevenin arkasındaki üst kanaldan geçer, sağ menteşenin yanındaki delikten girer.
- Menteşede kabloya biraz boşluk bırak, katlanırken gerilmesin.

---

## 4. Hangi parça nerede

**Sağ sap** (menteşeden arkaya doğru):
mikrofon (~25 mm) → TTP223 + üstünde ESP32-C3 (~34–56 mm) → PAM8302 (~59–79 mm) → hoparlör (~81–111 mm, kapak ızgarasının arkası).

**Sol sap:**
anahtar (boyun üstünde) → pil (~17–52 mm) → TP4056 (~84–113 mm, USB-C ucu arka duvardaki delikte).

Dışta, sol sapta oyulu "remı" logosu var, ı'nın noktası ayrı basılan kırmızı parça.

---

## 5. 3D baskı

Dosyalar `gozluk/kasa/stl/` içinde:

| Dosya | Ne | Tablaya hangi yüz |
|---|---|---|
| `cerceve.stl` | Ön çerçeve, varsayılan (Varyant 1) | Ön yüz |
| `cerceve_v22.stl`, `cerceve_v26.stl`, `cerceve_v29.stl` | Seçilen diğer çerçeveler | Ön yüz |
| `sag_sap.stl` + `sag_kapak.stl` | Sağ sap ve kapağı | Dış yüz |
| `sol_sap.stl` + `sol_kapak.stl` | Sol sap ve kapağı (zaten aynalanmış) | Dış yüz |
| `remi_nokta.stl` | Logonun kırmızı noktası | Düz |

- **Ayarlar:** PLA ya da PETG, 0.2 mm katman, %20 doluluk, **destek yok**.
- Logodaki noktayı **kırmızı** filamentle bas.
- **30 varyant** `gozluk/kasa/gozluk.scad` içinde. Görseller: `stiller.jpg`, `stiller_aile.jpg`, seçilenler: `secilenler.jpg`.
  Başka bir varyant çıkarmak için:
  `openscad -D 'part="cerceve"' -D stil=22 -o cerceve_v22.stl gozluk.scad`
- Parçalar gelince kumpasla ölç; farklıysa `gozluk.scad`'in başındaki `mc`, `pam`, `spk`, `bat`, `tp`, `ttp`, `micD` değerlerini düzeltip STL'leri yeniden çıkar.

### Menteşe (eritme yok)

- Sapın ucundaki alt silindir ile çerçevenin üst silindiri iç içe geçer. Ortadan 23 mm'lik 1.75 mm filament pim geçer.
- **Takmak:** pimi yukarıdan sok, penseyle sonuna kadar it. Çerçevedeki 3 ince kaburga pimi sıkı tutar, sap serbest döner.
- **Çıkarmak:** alttan ataşla it.
- Çok sıkıysa `pinSik = 1.7`, gevşekse `1.5` yapıp çerçeveyi yeniden bas (varsayılan `1.6`).
- Pim çıkabildiği için aynı saplara farklı ön çerçeveler takabilirsin. Değiştirirken 2 kabloyu kanaldan çıkarman gerekir; o yüzden kanala yapıştırıcı sürme, bantla ya da bir damla sıcak silikonla tut.

---

## 6. Montaj sırası

1. **TP4056'yı hazırla:** R3'ü (1.2 kΩ, `122`) söküp 10 kΩ (`103`) lehimle. Bu yapılmazsa 180mAh pil 1 A ile şarj olur, ısınır, şişer.
2. **Masada dene:** her şeyi kablolarla bağla, yazılımı yükle (bölüm 7), telefonla eşle, bas-konuş ile dene. Çalışınca kasaya geç.
3. **Sol sap:** anahtarı boyun üstündeki yarığa, pili yuvasına (boşluğu süngerle doldur), TP4056'yı USB-C deliğine hizalayarak yerleştir. 2 kabloyu (+ anahtardan sonra, GND) menteşe yanındaki delikten çıkar.
4. **Ön çerçeve:** kabloları arkadaki üst kanaldan geçir, sağ menteşe deliğinden sağ sapa sok.
5. **Sağ sap:**
   - INMP441: sesi PCB'nin altındaki delikten alır. O yüzü sapın dış duvarındaki mikrofon deliğinin tam üstüne yapıştır, etrafını sıcak silikonla kapat.
   - TTP223: ped tarafını dış duvardaki yuvarlak çukurun arkasına yapıştır, ESP32-C3 onun üstüne oturur.
   - PAM8302'yi yerine koy, hoparlörü kapağın ızgarasının arkasına sıcak silikonla yapıştır, arkasına sünger koy.
6. **Menteşe pimlerini tak** (bölüm 5).
7. **Kapakları kapat:** bastırınca "tık" diye oturur.
8. Logonun kırmızı noktasını bir damla yapıştırıcıyla cebine bastır.

Kod yüklemek için sağ kapağı açıp ESP32-C3'ün USB-C'sine takman gerekir.

---

## 7. Gözlük yazılımı

- **Arduino IDE**, ESP32 çekirdeği **3.x**
- Kart: **ESP32C3 Dev Module**, *USB CDC On Boot:* **Enabled**
- Kütüphane: **NimBLE-Arduino 2.x**
- `gozluk/RemiGozluk/RemiGozluk.ino` dosyasını aç, yükle.

Ses BLE üzerinden 16 kHz IMA-ADPCM olarak gider gelir. Mikrofonu dinleme, yazıya çevirme ve Remi'ye sorma işleri telefonda yapılır.

**Kullanım:**
- Basılı tut → konuş, bırakınca Remi cevaplar.
- 1 / 2 / 3 dokunuş: uygulamada Ayarlar > Dokunma'dan seçilir.
- Gelen aramada 1 dokunuş sessize alır, 2 dokunuş reddeder.
- Telefondan 10 dakika ayrı kalınca uyur (uygulamadan kapatılabilir), dokununca uyanır.

**Pil (180mAh):** sürekli bağlı ve ara ara konuşarak 2–3 saat, çoğunlukla beklemede bir gün civarı, tam şarj ~1.5 saat.
Yüzde gerilimden hesaplanır (4.15 V = %100, 3.3 V = %0).

---

## 8. Telefon uygulaması

- Kaynak: `android/`. Derlemek için: `cd android && ./gradlew assembleDebug` → `android/app/build/outputs/apk/debug/`.
- İçinde iki ekran var: **Remi** (ana uygulama) ve **Remi Gözlük** (gözlük ayarları).
- **Giriş:** Remi Gözlük'te kendi girişi var (kullanıcı adı, şifre, erişim anahtarı) ya da "Google ile devam et" ile Remi uygulamasındaki oturum kullanılır. KVKK onayı girişte istenir.
- **Ayarlar:** hesap, 100 özelliğin her birini aç/kapat, dokunma eylemleri, ses, acil durum (SMS ve arama ayrı), gizlilik (KVKK metni), izinler, okunacak bildirimler, cihaz.
- **Yönetici hesabı:** Ayarlar > Geliştirici'de "Test gözlüğü" anahtarı var. Ya da eşleme ekranında telefonu sallayınca gözlük olmadan deneme modu açılır: telefonun mikrofonu ve hoparlörü kullanılır.
- **KVKK:** veri sorumlusu Asrın Ata Yılmazok, iletişim kubik.iletisim@gmail.com.

**Gözlük yazılımını değiştirdiysen** (ör. uyku ayarı) gözlüğe tekrar yüklemeyi unutma.

---

## 9. Sorun giderme

| Sorun | Bak |
|---|---|
| Ses yok | PAM8302 VIN geliyor mu, SD boşta mı ya da GPIO21'e bağlı mı, hoparlör kabloları |
| Cızırtı | 22 nF kondansatör takılı mı, GND kabloları kısa mı |
| Mikrofon duymuyor | L/R GND'de mi, mikrofon deliği silikonla kapanmış mı (deliğin kendisi açık olmalı) |
| Dokunma çalışmıyor | TTP223 pedi duvara tam yapışık mı, OUT → GPIO3 |
| Şarj olurken ısınıyor | R3 10 kΩ ile değiştirildi mi; hemen fişten çek |
| Bağlanmıyor | Telefonda Bluetooth ve konum açık mı, uygulamada eşlemeyi kaldırıp tekrar eşle |
| Uygulamada "Giriş yapılmadı" | Ayarlar > Hesap'tan tekrar giriş yap; hesap notunda hata kodu yazar |
| Menteşe gevşek / sıkı | `pinSik` değeri (bölüm 5) |

---

## 10. Güvenlik

- LiPo'yu delme, ezme, şişmiş pili kullanma.
- Korumalı pil + korumalı TP4056 kullan, R3'ü mutlaka değiştir.
- Şarj ederken gözlüğü takma, ilk şarjlarda pilin ısınıp ısınmadığını kontrol et.
- "Remi" küçük bir proje için sorun değil; satışa çıkarsan önce marka sorgusu yap. Çerçeve modellerine başka markaların isimlerini verme.
