# Akıllı gözlük kasası (ekransız, ses + mikrofon)

Kalın asetat tarzı çerçeve. Sağ sapta elektronik, sol sapta pil var. Kapaklar tırnaklı, bastırınca "tık" diye oturuyor.

| Dosya | Ne | Baskı yönü |
|---|---|---|
| `stl/cerceve.stl` | Ön çerçeve (Varyant 1, varsayılan) + menteşe + burun pedleri | Ön yüz tablaya |
| `stl/cerceve_v22.stl` / `stl/cerceve_v26.stl` / `stl/cerceve_v29.stl` | Değiştirilebilir ön çerçeveler (aşağıya bak) | Ön yüz tablaya |
| `stl/sag_sap.stl` / `stl/sag_kapak.stl` | Super Mini, TTP223, INMP441, PAM8302, hoparlör | Dış yüz tablaya |
| `stl/sol_sap.stl` / `stl/sol_kapak.stl` | 180mAh LiPo, TP4056, anahtar, USB-C şarj deliği, dışta "remı" logosu | Dış yüz tablaya |
| `stl/remi_nokta.stl` | Logodaki ı'nın kırmızı noktası (küçük disk) | Düz |

Hiçbir parça destek istemiyor. PLA ya da PETG, 0.2mm katman, %20 doluluk kullan.

## Montaj
- **Menteşe pimi:** 23mm boyunda düz bir 1.75mm filament parçası. Eritme yok: yukarıdan sok, pense ile
  sonuna kadar it. Sapın deliğinde pim serbest döner. Çerçevenin deliğindeki 3 ince kaburga pimi sıkıca tutar.
  Çıkarmak için alttan ataşla ya da ince bir çubukla it. Deliklerin iki ucu pahlı, pim kolay girer.
  Çok sıkıysa `pinSik` değerini 1.7 yap, gevşekse 1.5 yap (varsayılan 1.6).
- **Kablolar:** Sol saptan iki kablo (OUT+ anahtardan sonra, GND) menteşenin yanındaki delikten çıkar, çerçevenin arkasındaki üst kanaldan karşıya geçer. Kanala yapıştırıcı sürme (çerçeve değişebilsin), kabloyu bantla ya da bir damla sıcak silikonla tut. Menteşede biraz boşluk bırak, katlanırken kablo esnesin.
- **Mikrofon (INMP441):** Sesi PCB'nin altındaki delikten alıyor. O yüzü sapın dış duvarına, mikrofon deliğinin tam üstüne yapıştır ve etrafını sıcak silikonla kapat.
- **TTP223:** Ped tarafını dış duvardaki yuvarlak çukurun arkasına yapıştır. Super Mini onun üstüne oturur.
- **Hoparlör:** Kapağın ızgarasının arkasına sıcak silikonla yapıştır, arkasına küçük bir sünger koy.
- **Kod yüklemek için** sağ kapağı açıp Super Mini'nin USB-C'sine takman gerekiyor (ya da ileride kablosuz OTA ile).

## Ön çerçeve modelleri
Saplar ve elektronik hep aynı kalıyor, sadece ön çerçeve değişiyor. Pim eritilmediği için bir sap setine
istediğin kadar ön çerçeve basıp değiştirebilirsin. Değiştirirken iki kabloyu da kanaldan çıkarman gerekiyor.
Bu yüzden kanala yapıştırıcı sürme, kabloyu bantla ya da bir damla sıcak silikonla tut.

Seçilenler: **Varyant 1** (varsayılan), **Varyant 22**, **Varyant 26**, **Varyant 29**.
Toplam 30 varyant var, hepsi `stiller.jpg` ve `stiller_aile.jpg` dosyalarında.
İstediğin modeli çıkarmak için:
`openscad -D 'part="cerceve"' -D stil=22 -o cerceve_v22.stl gozluk.scad`

## Remi logosu
Sol sapın dış yüzünde "remı" yazısı 0.6mm derinliğinde oyulu, ı'nın üstünde 0.9mm'lik bir cep var.
`remi_nokta.stl` parçasını **kırmızı** filamentle bas ve cebe bir damla yapıştırıcıyla bastır.
İstersen yazının içini beyaz ya da gümüş boya kalemiyle doldurup fazlasını sil.

## Ölçü ayarı
Parçalar gelince kumpasla ölç, `gozluk.scad` dosyasının başındaki ölçüleri düzelt
(`mc`, `pam`, `spk`, `bat`, `tp`, ...). Çerçeve için `lensW`, `lensH`, `bridge`, sap açısı için `splay` değişkenleri var.

STL çıkarmak için (`sol_sap` ve `sol_kapak` dosyada zaten aynalanmış, ayrıca aynalama):
`openscad -D 'part="cerceve"' -o cerceve.stl gozluk.scad`
