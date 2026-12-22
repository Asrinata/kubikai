# Remi Gözlük kasası, v6

![açık](acik.png)

**Durum: basılabilir.** Bütün bilgisayar kontrolleri geçti (79/79, artı katlanma ve sanal baskı testleri).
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
| 1 | `stl/deneme_mentese.stl`: menteşe ve delik mastarı | 1 sa | 6,1 cm³ |
| 2 | `stl/deneme_kapak.stl`: kapağın arkası ve kilit pimleri | 32 dk | 3,4 cm³ |
| 3 | `stl/deneme_kopru.stl`: köprü, elle bükülerek denenir | 41 dk | 6,7 cm³ |
| 4 | `stl/cerceve.stl` | 1 sa 57 dk | 18,5 cm³ |
| 5 | `stl/sag_sap.stl` | 1 sa 10 dk | 9,3 cm³ |
| 6 | `stl/sol_sap.stl` | 1 sa 8 dk | 10,5 cm³ |
| 7 | `stl/sag_kapak.stl`, `stl/sol_kapak.stl` | 18 + 12 dk | 2,8 cm³ |
| 8 | `stl/kamera_kapagi.stl`, `stl/remi_nokta.stl` (kırmızı) | 2 dk | 0,1 cm³ |

Deneme menteşesi rahat dönmüyorsa mastardaki deliklere bak (1,8 / 1,9 / 2,0 / 2,1 / 2,3 mm): filamentin sıkı girdiği delik
`D_CER`, rahat döndüğü delik `D_SAP` olur (`../kasa_govde/mentese.py`). Kapağın iç kenarında ikinci katman biraz taşar, orası pürüzlü çıkabilir.

## Pimler ve malzeme

| Ne | Adet | Boy |
|---|---|---|
| Sağ menteşe pimi, 1,75 filament | 2 | 5,4 mm |
| Sol menteşe pimi, 1,75 filament | 2 | 8,3 mm |
| Sağ kapak pimi, ön / arka | 1 + 1 | 13,7 / 13,1 mm |
| Sol kapak pimi | 1 | 12,2 mm |
| Cam, 2 mm (`cam.svg`) | 2 | 49,9 × 39,3 mm |
| Koruma devreli (PCM) pil | 1 | en çok 45 × 12 × 5 mm |
| Hoparlör | 1 | en çok 15 × 11 × 3,5 mm |
| Pil kablosu, 2 damarlı çok telli silikon | 1 | dış çap en çok yaklaşık 0,8 mm |
| Bakır folyo, köpük halka | | dokunma alanları ve mikrofon için |

`../kasa_govde/KAYNAK.md` pim boyunu 4,7 mm yazar; o, 19,5 mm yüksek menteşe içindir. Burada menteşe 21 mm, **bu tabloyu kullan.**

## Montaj sırası

1. Pil kablosunu çerçevenin arkasındaki kanala yatır. Menteşede biraz boşluk bırak.
2. Kamerayı ve LED'i çerçeveye arkadan tak, saplar takılı değilken. `kamera_kapagi`nı yapıştır.
3. Sağ sapın içine dokunma folyosunu ve mikrofonun köpük halkasını yapıştır, tellerini karta lehimle.
4. Kartı sağ sapa, hoparlörü arkasına, pili sol sapa koy.
5. Kamera kablosunu menteşenin ortasındaki pencereden geçirip karta tak. Menteşede 1,1 mm fazla boy kalsın.
6. Sapı arkadan düz it. Menteşe pimlerini üstten ve alttan penseyle bastır. Uçlarını önce hafif sivrilt.
7. Sapı 0–90° katla. Kablo sıkışmamalı.
8. Kapağı takarken arkasını hafif kaldır, ön kancaları yuvaya sür, sonra yatır. Kapak pimlerini alttan it.
9. Camları önden, bir kenardan başlayarak bastır.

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
| Sapın dolu önü | 16 | 10 |
| Sapın boş bölgesi | **31** | 18 |
| Kapağın arkası | 8 | 2 |

