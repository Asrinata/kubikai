# Remi Gözlük kasası, v5

![açık](acik.png)

> **Ara sürüm.** Üç şey değişecek: (1) kullanıcı kararıyla pimler çelik değil **1,75 mm filament** olacak, boğumlar ona göre
> yeniden çiziliyor (`../kasa_govde/mentese.py`); buradaki menteşe ve hesabı hâlâ **Ø3 çelik pim** içindir. (2) Kartın gerçek ölçüleri
> geldi, buradaki kart gözü eski üst sınırlara göre. (3) Kamera ölçüleri tahmin, elde modül yok.
>
> **Hiçbir parça basılmadı.** Aşağıdaki her sonuç bilgisayar hesabıdır; gerçek dayanım baskıyla denenmeli.

| Önden | Yandan |
|---|---|
| ![önden](onden.png) | ![yandan](yandan.png) |
| **Yarı katlı** | **Tam katlı** |
| ![yarı katlı](yari_katli.png) | ![katlı](katli.png) |
| **Menteşe, dıştan** | **Menteşe, içten (kapaksız)** |
| ![menteşe dış](mentese_disi.png) | ![menteşe iç](mentese_acik.png) |

## Sapların içi ve kapaklar

![saplar açık](ic.png)

Üstte sağ sap (yeşil/gri kart, kahverengi hoparlör), altta sol sap (mavi pil). Her sapın kapağı kendi altında.

- Kapak şakak yüzünde: önde iki tırnak, arkada M2 vida (sağda iki, solda bir). Yapıştırıcı yok, kart ve pil değiştirilebilir.
- Kapağın çevresinde 0,65 mm binili basamak var; ter ve toz doğrudan içeri girmez. Kapak sapın dış biçiminden kesildi, basamak kalmaz.
- Vida ucu pile 2,9 mm, karta 2,4 mm uzak. Pilin kapağa 0,38 mm şişme payı var.
- Kapağın altındaki iki kenara **Ø0,8 mm cam elyaf çubuk yapıştırılır. Bu şart:** çubuksuz sağ sapta gerilme 83 MPa'ya, solda 47 MPa'ya çıkıyor.
  Metal çubuk kullanılmaz, anteni bozar.

![patlak](patlak.png)

## Gerilme

Yük: menteşeden 100 mm geride yana 20 N, düz kiriş hesabı, cam kanalı, kamera cebi ve kablo yolu **açıkken**. Sınır 35 MPa (PETG).

| Kesit | MPa |
|---|---|
| Köprü (derinlik 8,6 mm) | 22 |
| Cam üstü + altı | 30 |
| Köşe, sağ / sol | 13 / 13 |
| Menteşenin çerçeve yanı, sağ / sol | 13 / 12 |
| Pim yatağı, sağ / sol (**çelik pim**, değişecek) | 34 / 22 |
| Sapın dolu önü, sağ / sol | 23 / 15 |
| Sapın boş bölgesi, sağ / sol (çubuklu, kapak hesaba katılmadı) | 16 / 16 |
| Kapağın arkası, sağ / sol | 16 / 5 |

Katman yapışması ve çentik hesapta yok. Cam kanalının götürdüğünü geri vermek için ön gövdenin arka yüzü 0,6 mm kalınlaştırıldı.
Bütün kontroller: [`kontrol_sonuc.txt`](kontrol_sonuc.txt).

## Kamera kablosu

Menteşede eksenin 0,8 mm dışından geçer, 1,1 mm fazla boy bırakılır. Hesapta 0–90° arasında en küçük yarıçap 3,4 mm (hedef 3 mm).
Kablo ömrü denenmeli.

## Dosyalar

| Dosya | Ne |
|---|---|
| `stl/cerceve.stl` | Çerçeve. Ön yüz tablaya |
| `stl/sag_sap.stl`, `stl/sol_sap.stl` | Saplar. Dış yüz tablaya |
| `stl/sag_kapak.stl`, `stl/sol_kapak.stl`, `stl/kamera_kapagi.stl` | Kapaklar |
| `stl/remi_nokta.stl` | Logodaki kırmızı nokta |
| `stl/deneme_kopru.stl` | **İlk basılacak:** köprü ve iki yanı, elle bükülerek denenir |
| `stl/deneme_mentese_cerceve.stl`, `stl/deneme_mentese_sap.stl` | Menteşe denemesi (yeni pimle değişecek) |
| `cam.svg` | İki cam, 2 mm, 50,6 × 39,5 mm; önden takılır |
| `kasa.py`, `uret.py`, `kontrol.py` | Model, üretim, kontroller |
| `v3/` | Önceki sürüm (arşiv) |

Malzeme PETG ya da PA12; **PLA değil**, kırılgan.

## Biçimlerin kaynağı

- **Ön gövde:** "Glasses", Marius.Eder, https://sketchfab.com/3d-models/glasses-007651a9450746a5b6c5a126d484cd52,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **Değiştirildi:** ölçeklendi, kalınlaştırıldı, köşe, menteşe, cam kanalı, kamera cebi eklendi.
- Saplar, kapaklar, menteşe, kamera yuvası: kendi çizimimiz. Yazı tipi Caladea (OFL).
- Hiçbir markanın gözlüğü izlenmedi ya da ölçülmedi.
