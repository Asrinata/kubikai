# Remi Gözlük kasası, v4

![çapraz](capraz.png)

> **Ara sürüm: yeni gövdeye uyarlanıyor.** Kullanıcı başka bir ön gövde onayladı (`gozluk/kasa_govde/`). Buradaki çerçeve kullanılmayacak;
> menteşe, sap, kapak ve kontrol düzeni yeni gövdeye taşınacak. **Bilinen hata:** iki sap birden tam katlanınca birbirine değiyor
> (76° konumunda 280 mm³). Pimler hâlâ filament, çelik M2'ye geçilecek.

Elektronik sapların içinde gizli, kamera sağ ön köşede. Sağ sapta kart ve hoparlör, sol sapta pil var.

> **Henüz basılmadı.** Kart çizilmedi, kamera modülü elde yok. Kart ölçüleri üst sınır, kamera ölçüleri **tahmin**.
> Ölçüler kesinleşince `gozluk.scad` başındaki sayılar düzeltilip yeniden üretilecek.

| Önden | Yandan |
|---|---|
| ![önden](onden.png) | ![yandan](yandan.png) |

## Biçimlerin kaynağı ve lisansı

| Biçim | Kaynak | Lisans |
|---|---|---|
| Cam hattı (`CC0_CAM`) | "LowPoly Glasses Pack", iPoly3D, https://opengameart.org/content/lowpoly-glasses-pack, `glasses10` modelinin cam kenarı. v3'tekiyle aynı | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| Çerçeve kenarı, köprü, uç parçalar, burun pedleri | Kendi çizimimiz: cam hattının ötelemesi (`offset`), kemerli köprü, yuvarlak köşeli bloklar | bize ait |
| Kamera ve ışığın ortak yuvası, menteşe, saplar, kapaklar | Kendi çizimimiz | bize ait |

Hiçbir markanın gözlüğü izlenerek ya da ölçülerek çizilmedi. Başka hazır model kullanılmadı.

## Dosyalar

| Dosya | Ne | Baskı yönü |
|---|---|---|
| `stl/cerceve.stl` | Çerçeve | Ön yüz tablaya |
| `stl/sag_sap.stl`, `stl/sol_sap.stl` | İçi boş saplar | Dış yüz tablaya |
| `stl/sag_kapak.stl`, `stl/sol_kapak.stl` | Sapların iç yüz kapağı (tırnaklı) | Düz yüz tablaya, tırnaklar yukarı |
| `stl/kamera_kapagi.stl` | Kamerayı arkadan kapatan plaka | Düz |
| `stl/remi_nokta.stl` | Logodaki kırmızı nokta | Düz |
| `cam.svg` | Kesilecek iki cam, 2 mm pleksi (v3 ile aynı) | |
| `gozluk.scad` | Model, ölçüler başta | |
| `gorunum.scad`, `uret.sh`, `kontrol.sh` | Görseller, üretim, kontroller | |
| `v3/` | Önceki sürüm (arşiv) | |

PETG, 0.2 mm katman, saplarda ve kapaklarda 0.12–0.16 mm. Desteksiz basılacak biçimde çizildi; tek dikkat
isteyen yer çerçevenin arkasındaki menteşe boğumlarının iç alt kenarı.

## Üçü tek sapa sığmıyor: pil solda

| | mm |
|---|---|
| Kartın başladığı yer (menteşe piminden) | 6.6 |
| Kart | 46 |
| Pil | 45 |
| Hoparlör (dik, kısa kenarı sap boyunca) | 11 |
| Aralar ve arka duvar | 2.8 |
| **Gereken** | **111.4** |
| **Eldeki** (kulak kıvrımından önce) | **96** |

15.4 mm eksik. Hoparlör dik konunca orada sap da 17.4 mm yüksek kalır, kulağın üstünde incelemez. Bu yüzden pil sol sapa geçti.
Sağda kartla hoparlör arasında 26 mm boş kalıyor. Kart en çok 25 mm uzayabilir ya da oraya en çok ~24 mm boyunda bir pil sığar.

![sağ sapın içi](sag_ic.png)

## Sağ sap

Elektronik bölgesi dıştan 17.5 × 7.5 mm. Arkaya doğru 13.8, sonra ~10 mm'ye iner; kulak arkasında 4.8 mm kalın.
Kalınlık boyunca, dıştan içe:

| mm | Ne |
|---|---|
| 0–1.0 | dış duvar (dokunma) |
| 1.0–2.5 | kartın alt yüzündeki parçalar (en çok 1.4) |
| 2.5–3.3 | kart |
| 3.3–6.5 | kartın üst yüzündeki parçalar: **en çok 3.1** (modül, USB-C, FPC soketi) |
| 6.5–7.5 | kapak (şakağa bakan algılama) |

