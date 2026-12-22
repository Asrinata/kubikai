# Remi Gözlük kasası, v6

![açık](acik.png)

**Durum: basılabilir.** Bütün bilgisayar kontrolleri geçti (102/102, artı katlanma, sanal baskı ve gerçek kart testleri).
**Hiçbir parça henüz basılmadı;** aşağıdaki her sayı hesaptır. Önce üç deneme parçasını bas.

| Önden | Yandan |
|---|---|
| ![önden](onden.png) | ![yandan](yandan.png) |
| **Yarı katlı** | **Tam katlı** |
| ![yarı katlı](yari_katli.png) | ![katlı](katli.png) |
| **Menteşe, dıştan** | **Menteşe, içten (kapaksız)** |
| ![menteşe dış](mentese_disi.png) | ![menteşe iç](mentese_acik.png) |

Her şey plastik: menteşe ve kapak pimleri 1,75 mm filament. Metal vida, pim ya da çubuk yok.

## Baskı

Malzeme **PETG ya da PA12. PLA değil**, kırılgan.

| Ayar | Değer |
|---|---|
| Katman / uç | 0,2 mm / 0,4 mm |
| Duvar / doluluk | 4 duvar, %100 |
| Destek | **Yok** |
| Kenarlık (brim) | 4 mm |
| Fil ayağı düzeltmesi | 0,1 mm |
| PETG sıcaklığı | 240 °C uç, 75 °C tabla (filamentin kutusuna uy) |

STL'ler baskı yönünde duruyor. **Çevirme, aynalama.** PrusaSlicer bu ayarlarla hiçbirinde uyarı vermedi.

| Sıra | Dosya | Süre | Hacim |
|---|---|---|---|
| 1 | `stl/deneme_mentese.stl`: menteşe ve delik mastarı | 1 sa | 6,0 cm³ |
| 2 | `stl/deneme_kapak.stl`: kapağın arkası ve kilit pimleri | 35 dk | 3,7 cm³ |
| 3 | `stl/deneme_kopru.stl`: köprü, elle bükülerek denenir | 41 dk | 6,7 cm³ |
| 4 | `stl/cerceve.stl` | 1 sa 57 dk | 18,5 cm³ |
| 5 | `stl/sag_sap.stl` | 1 sa 10 dk | 9,2 cm³ |
| 6 | `stl/sol_sap.stl` | 1 sa 8 dk | 10,5 cm³ |
| 7 | `stl/sag_kapak.stl`, `stl/sol_kapak.stl` | 18 + 12 dk | 2,7 cm³ |
| 8 | `stl/kamera_kapagi.stl`, `stl/remi_nokta.stl` (kırmızı) | 2 dk | 0,1 cm³ |

Deneme menteşesi rahat dönmüyorsa mastardaki deliklere bak (1,8 / 1,9 / 2,0 / 2,1 / 2,3 mm): filamentin sıkı girdiği delik
`D_CER`, rahat döndüğü delik `D_SAP` olur (`../kasa_govde/mentese.py`). Kapağın iç kenarında ikinci katman biraz taşar, orası pürüzlü çıkabilir.

## Pimler ve malzeme

| Ne | Adet | Boy |
|---|---|---|
| Sağ menteşe pimi, 1,75 filament | 2 | 5,2 mm |
| Sol menteşe pimi, 1,75 filament | 2 | 8,3 mm |
| Sağ kapak pimi, ön / arka | 1 + 1 | 13,7 / 13,1 mm |
| Sol kapak pimi | 1 | 12,2 mm |
| Cam, 2 mm (`cam.svg`) | 2 | 49,9 × 39,3 mm |
| Koruma devreli (PCM) pil | 1 | en çok 45 × 12 × 5 mm |
| Hoparlör | 1 | en çok 15 × 11 × 3,5 mm |
| Kamera: OV2640, 24 pin, **75 mm** kablolu, küçük mercekli (66–68°) | 1 | gövde en çok 8,8 mm |
| Çok telli silikon tel: pil +, pil −, LED + | 3 | dış çap en çok 0,8 mm |
| Bakır folyo, köpük halka | | dokunma alanları ve mikrofon için |

