# Remi Gözlük v2 kasası (kameralı)

Kalın asetat tarzı çerçeve. Sağ sapta ESP32-CAM ve elektronik var, sol sapta pil. Kamera, sağ menteşenin
yanındaki küçük **kamera kapsülünde** duruyor ve gözlüğün önüne bakıyor. Kapaklar tırnaklı, bastırınca "tık" diye oturuyor.
Ortak plan: `gozluk/KAMERA_PLAN.md`.

![Önden](montaj_on.png)

| Dosya | Ne | Baskı yönü |
|---|---|---|
| `stl/cerceve.stl` | Ön çerçeve (Varyant 1, varsayılan) + menteşe + burun pedleri + cam kanalı | Ön yüz tablaya |
| `stl/cerceve_v22.stl` / `_v26` / `_v29` | Değiştirilebilir ön çerçeveler (aşağıya bak) | Ön yüz tablaya |
| `stl/sag_sap.stl` / `stl/sag_kapak.stl` | **v2:** ESP32-CAM + taşıyıcı PCB, INMP441, TTP223, hoparlör | Dış yüz tablaya / dış yüz tablaya |
| `stl/kamera_kapsul.stl` | **Yeni:** OV2640 (66°) + gizlilik ışığı penceresi | Lens yüzü tablaya |
| `stl/kamera_kapsul_120.stl` / `_160.stl` | Geniş açılı lens için kapsül (lens daha uzun, ön duvar kalın) | Lens yüzü tablaya |
| `stl/sol_sap.stl` / `stl/sol_kapak.stl` | 180mAh LiPo, TP4056, anahtar, USB-C şarj deliği, dışta "remı" logosu (v1, değişmedi) | Dış yüz tablaya |
| `stl/remi_nokta.stl` | Logodaki ı'nın kırmızı noktası | Düz |
| `cam.svg` | Prototip camları (2 mm pleksi, lazer kesim, mm, kırmızı 0.1 mm çizgi) | — |
| `pcb_sinir.svg` | Taşıyıcı PCB'nin sapa sığan en büyük dış hattı + 2 pim deliği (sap koordinatı, mm) | — |
| `kontrol.sh` | Çakışma kontrolleri (openscad ile kesişim hacmi) | — |
| `uret.sh` | Bütün STL, SVG ve görselleri yeniden üretir | — |

Hiçbir parça destek istemiyor. PLA ya da PETG, 0.2 mm katman, %20 doluluk. Kapsül küçük ve ince duvarlı:
0.12-0.16 mm katman ve 0.4 mm nozulla daha temiz çıkar.

## Sağ sap v2

![Sağ sap içi](ic_sag.png)

- **Kalınlık aynı (9.6 mm), yükseklik değişti:** ESP32-CAM 27 mm yüksek olduğu için sapın ön kısmı aşağı doğru
  şişiyor (23 → 29.8 mm). Üst çizgi kaşla düz devam ediyor, alt çizgi ESP32-CAM'in arkasından kulağa doğru
  7.6°'lik eğimle yükselip yine 23 mm'ye iniyor ve kuyruk eskisi gibi incelip kıvrılıyor.
- **Yerleşim** (x: menteşeden mm):

  | x | Ne | Not |
  |---|---|---|
  | 4–15 | Boyun: FPC'nin fazlası (Z katlanır), ışık lifi, sol saptan gelen 2 kablo | 2× M2 vida başı burada |
  | 15–82.5 | Taşıyıcı PCB (0.8 mm), dış duvara yaslı; bakır yüz dışa bakar | arka uçta Ø1.9 iki pim |
  | 18.5–59 | ESP32-CAM, pinleriyle düz lehimli; SD yuvası PCB'ye, kalkan kapağa bakar, kamera soketi önde | kalkan üstü ile kapak arası 0.4 mm |
  | 60.5–79.5 | PAM8302 (taşıyıcıda) | |
  | 64–74, alt | 1×5 programlama başlığı delikleri (5V GND U0R U0T IO0) | kapak açılınca açıkta |
  | 81.2–111.2 | Hoparlör, kapağın ızgarasına yapışık | |
  | 84–100 | INMP441, hoparlörün altında dış duvara yapışık, mikrofon deliği önünde | Ø1 delik, dışta pah |
  | 100.5–111.5 | TTP223, hoparlörün altında; dışta Ø10 dokunma çukuru | dokunma noktası kulağın ~2 cm önü |