- En zayıf yer sağ sapta USB ağzının çevresi. Menteşe 21 mm'ye, sap burada 22 mm'ye çıkarıldı.
- **Menteşe pimi sigortadır:** uçta yaklaşık 10,5 N'da kesilir, sap kırılmadan önce. Yenisi filamentten kesilir. O anda sağ pim
  yatağındaki basınç 39 MPa'dır; bu eğilme değil ezilme basıncıdır, zorlanınca delik biraz genişleyebilir.
- Hesapta olmayanlar: katman yapışması, çentik, sapın yukarı-aşağı burulması, yıpranma, düşme.

## Öteki sonuçlar

| Kontrol | Sonuç |
|---|---|
| Katlanma | Sağ 90°, sol 85°; hiçbir açıda çakışma yok. Dışa 2,5°'de durur |
| Basılmış menteşe (dilimleyici çizgilerinden) | 0–90° dönüyor, en dar aralık sağ 0,20, sol 0,15 mm |
| Basılmış kapak (aynı yöntem) | Yuvasına giriyor, kenarda 0,15 mm aralık |
| Kamera kablosu | En küçük yarıçap 90°'de **3,0 mm, tam hedefte**. Kablo ömrü denenmeli |
| Duvarlar | Sap 1,4 mm, dokunma alanı 1,0 mm, köprü 2,2 mm |
| Pilin şişme payı | 0,6 mm |
| Kesinleşmiş kart (STEP, 76 katı) | Sapa, kapağa ve kabloya değmiyor |
| Kablosuz modülün üstü | Kapağa 0,6 mm boşluk |
| Mikrofon deliği | Ø1,0 mm, dışarı açık |
| Dokunma folyosunun yeri | 25 × 2,95 mm; pad'lere 2 mm tel boşluğu |

Tam liste: [`kontrol_sonuc.txt`](kontrol_sonuc.txt), [`baski_sonuc.txt`](baski_sonuc.txt).

## Tahminler ve açık işler

- **Kamera ölçüleri tahmin:** gövde 8,5 mm, mercek 7 mm. Elde modül yok. Gerçek modül gelmeden `cerceve.stl` ve `kamera_kapagi.stl` son hâli sayılmaz.
- Kamera kablosu tahminen 45–50 mm olmalı; modül seçilince ölçülecek.
- Kart, `claude/gozluk-pcb` dalındaki `gozluk/pcb/uretim/gozluk_kart.step` ile denendi (88358a1). Kablosuz modülün yüksekliği (2,6 mm) tahmin.
- **Dar yer:** dış yüzdeki dört yonganın (U2–U5) altında STEP modeline göre yalnız 0,04 mm, yonganın en büyük ölçüsüne (1,45 mm) göre 0,15 mm boşluk var.
  Kart tam oturmazsa göz tabanını orada hafifçe zımparala.
- LED kartta değil **çerçevede**, iki telle karta bağlanır.

## Yeniden üretme

`python3 uret.py` (STL, `cam.svg`, görüntüler), sonra `python3 kontrol.py` ve `python3 sanal_kapak.py`. Kart: `python3 kart_kontrol.py <gozluk_kart.step>` (`gmsh` gerekir). Menteşe testleri:
`cd ../kasa_govde && python3 katlanma_testi.py ../kasa/.ara/test/` ve `python3 sanal_baski.py ../kasa/.ara/test/ sag` (sonra `sol`).
OpenSCAD ve PrusaSlicer gerekir. `v3/` eski sürümdür.

## Biçimlerin kaynağı

- **Ön gövde:** "Glasses", Marius.Eder, https://sketchfab.com/3d-models/glasses-007651a9450746a5b6c5a126d484cd52,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **Değiştirildi:** ölçeklendi, kalınlaştırıldı, köşe, menteşe, cam kanalı, kamera cebi eklendi.
- Saplar, kapaklar, menteşe, kamera yuvası: kendi çizimimiz. Yazı tipi Caladea (OFL).
- Hiçbir markanın gözlüğü izlenmedi ya da ölçülmedi.
