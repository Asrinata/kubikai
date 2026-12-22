# Remi gözlük ön gövdesi

![önizleme](onizleme.png)

**Kaynak:** "Glasses", hazırlayan **Marius.Eder**, https://sketchfab.com/3d-models/glasses-007651a9450746a5b6c5a126d484cd52
**Lisans:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kullanan herkes bu ismi, bağlantıyı, lisansı ve
"değiştirildi" notunu yazmalı. Modelde marka adı ya da logo bulunmadı.

**Bizim değişiklikler:** 50 mm ekartmana ölçeklendi, simetrik yapıldı, saplar atıldı, kalınlaştırıldı, kapalı katıya çevrildi.

| Dosya | Ne |
|---|---|
| `kaynak_model.glb` | İndirilen model, değiştirilmemiş |
| `on_govde.stl` | Kalınlaştırılmış ön gövde (mm, su geçirmez). Cam kanalı, menteşe, kamera deliği **henüz yok** |
| `kalinlastir.py` | `on_govde.stl`'yi üretir ve sağlamlık hesabını yazar |
| `mentese.py`, `mentese.png` | Katlanma menteşesi: köşeye yumuşak geçiş, saplar (içi dolu taslak), çakışma testi. Bizim çizimimiz |
| `onizleme.png` | Taslak görüntü: saplar, kamera ve LED temsilî |

Koordinat: önden bakınca +x sağda, yani **+x takanın solu, −x takanın sağı** (elektronik ve kamera −x tarafında), y yukarı, z öne. Merkez, kaynak çerçevenin ortası.

| | Kaynak | Kalınlaştırılmış |
|---|---|---|
| Genişlik × yükseklik | 140,4 × 48,2 mm | 142,6 × 49,9 mm |
| Görünen cam açıklığı | ~50 mm | 48,3 × 37,8 mm (0,85 mm kanalla cam 50 × 39,5) |
| Köprü derinliği × yüksekliği | 4,2 × 6,6 mm | **8,1 × 9,9 mm** |
| Köprüde gerilme, 20 N | 138 MPa | **25 MPa** |
| Cam üstü + altında gerilme, 20 N | 75 MPa | **34 MPa** |

Gerilme: sap ucundan (menteşeden 100 mm) yana 20 N çekilince düz kiriş hesabı. Cam kanalı, çentik ve katman yapışması
hesaba katılmadı; **gerçek dayanım baskıyla denenmeli**.