Pim boyunda **bu tabloyu kullan**; `../kasa_govde/KAYNAK.md` başka menteşe ölçüsü için yazılmış olabilir.

## Montaj sırası

1. Pil tellerini çerçevenin arkasındaki kanala yatır.
2. LED'i yerine koy. **LED'in − ucunu çerçevede pil − teline bağla**, dördüncü tel gerekmez.
3. Kamerayı çerçeveye arkadan tak, saplar takılı değilken. **Kamera 180° dönük: şerit buruna doğru çıkmalı.** Görüntü yazılımda döndürülür.
4. Şeridi kameranın arkasından geri döndür. Ucunu dışarıda bırak ve `kamera_kapagi`nı yapıştır.
5. Sağ sapın içine dokunma folyosunu ve mikrofonun köpük halkasını yapıştır, tellerini karta lehimle. Kartı yerine koy.
6. Hoparlörü sağ sapa, pili sol sapa koy.
7. Sapı arkadan düz it. Menteşe pimlerini üstten ve alttan penseyle bastır. Uçlarını önce hafif sivrilt.
8. Şeridi ve telleri menteşe penceresine **şakak tarafından yana kaydırarak** yatır. Şeridin sert ucu (12,8 mm) pencereden düz geçmez.
   Pil telleri şeridin üstünde üst üste, LED teli altında. Menteşede şeride 1,6 mm, tellere 0,9 mm fazla boy bırak.
9. Telleri lehimle: pil + ve − kartın dış yüzündeki pil alanlarına, LED + kartta **D1'in artı alanına**. D1 karta takılmaz.
10. Şeridi aşağıdaki gibi katla ve sokete tak.
11. Sapı 0–90° katla. Şerit ve teller sıkışmamalı.
12. Kapağı takarken arkasını hafif kaldır, ön kancaları yuvaya sür, sonra yatır. Kapak pimlerini alttan it.
13. Camları önden, bir kenardan başlayarak bastır.

### Kamera şeridini katlama

**Ters takılırsa kamera yanabilir.** Gerilim vermeden önce 1 ve 24'ü ölçü aletiyle doğrula. Şeridin üstünde 1 ve 24 yazar.

![katlama](katlama.png)

Sağ sapa kapak tarafından bakıyorsun: menteşe solda, kulak sağda. Önce kâğıt şeritle dene.

