> **Arşiv.** Bu klasör kasanın v3 sürümü (elektroniksiz ince saplar, 30 eski çerçeve varyantı). Güncel kasa bir üst klasörde (v4).
> v3 çerçeveleri v4 saplarına uymaz: menteşe farklı.

# Remi Gözlük kasası, v3 (normal gözlük + kamera köşesi)

![önden](montaj_on.png)

v3'te gözlük, normal bir gözlük gibi görünsün diye yeniden yapıldı:

- **Saplar** elektroniksiz, normal kalınlıkta: menteşede 10.5×4.6 mm, uçta 5.6×3.5 mm.
- **Çerçeve** CC0 bir gözlük modelinin cam biçiminden üretildi. Ekartman 50, köprü 18, sap 145 mm.
- **Menteşe** artık **içe katlanıyor**.
- **Sağ uç köşede** öne bakan 8 mm kamera lensi ve 3 mm kamera uyarı LED'i için yer var.

v2'deki ESP32-CAM'li kalın sağ sap kaldırıldı. Hâlâ git geçmişinde: bu daldaki
"Gözlük kasası v2: kameralı sağ sap, kamera kapsülü, cam kanalı" commit'i. Elektronikli sap kart
kesinleşince (büyük olasılıkla XIAO ESP32S3 Sense) ayrıca yapılacak. Bu sürümdeki parçalar elektronikten bağımsız.

![3B](render_3d.png)

| Dosya | Ne | Baskı yönü |
|---|---|---|
| `stl/cerceve.stl` | Ön çerçeve (Remi, CC0 cam biçimi): menteşe boğumları, burun pedleri, cam kanalı, kamera köşesi | Ön yüz tablaya |
| `stl/cerceve_v22.stl` / `_v26` / `_v29` | Eski varyantlar (aynı menteşe ve kamera köşesiyle, kendi cam ölçüleriyle) | Ön yüz tablaya |
| `stl/sag_sap.stl` | Sağ sap (düz) | Dış yüz tablaya |
| `stl/sol_sap.stl` | Sol sap, dış yüzünde "remı" logosu | Dış yüz tablaya |
| `stl/remi_nokta.stl` | Logodaki ı'nın kırmızı noktası | Düz |
| `cam.svg` | Kesilecek iki cam (2 mm pleksi, lazer, mm, kırmızı 0.1 mm çizgi), önden bakış, yerinde | — |
| `cam_cc0_ham.svg` | Kaynak modelden çıkarılan ham cam hattı (50 mm genişliğe ölçekli, kanal payı yok) | — |
| `kontrol.sh` | Çakışma ve katlanma kontrolleri | — |
| `uret.sh` | Bütün STL, SVG ve görselleri yeniden üretir | — |

Hiçbir parça destek istemiyor. PLA ya da PETG, 0.2 mm katman, %20 doluluk (saplar için 4 duvar önerilir).

## Model kaynağı ve lisans

**Kaynak:** "LowPoly Glasses Pack", hazırlayan iPoly3D, OpenGameArt.org.
- Sayfa: https://opengameart.org/content/lowpoly-glasses-pack
- Lisans: **CC0 1.0** (kamu malı), https://creativecommons.org/publicdomain/zero/1.0/
- İndirilen dosya: `lowpoly_glasses.zip`

Paketteki 29 modelden `glasses10.001.obj` (klasik, köşeleri yuvarlatılmış dikdörtgen çerçeve) seçildi.

**Model neden doğrudan basılmadı:** bu bir oyun modeli. Sapları tel inceliğinde, çerçevesi tek yüzey
kalınlığında olduğu için baskıya uygun değil. Bu yüzden modelin yalnızca **cam biçimi** (camın
`Material.024` kenar döngüsü) alındı ve çerçeve basılabilir olarak OpenSCAD'de yeniden kuruldu.

Cam biçiminin çıkarılışı:
1. Cam kenar döngüsü çıkarıldı (sağ cam, +x dış taraf, en/boy 0.663).
2. Chaikin ile 3 kez yumuşatıldı, 112 noktaya seyreltildi.
3. Sonuç `gozluk.scad` içinde `CC0_CAM` olarak duruyor: genişlik 1'e normalize, `CC0_ORAN` = 0.662.

Çerçeve kenarı, köprü, uç parçalar, menteşe, kanal ve burun pedleri bu biçimin etrafına parametrik eklendi.