- **Dokunma:** dış yüzde 30 × 8 mm, 0.2 mm çukur şerit; burada duvar 0.8 mm. Kart pad'i duvardan ~1.5 mm içeride kalıyor;
  arayı bakır bant ya da iletken sünger kapatmalı.
- **Takınca algılama:** kapağın her yeri 1 mm.
- **USB-C:** alt kenarda, pimden 44 mm. Soket kartın üst yüzünde.
- **Mikrofon:** dış yüzde Ø1.2 delik, pimden 12 mm. Kartla duvar arasına ortası delik sünger halka gerekir.
- **Hoparlör:** kapağa bakar, önünde ~2 mm oda var. Kapakta 15 delik, alt duvarda kulağa bakan 5 yarık.
- **Kapak tırnakları** pimden 30, 56, 75 ve 94 mm'de. 27.5–32.5 mm arasında kartın üst yüzünde, üst ve alt kenardan
  0.7 mm içeriye kadar parça olmamalı.

## Sol sap

Dış biçimi aynı. Pil yuvası 45 × 12 × 5 mm, kalınlıkta 0.5 mm şişme payı var. Pilin arkası dolu, üstünde "remı" logosu.

![sol sapın içi](sol_ic.png)

## Kamera köşesi

- Kamera ve uyarı ışığı **tek damla biçimli çukurda**, yalnız sağda. Sol köşe düz.
- Kamera arkadan cebe girer: 8.8 × 8.8 mm, 5.5 mm boy. `kamera_kapagi` kapatır.
- **Işık çubuğu:** Ø2 × 6 mm şeffaf çubuk. LED kartın ön kenarında, alt (dışa bakan) yüzde ve menteşe hizasında olmalı.
  Işık ancak sap açıkken geçer.
- **Tahmin olan ölçüler:** `kamD` 8, `kamMod` 8.5, `kamBoy` 5.5, `fpcEn` 8.5.

![arkadan](arka.png)

## Menteşe ve kablolar

![menteşe](mentese.png)

- Üstte ve altta birer boğum çifti var, ortası boş. Kameranın yassı kablosu ve pil kablosu ortadan geçer.
- Yassı kablo pim ekseninin 0.8 mm **dışından** geçiyor. Böylece açıkken ve katlıyken boyu neredeyse aynı kalıyor.
  Hesaplanan en dar bükülme yarıçapı 2.3 mm (30° açıda).
- Kabloyu kapalı bir delikten geçirmek gerekmiyor; 12.5 mm'lik soket ucu menteşeden geçmiyor, iç taraftan yatırılıyor.
- **Pil kablosu:** çerçevenin arkasında, camların üstünde 2.2 × 1.6 mm kanal. En çok 2.0 × 1.2 mm iki damarlı kablo bastırılarak girer.
- **Durdurucu:** sapın dış yarısı çerçevenin arkasına dayanır.
- **Pimler:** sap başına 2 adet, 1.75 mm filament, **3.6 mm** boy, üstten ve alttan. Kör delik, pim kabloya ulaşamaz.
  Çıkarmak için sapı yarı katla, içeriden Ø1.1 delikten iğneyle it.
- Boğumlar ~2 mm yüksek. **En zayıf yer burası**, önce yalnız menteşeyi basıp dene.
- Katlama: sağ sap 90°, sol sap 76° hedeflendi; **şu an bu konumda iki sap birbirine değiyor.**

![katlı](katli.png)

## Montaj

1. Camları `cam.svg` ile kes, arkadan kanala bastır.
2. Işık çubuğunu arkadan it, bir damla yapıştır.
3. Kamerayı arkadan cebe koy, kablosu dışa doğru çıksın. `kamera_kapagi`'nı bas.
4. Pil kablosunu çerçevenin kanalına yatır.
5. Sapları tak, pimleri it. Kabloları menteşenin ortasından, içeriden yatır.
6. Kartı ayaklara, hoparlörü yuvasına, pili sola koy. Kabloları bağla.
7. Kapakları bastır. Açmak için alt kenardaki çentikten tırnakla kaldır.

## Kontroller

`./kontrol.sh`: son çalıştırmada 40 kontrolden 39'u tamam, 1 sorun: katlı iki sap birbirine değiyor.

- Sap + kapak ↔ çerçeve, kamera, kamera kapağı, ışık çubuğu: 0–90° arası 15°'de bir, iki yanda
- Yassı kablo ↔ çerçeve, sap, kapak: aynı açılarda
- Dışa 3°: çakışmalı (durdurucu)
- Katlı iki sap birbirine
- Kart, pil, hoparlör ↔ sap ve kapak; kart ve pil yukarıdan takılabiliyor mu
- Cam, kamera, kablo kanalı ↔ çerçeve; kamera ve kablo kanalı ile cam kanalı arasında en az 0.6 mm

Parçalar kutu olarak alındı; gerçek kart STEP'iyle yeniden bakılmalı.