1. Şerit menteşeden arkaya uzanır. **1 numaralı kenar altta.** Üstteyse kamera ters dönük takılmıştır.
2. A çizgisinden geri katla, şeridi menteşeye doğru 3,9 mm yukarı kaydır. USB'nin üstünde yalnız ilk kat kalmalı.
3. B çizgisinden yeniden arkaya katla.
4. 45° yukarı katla, kartın üst kenarından aşağı döndür ve sokete sok. **1 numara menteşe tarafında** olmalı (J1'in 1 numarası).

Yeni katlar kart tarafında kalır. Şeridi keskin ezme, katlarda en az 0,5 mm yarıçap bırak ve ince bantla sabitle.

Sökmek için pimleri karşı taraftaki küçük delikten iğneyle it. Önce sağ sap, sonra sol sap katlanır.

![saplar açık](ic.png)
![patlak](patlak.png)

## Dayanım

Menteşeden 100 mm geride yana kuvvet: çerçevede 20 N, saplarda 12 N. Düz kiriş hesabı, bütün boşluklar açık, kapağın katkısı
sayılmadı. Kesitler 0,5 mm'de bir tarandı. Sınır 35 MPa (PETG).

| Kesit | Sağ | Sol |
|---|---|---|
| Köprü (derinlik 8,6 mm) | 21 | |
| Cam üstü + altı | 27 | |
| Köşe | 13 | 13 |
| Menteşenin çerçeve yanı | 12 | 11 |
| Sapın dolu önü | 17 | 10 |
| Sapın boş bölgesi | **33** | 18 |
| Kapağın arkası | 8 | 2 |

- En zayıf yer sağ sapta USB ağzının çevresi. Menteşe 21 mm'ye, sap burada 22 mm'ye çıkarıldı.
- **Menteşe pimi sigortadır:** uçta yaklaşık 10,5 N'da kesilir, sap kırılmadan önce. Yenisi filamentten kesilir. O anda sağ pim
  yatağındaki ezilme basıncı 35 MPa'dır; zorlanınca delik biraz genişleyebilir.
- Hesapta olmayanlar: katman yapışması, çentik, sapın yukarı-aşağı burulması, yıpranma, düşme.

## Öteki sonuçlar

| Kontrol | Sonuç |
|---|---|
| Katlanma | Sağ 90°, sol 85°; hiçbir açıda çakışma yok. Dışa 2,5°'de durur |
| Basılmış menteşe (dilimleyici çizgilerinden) | 0–90° dönüyor, en dar aralık sağ 0,20, sol 0,15 mm |
| Basılmış kapak (aynı yöntem) | Yuvasına giriyor, kenarda 0,15 mm aralık |
| Kamera şeridi, menteşede 0–90° | Sıkışmıyor, en küçük yarıçap 3,6 mm. Kablo ömrü denenmeli |
| Kamera şeridi, boy | Yol 67 mm, şerit yaklaşık 68 mm; fazlası soketin üstünde katlı |
| Pil ve LED telleri, 0–90° | İki menteşede de sıkışmıyor, en küçük yarıçap 3,3 mm |
| 1 numaralı bacak | J1'in 1 numarasına geliyor; fotoğraf, kat sırası ve kart dosyasıyla doğrulandı |
| Duvarlar | Sap 1,4 mm, dört yonganın altı 1,1 mm, dokunma alanı 1,0 mm, köprü 2,2 mm |
| Pilin şişme payı | 0,6 mm |
| Kesinleşmiş kart (STEP, 76 katı) | Parçalarla plastik arası her yerde en az 0,32 mm (sınır 0,30) |
| Kablosuz modülün üstü | Kapağa 0,6 mm boşluk |
| Mikrofon deliği | Ø1,0 mm, dışarı açık |
| Dokunma folyosunun yeri | 25 × 2,95 mm; pad'lere 2 mm tel boşluğu |

Tam liste: [`kontrol_sonuc.txt`](kontrol_sonuc.txt), [`baski_sonuc.txt`](baski_sonuc.txt).

## Tahminler ve açık işler

- **Kamera gelince kumpasla ölç, çerçeveyi ondan sonra bas.** Ölçüler satıcı fotoğrafından, ±0,3 mm: gövde 8,8, şerit 6,4, uç 12,8 × 4,8 mm.
  Mercek çapı (7,0) ve yükseklik (5,5) tahmin. Gövde 9,1 mm'yi geçerse menteşenin arasından geçmez.
- Satıcı belgesindeki 75 mm'lik fotoğrafta geniş (160°) mercek var. **Sipariş ederken 75 mm ile küçük merceğin birlikte satıldığını sor.**
- Katlı şerit kapağın altına yaklaşık 0,1 mm payla sığıyor. Kapak zorlanırsa katları gevşet, bastırma.
- Kart, `claude/gozluk-pcb` dalındaki `gozluk/pcb/uretim/gozluk_kart.step` ile denendi (88358a1). Kablosuz modülün yüksekliği (2,6 mm) tahmin.
- LED kartta değil çerçevede.

## Yeniden üretme

`python3 uret.py` (STL, `cam.svg`, görüntüler), sonra `python3 kontrol.py` ve `python3 sanal_kapak.py`. Kart: `python3 kart_kontrol.py <gozluk_kart.step>` (`gmsh` gerekir).
Menteşe testleri bizim ölçülerle: `python3 mentese_test.py katlanma_testi` ve `python3 mentese_test.py sanal_baski sag` (sonra `sol`).
OpenSCAD ve PrusaSlicer gerekir. `v3/` eski sürümdür.

## Biçimlerin kaynağı

- **Ön gövde:** "Glasses", Marius.Eder, https://sketchfab.com/3d-models/glasses-007651a9450746a5b6c5a126d484cd52,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **Değiştirildi:** ölçeklendi, kalınlaştırıldı, köşe, menteşe, cam kanalı, kamera cebi eklendi.
- Saplar, kapaklar, menteşe, kamera yuvası: kendi çizimimiz. Yazı tipi Caladea (OFL).
- Hiçbir markanın gözlüğü izlenmedi ya da ölçülmedi.
