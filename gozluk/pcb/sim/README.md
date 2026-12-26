# Güç devresi benzetimi (ngspice)

26 Aralık 2026. Kart dosyaları değiştirilmedi. **Bu bir hesap, gerçek kartta ölçülmedi.** Yeniden çalıştırmak: `python3 guc.py`. Ham sonuç: `sonuc.txt`.

![](guc.png)

## Sonuç

- **Bluetooth + kamera: yeterli.** 3V3 hattı 3,4 V'ta bile 3,10 V'ta kalıyor.
- **WiFi + kamera: bugünkü kartla yalnız pil 3,75 V'un üstündeyken uygun.** Altında 3V3, çip belgesinin alt sınırı 3,0 V'un altına iniyor. Bu, pilin son dörtte biri demek.
- WiFi + kamera, 3,4 V'ta bile varsayılan brown-out eşiğine (2,43 V) inmiyor: 2,65 V. Ama yüksek ses de eklenince 2,48 V, yani sınırda (eşiğin payı ±0,05 V).
- **Asıl neden kondansatör değil, regülatör.** ME6211 370 mA'de yaklaşık 0,48 V yiyor.

Tepe anında en düşük 3V3 (V), boştaki pil gerilimine göre:

| | 4,2 | 4,0 | 3,8 | 3,7 | 3,6 | 3,5 | 3,4 | 3,0 V için en az pil |
|---|---|---|---|---|---|---|---|---|
| BLE + kamera | 3,27 | 3,27 | 3,27 | 3,27 | 3,24 | 3,20 | 3,10 | 3,30 |
| BLE + kamera + yüksek ses | 3,27 | 3,27 | 3,27 | 3,23 | 3,13 | 3,03 | **2,93** | 3,47 |
| WiFi + kamera | 3,21 | 3,21 | 3,05 | **2,95** | **2,85** | **2,75** | **2,65** | 3,75 |
| WiFi + kamera + yüksek ses | 3,21 | 3,08 | **2,88** | **2,78** | **2,68** | **2,58** | **2,48** | 3,92 |

Kalın: 3,0 V'un altı. Kameranın açılış anı sorun değil: pilden mikrosaniyelik 0,68 A çekiyor, 3V3 en kötü 3,17 V.

## Kondansatör ve kablo

"3 × 10 uF" tek hatta değil: C1 USB girişinde, C2 ve C3 (+ 1 uF C8) pil hattında, **C4 3V3'te tek başına**.

| WiFi + kamera, pil 3,6 V | En düşük 3V3 | 3,0 V için en az pil |
|---|---|---|
| Bugünkü kart | 2,85 | 3,75 |
| 3V3'e +22 uF ya da +100 uF (3 ms tepe) | 2,85 | 3,75 |
| 3V3'e +470 uF (0,3 ms tepe / 3 ms tepe) | 3,14 / 2,86 | 3,42 / 3,75 |
| Pil hattına +100 uF | 2,85 | 3,75 |
| Kablo AWG30 yerine AWG26 | 2,90 | 3,70 |
| **U3 = AP2112K-3.3 (tipik / en kötü)** | **3,18 / 3,08** | **3,42 / 3,52** |
| AP2112K en kötü + AWG26 | 3,13 | 3,47 |

Radyo tepesi milisaniyeler sürer; kondansatör ancak mikrosaniyeleri karşılar. Mevcut kondansatörler regülatörün tepki süresi için yeterli. Kablo Bluetooth için yeterli, WiFi'de küçük bir kazanç sağlar.

## Şarj

Mesajda TP4056 yazıyor; **kartta MCP73831 var** (10k ile 100 mA). TP4056 aynı dirençle 120 mA verir ama SOP-8 kılıftır, bu karta takılmaz. %0'dan doluya: MCP73831 ~2,7 saat (0,40C), TP4056 ~2,3 saat (0,48C). İkisi de 250 mAh pil için makul; pilin kendi belgesindeki en yüksek şarj akımına yine de bak.

## Öneriler (uygulanmadı)

1. **U3'ü ME6211C33 yerine AP2112K-3.3 yap.** Bacak sırası belgede aynı (1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT), izler değişmez; yalnız parça listesi değişir. WiFi hiç kullanılmayacaksa şart değil. Kısa devrede akımı 50 mA'e düşürdüğü için ilk kartta açılışı dene.
2. **Yazılım:** görüntüyü Bluetooth'la gönder. WiFi açılacaksa bugünkü kartta 3,8 V altında, AP2112K ile 3,6 V altında açma; WiFi ile yüksek sesi aynı anda kullanma. WiFi verici gücünü kısmak da tepeyi düşürür.
3. Kablo AWG28 ya da AWG26 olursa iyi olur, menteşeye sığıyorsa.
4. Ek kondansatör gerekmiyor.
5. `../README.md` içindeki "Kartta 3 × 10 uF + 1 uF var" cümlesi yanlış: pil hattında 2 × 10 uF + 1 uF var. Oradaki Bluetooth eşikleri (3,60 / 3,50 / 3,40 V) bu benzetimle uyumlu, ama WiFi'yi kapsamıyor.

## Varsayımlar

| Ne | Değer | Kaynak |
|---|---|---|
| Pil iç direnci + koruma + lehim | 0,33 ohm | **tahmin**; 0,6 ohm'da (eski/soğuk) WiFi 3,6 V'ta 2,72 V'a iner |
| Kablo | AWG30, 2 × 25 cm, 0,17 ohm | hesap |
| Kart izleri | pil→C2 34 mohm, C2→C3 24, U3→modül 32 | kartın gerçek çiziminden, 35 um bakır |
| 10 uF 0603 | gerilim altında 6 uF | **tahmin**; 4–10 uF denendi, WiFi sonucu değişmedi |
| ME6211C33 düşümü | 1,3 ohm (0,12 V @ 100 mA, 0,26 V @ 200 mA) | belge, tipik; **200 mA üstü uzatma** |
| Regülatör tepki süresi | 1 us | belgede yok, **tahmin**; 10 us'de dolu pilde çukur 3,05 V |
| WiFi tepe / işlemci | 370 mA / 60 mA | çip belgesi (802.11b, 19,5 dBm) |
| BLE tepe | 130 mA | **tahmin** |
| Kamera / hoparlör | 100 mA / 320 mA | **tahmin** |
| Pil gerilim eğrisi | genel LiPo tablosu | **tahmin**; seninki farklı olabilir |
| Brown-out eşiği | 2,43 V ±0,05 (varsayılan; 2,80'e kadar ayarlanır) | ESP-IDF Kconfig |

"Pil gerilimi" her yerde yüksüz (boştaki) gerilimdir.

## İlk kartta doğrulama

3V3 pad'ine osiloskop tak, akım sınırı 1 A olan kaynağı 0,5 ohm dirençle pil pedlerine bağla, 3,7 V'ta WiFi gönderirken en düşük noktayı ölç. Benzetim 2,95 V diyor.