- Kapak tırnakları ESP32-CAM'in hizasında kısa (2.1 mm), kartın üstünde kalıyor; diğerleri eski boyda.
  Tırnakla açma çentiği ESP bölgesinin düz altında.

## Kamera

![Kamera kapsülü](kapsul.png)

- **75 mm FPC'li OV2640 gerekiyor.** ESP32-CAM'in kamera soketi sapın içinde, lens ise menteşenin önünde; yol
  ~35 mm (kapsül → sap duvarındaki yarık → boyun → soket). Kartın kendi kısa kablosu yetmez. Fazla ~40 mm boyunda
  Z şeklinde katlanır. FPC menteşeden **geçmiyor**: kapsül sapa vidalı, sapla birlikte döner.
- **Kapsül neden sapın dışında:** Lens çerçevenin ön yüzüyle aynı düzlemde (0.3 mm önde) ve çerçevenin dış
  kenarının 6.8 mm dışında. Böylece önünde hiçbir şey yok; 66°, 120° ve 160° konilerinin hiçbirine çerçeve girmiyor
  (`montaj_ust.png`, 160° koni). Kamera ekseni çerçeveye dik, sapın 6° açılmasından etkilenmiyor. Bedeli: sağ
  menteşede çerçeve kenarından 12.3 mm taşan, arkaya doğru sapın yüzüne incelen bir çıkıntı.
- **Lens tipi:** `kamTip` = 66 / 120 / 160. Satıcıların ölçüleri farklı; kartı alınca `KAM` satırını
  (kart kenarı, lens çapı, lens çıkıntısı, tutucu derinliği) kumpasla düzelt. 160° modül ~9×9×10 mm.
- **Görüntü 90° dönük gelecek:** FPC kapsülde sapın tarafına (kartın yan kenarından) çıkmak zorunda, yoksa
  yarıktan geçemiyor. OV2640 donanımda yalnız ayna/ters çevirir, 90° döndüremez; fotoğrafı telefon döndürür.
  Yön (saat yönü mü değil mi) ilk denemede belirlenir.