**Bakılan diğer kaynaklar:**

| Kaynak | Sonuç |
|---|---|
| Sketchfab (CC0 filtresiyle) | Gözlük yok |
| Womp "Rectangular Glasses" | CC0, ama yalnız Pro hesapla tarayıcıda açılıyor ("No downloads") |
| Printables, Thingiverse | Bu ortamdan erişilemedi (403) |

## Ölçüler (hepsi `gozluk.scad` başında)

| Parametre | Varsayılan | Ne |
|---|---|---|
| `ekartman` | 50 | cam genişliği (A ölçüsü); cam yüksekliği CC0 oranından 33.1 |
| `kopru` | 18 | köprü (camlar arası, DBL); 18–20 için değiştir |
| `sapBoy` | 145 | sap boyu (pimden uca, eğri boyunca); örnek `-D sapBoy=140` |
| `rimN` | 4 | çerçeve kenarı (önden) |
| `endW` | 4.4 | cam kenarından sonra uç parça; kamera cebi cam kanalına değmesin diye |
| `Fd` | 5.5 | çerçeve derinliği |
| `splay` | 6° | sapların dışa açılması |

Toplam genişlik 138.7 mm (menteşe yanakları dahil).

## Menteşe (katlanma düzeltildi)

![katlı](katli.png)

**v1/v2'deki sorun:** iç durdurucu sapın iç ön köşesinin önündeydi. Bu yüzden sap içe katlanamıyordu, dışa ise
serbest açılıyordu.

**v3'teki menteşe:**
- **3 boğumlu:** çerçevede alt ve üst boğum, sapta orta boğum. Pim ekseni sap kalınlığının ortasında.
- Çerçevenin pim arkasındaki bloğu yalnız **dış yarıda**. İç taraf boş, sap içe 90°'ye kadar serbest döner.
- **Açılma durdurucu** sapın **dış yanağı**: sap açılınca yanak çerçeve uç parçasının dış yüzüne dayanır.
  Kontrolde dışa 4°'de çakışıyor, yani durdurucu tutuyor.
- **Pim:** 10.5 mm boyunda düz 1.75 mm filament.
  - Sapın deliğinde serbest döner (Ø1.95). Çerçevenin deliğindeki 3 ince kaburga (`pinSik` 1.6) onu sıkı tutar.
  - Delik uçları pahlı: yukarıdan sok, pense ile it. Çıkarmak için alttan ataşla it.
  - Çok sıkıysa `pinSik` 1.7, gevşekse 1.5.

![menteşe](mentese.png)

## Kamera köşesi (sağ uç)

![kamera köşesi](kamera_kose.png)

Önden bakınca sol üstte, yani takanın sağında:

- **Lens deliği:** Ø`kamD`+0.3 = 8.3 mm. Önünde 1.0 mm duvar (`kamOnK`) ve 0.5 mm pah var.
  Lens, menteşenin hemen yanında ve cam kanalının dışında; çerçeve görüşü kapatmıyor.
- **Modül cebi:** 9×9 mm (`kamCep`), arkadan açık. Çerçevenin arkasına eklenen 3.2 mm'lik kutuyla
  toplam 7.7 mm derin. Modül arkadan sokulup sıcak silikonla tutturulur. Kutu, katlanan sağ sapa değmiyor
  (0–90° kontrol edildi).
- **Kamera uyarı LED'i:** 3 mm through-hole, ayrı parça (flaş LED'den ışık lifi yok).
  - Lensin 1 mm altında, Ø3.15 delikte. Kubbesi önden görünür.
  - 4.4 mm derinlikten sonra flanş ve bacaklar için Ø4 boşluk var.
  - Kablolar elektronik kesinleşince sapın içinden geçecek.
- Ölçüler parametrik (`kamD`, `kamCep`, `ledD`). Kamera yeri istemiyorsan `kamAc=false`.

## Cam yuvası

Camlar çerçevedeki kanala oturuyor. 50 mm ekartman için `cam.svg` hazır.

| Parametre | Varsayılan | Ne |
|---|---|---|
| `camKal` | 2.0 | cam kalınlığı (pleksi 2 mm; optikçi camı genelde 1.8–2.2) |
| `camKanal` | 0.8 | kanal derinliği: cam açıklık kenarından bu kadar içeri girer |
| `camPay` | 0.15 | cam kanal dibinden bu kadar küçük kesilir |
| `camOn` | 1.2 | camın önündeki dudak |
| `camArka` | 0.35 | camı tutan arka dudak: büyütürsen sıkı, küçültürsen kolay takılır |