- **Gizlilik ışığı (GPIO4 flaş LED, düşük PWM):** LED ESP32-CAM'in üstünde, sapın içinde ve kapağa (başa)
  bakıyor; dışarıdan görünmesi için **1 mm PMMA ışık lifi** (yan ışımasız "end glow", metresi birkaç lira) ışığı
  lensin altındaki Ø1.2 pencereye taşıyor. Lifin LED tarafındaki ucunu 45° kes, kesik yüz yukarı bakacak şekilde
  LED'in üstüne yatır, bir damla şeffaf yapıştırıcıyla tut; kapaktaki küçük ped lifi bastırır. Pencere ucunu
  yüzeyle aynı kes ve ince zımparayla buzlu yap (her yönden görünsün). Lif yerine 3 mm LED istersen
  `isikTip="led3"` (GPIO4'e paralel, kendi direnciyle; pencere Ø2, arkasında LED cebi).
  Flaş LED'in kesin yeri PCB oturumundan gelince `flas` değerini düzelt (şimdilik kamera soketinin yanı, tahmin).

## Taşıyıcı PCB sınırı (PCB oturumu için)

`pcb_sinir.svg` sap koordinatındadır (x menteşeden, y menteşe altından, mm). Kesin KiCad dış hattı
`gozluk/pcb/dis_hat.svg` gelince `tasX0`, `tasX1`, `tasDelik`, `flas`, `progX/progY` güncellenip
`./kontrol.sh` yeniden çalıştırılacak.

| Ölçü | Değer |
|---|---|
| En büyük dış hat | `pcb_sinir.svg` (x 15–82.5; yükseklik ön kısımda 26.8, arkaya doğru daralır) |
| Kalınlık | 0.8 mm (sap derinliği bütçesi: 1.2 duvar + 0.8 PCB + 1.9 SD + 1.0 ESP PCB + 3.1 kalkan + 0.4 boşluk + 1.2 kapak = 9.6) |
| Sabitleme | Arka uçta 2 delik Ø2.2, merkezleri (81.0, 5) ve (81.0, 18); kasadaki Ø1.9 pimlere geçer. Ön taraf ESP32-CAM ile kapağa sıkışır |
| ESP32-CAM yeri | x 18.5–59, y −5.4–21.6, soket önde |
| Bakır yasak | ESP32-CAM'in arka (anten) ucu, x 52–59 altı |
| Programlama başlığı | 1×5, 2.54 mm, x 64–74.2, y ≈ 0.2 (PAM8302'nin altındaki boşluk). Başlık lehimlenmez, delikler açık kalır; programlarken erkek pin dizisi elle bastırılır (ya da 90° yatık başlık) |
| Dış yüz | Tek yüz bakırsa bakır taraf sap dış duvarına bakar; duvarla arası 0 mm, lehim tümsekleri ≤ 0.3 mm olsun |
| Kablolar | INMP441 (5), TTP223 (3), hoparlör (2), sol sap + ve GND (2) PCB'ye lehimli kablolarla |

## Cam yuvası

Camlar artık çerçevenin içindeki kanala oturuyor (eski basamak yerine):

| Parametre | Varsayılan | Ne |
|---|---|---|
| `camKal` | 2.0 | cam kalınlığı (pleksi 2 mm; optikçi camı genelde 1.8–2.2) |
| `camKanal` | 0.8 | kanal derinliği: cam açıklık kenarından bu kadar içeri girer |
| `camPay` | 0.15 | cam kanal dibinden bu kadar küçük kesilir |
| `camOn` | 1.2 | camın önündeki dudak |
| `camArka` | 0.35 | camı tutan arka dudak: büyütürsen sıkı, küçültürsen kolay takılır |

**Takma:** camı arkadan önce bir kenarıyla kanala sok, sonra karşı kenarı başparmakla bastır; arka dudağın
pahı onu kanala yönlendirir, cam "tık" diye yerleşir. PETG'de rahat, PLA'da sertse `camArka` 0.25 yap.
**Kesim dosyası:** `cam.svg` iki camı önden bakıldığı gibi, yerinde verir (Varyant 1). Başka varyant ya da
kalınlık için: `openscad -D 'part="cam"' -D stil=22 -D camKal=1.8 -o cam.svg gozluk.scad`
(sonra `uret.sh`'deki sed satırıyla çizgiyi kırmızı yap). Optikçiye götürürsen çerçeveyi ya da bu SVG'nin
çıktısını şablon olarak ver.

## Montaj

1. **Kapsül:** 75 mm FPC'li kamerayı kapsülün sap tarafındaki açıklıktan sok, lens ön delikten çıkana kadar ileri
   it (FPC kartın sap tarafındaki kenarından çıkıp geriye kıvrılır). Arkasına bir damla sıcak silikon. Işık lifini
   önden Ø1.2 delikten sok, yüzeyle aynı kes.
2. FPC'yi ve lifi sapın dış duvarındaki yarıktan içeri geçir. Kapsülü sapa yasla, içeriden **2× M2×8 sac vidası**
   (başı boyunda) ile sık.
3. Taşıyıcı PCB'yi (ESP32-CAM lehimli) arka deliklerinden pimlere geçirerek yerleştir. FPC'yi bir kez Z katlayıp
   ESP32-CAM'in önündeki sokete tak, kilidini kapat. Lifin 45° ucunu flaş LED'in üstüne yapıştır.
4. INMP441'i (port deliği mikrofon deliğine) ve TTP223'ü (ped tarafı dokunma çukuruna) hoparlörün altına,
   dış duvara yapıştır; INMP441'in yuvası alçak bir halkayla belli.
5. Hoparlörü kapağın ızgarasının arkasına sıcak silikonla yapıştır (arkasında sünger yeri yok, 0.2 mm kalıyor).
6. **Menteşe pimi:** 23 mm boyunda düz 1.75 mm filament. Eritme yok: yukarıdan sok, pense ile sonuna kadar it.
   Sapın deliğinde pim serbest döner, çerçevedeki 3 ince kaburga pimi sıkı tutar. Çıkarmak için alttan ataşla it.
   Çok sıkıysa `pinSik` 1.7, gevşekse 1.5 (varsayılan 1.6).
7. **Kablolar:** sol saptan iki kablo (OUT+ anahtardan sonra, GND) menteşe yanındaki delikten çıkar, çerçevenin
   arkasındaki üst kanaldan karşıya geçer, sağ sapın boynundaki delikten girer. Kanala yapıştırıcı sürme, bantla.
8. **Kod yüklemek:** sağ kapağı aç, USB-seri çeviriciyi programlama başlığı deliklerine bastır (IO0 jumper'ı GND'de).

## Çakışma kontrolü

`./kontrol.sh` (hızlı) ve `./kontrol.sh hepsi` (30 çerçeve varyantı + 3 kamera tipi) her parça çiftinin
kesişim hacmini openscad ile hesaplar. Son çalıştırma: **hepsi tamam** (yalnızca yüzey teması olanlar, örneğin
kapsülün sapa oturduğu yüz, "yalnız temas" diye geçer). Kontrol edilenler:

- ESP32-CAM, taşıyıcı PCB, PAM8302, INMP441, TTP223, hoparlör ↔ sap ve kapak (tırnaklar dahil), parçalar birbirleriyle
- kapak ↔ sap, kapsül ↔ sap, kamera modülü ↔ kapsül
- FPC yolu ve ışık lifi ↔ kapsül, sap, kapak, ESP32-CAM, taşıyıcı (FPC'nin sokete girdiği uç hariç)
- 30 çerçeve varyantı ↔ sağ sap + kapak + kapsül (açık), kesilen cam ↔ çerçeve
- kapsül ↔ çerçeve, sap içe 30°, 60°, 85° katlanırken

**Bilinen sorun (v1'den beri, değiştirilmedi):** çerçevedeki "açılma durdurucu" sapın iç tarafının önünde
durduğu için sap **içe katlanamıyor**, dışa ise serbest. Yani gözlük katlanmıyor (`k_katla_sap` bunu gösterir,
iki sapta da aynı). Sağda kapsül artık sapın dışa açılmasını 3–6° arasında durduruyor (çerçevenin dış kenarına dayanıyor). Katlanır menteşe ayrı bir iş:
durdurucu dış tarafa alınmalı ve sapın iç ön köşesi pahlanmalı.

## Ön çerçeve modelleri
Saplar ve elektronik hep aynı kalıyor, sadece ön çerçeve değişiyor. Pim eritilmediği için bir sap setine
istediğin kadar ön çerçeve basıp değiştirebilirsin. Kapsül sapta olduğu için çerçeve değişince kameraya dokunulmaz.
Değiştirirken iki kabloyu kanaldan çıkarman gerekiyor.

Seçilenler: **Varyant 1** (varsayılan), **Varyant 22**, **Varyant 26**, **Varyant 29**.
Toplam 30 varyant var, hepsi `stiller.jpg` ve `stiller_aile.jpg` dosyalarında (bu görseller v1 saplarla).
İstediğin modeli çıkarmak için:
`openscad -D 'part="cerceve"' -D stil=22 -o cerceve_v22.stl gozluk.scad`

## Remi logosu
Sol sapın dış yüzünde "remı" yazısı 0.6 mm derinliğinde oyulu, ı'nın üstünde 0.9 mm'lik bir cep var.
`remi_nokta.stl` parçasını **kırmızı** filamentle bas ve cebe bir damla yapıştırıcıyla bastır.

## Ölçü ayarı ve yeniden üretme
Parçalar gelince kumpasla ölç, `gozluk.scad` dosyasının başındaki ölçüleri düzelt (`esp*`, `pam`, `spk`,
`micD`, `ttp`, `KAM`, `bat`, `tp`, ...). Sonra:

```
./kontrol.sh hepsi   # çakışma yok mu
./uret.sh            # STL'ler, cam.svg, pcb_sinir.svg, PNG'ler (openscad + xvfb-run)
```

Görseller: `montaj_on.png` (önden), `montaj_ust.png` (üstten, 160° görüş konisi), `render_3d.png`,
`ic_sag.png` (sağ sap içi, kapak açık), `kapsul.png` (kamera kapsülü). `ic_sol.png`, `montaj_sol.png`,
`logo_sol.png`, `stiller*.jpg`, `secilenler.jpg` v1'den (sol taraf ve çerçeveler değişmedi; cam kanalı
dışarıdan görünmez). `gorsel/` klasöründeki three.js aracı çerçeve görselleri için hâlâ çalışır.