**Takma:**
1. Camı arkadan, önce bir kenarıyla kanala sok.
2. Karşı kenarı başparmakla bastır. Arka dudağın pahı camı kanala yönlendirir, cam "tık" diye yerleşir.

PETG'de rahat takılır. PLA'da sertse `camArka` 0.25 yap.

**Başka bir cam için kesim dosyası:**
```
openscad -D 'part="cam"' -D ekartman=52 -D camKal=1.8 -o cam.svg gozluk.scad
```
Ya da `./uret.sh stl`; bu, çizgiyi de kırmızı yapar. Optikçiye götürürsen çerçeveyi ya da bu SVG'nin çıktısını şablon olarak ver.

## Montaj

1. **Camlar:** `cam.svg` ile 2 mm pleksiden kes, arkadan kanala tak.
2. **Kamera ve LED** (elektronik gelince):
   - LED'i arkadan sok, kubbe önden görünsün.
   - Kamera modülünü arkadan cebe it, lens ön delikte ortalansın. Sıcak silikonla tuttur.
3. **Saplar:**
   - Sapın orta boğumunu çerçevenin iki boğumu arasına sok.
   - 10.5 mm filament pimi üstten it, pim yüzeyle aynı kalsın.
   - Logolu sap solda, logosu dışta.
4. **Logo:** `remi_nokta.stl`'i kırmızı bas, sol saptaki ı'nın cebine bir damla yapıştırıcıyla bastır.

## Çakışma ve katlanma kontrolü

`./kontrol.sh` (Remi çerçeve) ve `./kontrol.sh hepsi` (artı 30 eski varyant), parça çiftlerinin kesişim hacmini
openscad ile hesaplıyor. İşler paralel koşuyor. Kontrol edilenler:

- açık sap ↔ çerçeve: boş olmalı
- sap içe 10°, 30°, 60°, 90° katlanırken ↔ çerçeve ve kamera kutusu: boş olmalı
- sap dışa 4° ↔ çerçeve: **dolu** olmalı (durdurucu çalışıyor)
- kesilen cam ↔ çerçeve, kamera/LED delikleri ↔ cam kanalı: boş olmalı
- `hepsi`: 30 varyantın her birinde açık sap, 90° katlı sap, cam ve kamera köşesi

Son çalıştırma (`hepsi`, 132 kontrol): **hepsi tamam**. Yalnız yüzey teması olanlar "boş/temas" sayılıyor. Dışa 4°'de beklenen
temas 4.5 mm³. İlk turda eski varyant 9, 10, 12, 15 ve 20'de camın üst dış köşesi kamera cebine 0.5 mm'den yakın çıkmıştı.
Bu varyantlarda uç parça kendiliğinden 1 mm (varyant 10'da 2 mm) genişliyor (`endEk`); yeniden kontrol edildi, tamam.

## Ön çerçeve modelleri

Saplar ve menteşe aynı kalıyor, yalnız ön çerçeve değişiyor. Pim eritilmediği için bir sap setine istediğin kadar ön
çerçeve basıp değiştirebilirsin.

- Varsayılan: **Remi (CC0)**, `stil=0`.
- Eski 30 varyant `stil=1..30` ile hâlâ seçilebilir. Görselleri `stiller.jpg`, `stiller_aile.jpg` ve
  `secilenler.jpg` dosyalarında; bu görseller v1 saplarla çekildi.
- Örnek: `openscad -D 'part="cerceve"' -D stil=22 -o cerceve_v22.stl gozluk.scad`

Eski varyantlar kendi cam ölçülerini kullanıyor; `ekartman`/`kopru` yalnız `stil=0` için geçerli.

## Remi logosu

![logo](logo_sol.png)

Sol sapın dış yüzünde "remı" yazısı 0.6 mm derinliğinde oyulu, ı'nın üstünde 0.9 mm'lik bir cep var.

## Yeniden üretme

- `./uret.sh`: STL, SVG ve PNG.
- `./uret.sh stl`: yalnız STL ve SVG.

Gerekenler: OpenSCAD 2021.01+, PNG'ler için `xvfb-run`. Görsel aracı için `gorsel/README.md`.
