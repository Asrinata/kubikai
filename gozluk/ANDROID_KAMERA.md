# Remi Gözlük Android: kamera desteği

Dal: `claude/gozluk-android`. Protokol: `KAMERA_PLAN.md` bölüm 5.

## Ne yapıldı

| Parça | Dosya |
|---|---|
| BLE fotoğraf birleştirme (FOTO+ / parçalar / FOTO. / FOTO!, CRC32, eksik bulma) | `FotoBirlestirici.java` (Android'siz, birim testli) |
| 0005 aboneliği, istek, zaman aşımı, bir kez yeniden isteme, Remi'ye sorma | `GozlukServis.java` → "kamera" bölümü |
| Sesli komutlar ve Remi'ye giden istem | `GorselSoru.java` (birim testli) |
| Telefonda saklama ve galeri | `FotoGaleri.java` (uygulamanın kendi klasörü `files/gozluk_foto`, en fazla 60) |
| Deneme gözlüğünde telefonun arka kamerası | `TelefonKamera.java` (Camera2, ekransız tek çekim) |
| Ayarlar, KVKK notu, galeri | `GozlukAyar.java`, `assets/gozluk/index.html`, `ozellikler.js` (89, 91, 92 artık "yeni") |
| Testler | `app/src/test/.../FotoBirlestiriciTest.java` (11), `GorselSoruTest.java` (6) → `./gradlew testDebugUnitTest` |

### Akış

1. Sesli komut (`GorselSoru.tur`): "ne görüyorsun", "önümde ne var" → `gor`; "bunu oku", "ne yazıyor" → `oku`;
   "bu ne" → `bune`; "fotoğraf çek" → `cek`. Dokunuşla fotoğraf: Ayarlar → Dokunma hareketlerinde bir dokunuşa
   "Fotoğraf çek" atanır; telefon gözlüğe `FOTODOKUN:n` bildirir, gözlük o dokunuşta `FOTO:DOKUN` + `FOTO+` gönderir
   (telefon `FOTO` yazmaz, `gor` sayılır). `FOTODOKUN` bilmeyen eski firmware `DOKUN:n` gönderirse telefon kendisi `FOTO` ister.
2. Telefon `FOTO` / `FOTO:QVGA` / `FOTO:SVGA` yazar (Ayarlar → Kamera → Çözünürlük; VGA varsayılan ve düz `FOTO`).
3. Parçalar sıra numarasına göre birleşir, boyut ve CRC32 kontrol edilir. Eksik/bozuk/zaman aşımı → bir kez daha `FOTO`.
4. "Fotoğrafları telefonda sakla" açıksa kaydedilir.
5. Remi'ye sorulur (aşağıda), cevap seslendirilir, konuşma geçmişine "Fotoğraf: …" olarak yazılır, galeride fotoğrafın altında görünür.

### Firmware ile uyum (KAMERA_PLAN.md bölüm 5, firmware dalı `claude/gozluk-firmware`)

- `FOTODOKUN:<n>`: her bağlanışta (yalnız 0005 varsa) ve kamera anahtarı, dokunuş atamaları, özellik 78 ya da 91
  değişince gönderilir. n = kamera açık ve bir dokunuşa "Fotoğraf çek" atanmışsa o dokunuş sayısı, değilse 0.
- `FOTO:DOKUN`: sıradaki `FOTO+` dokunuştan sayılır ("ne görüyorsun"). Başlık 8 sn'de gelmezse telefon `FOTO` yazmaz,
  kullanıcıya söyler. CRC/eksik hatasında ise bir kez `FOTO` ister.
- `FOTO! <neden>`: her neden için Türkçe cümle (`FotoBirlestirici.hataCumlesi`). `KAMERA`, `CEKIM`, `ZAMAN`'da bir kez
  yeniden istenir; `PIL`, `ABONE`, `BOYUT`, `BELLEK`'te istenmez.
- Parça boyu sabit varsayılmaz (her MTU'da test edildi: 18/180/242/512 bayt ve tek fotoğrafta karışık boylar).
  Aynı sıra no aynı veriyle gelirse yok sayılır, farklı veriyle gelirse fotoğraf bozuk sayılır.
- CRC-32 `java.util.zip.CRC32` (IEEE/zlib); `crc32("123456789") = cbf43926` testte doğrulandı; 8 haneli küçük harf
  hex, baştaki sıfırlarla okunur.
- `KAYIT:BITTI|FOTO`: fotoğraf için kesilen yarım kayıt yazıya çevrilmez.

### Yeni kart (müzik + arama) satırları

Kaynak: KAMERA_PLAN.md bölüm 5 "Yeni kartla eklenenler", firmware README "BLE'ye eklenenler". Çözümleme `GozlukSatir.java`
(birim testli, `GozlukSatirTest`).

- `TAKILI:0|1`: durum satırında ve bildirimde "takılı" / "çıkarıldı". Çıkarınca o an okunan bildirim ya da cevap durur,
  yeni bildirim okunmaz. Ayarlar → Özellikler → "Çıkarınca sustur" (varsayılan açık) ile kapatılır. Kart bu satırı her
  bağlanışta gönderdiği için `yeni_kart` işareti de buradan konur.
- `KAYDIR:ILERI|<ses>` / `KAYDIR:GERI|<ses>`: ses gözlükte zaten değişti (firmware 10'ar adım, 0–100, kendi hafızasına
  yazar); telefon `SES:` **yazmaz**, yalnız değeri saklar, ayar kaydırıcısını günceller, durum satırında 2.5 sn "ses %n" gösterir.
- "Müzik ve arama için eşleştir" düğmesi (Gözlük sekmesi, yalnız yeni kart bağlıyken): gözlüğe `ESLES` yazar, telefonun
  Bluetooth ayarlarını açar, düğmede 2 dakikalık sayaç görünür.
- `FOTO! ARAMA`: "görüşme sürerken fotoğraf çekilemiyor"; yeniden istenmez. `KAYIT:BITTI|ARAMA` ve `KAYIT:BITTI|HATA`:
  yarım kayıt yazıya çevrilmez, Türkçe açıklama söylenir (ARAMA'da otomatik deneme yok).
- `KAPANIYOR:PIL`: süren okuma, kayıt ve fotoğraf sessizce biter; durum satırı ve bildirimde "Gözlüğün pili bitti, kapandı. Şarj edip dokununca açılır." yazısı bağlantı kopunca da kalır, yeniden bağlanınca kalkar. "Unuttun mu" uyarısı çıkmaz, yeniden bağlanma aralığı 60 sn'ye kadar uzar.
- `BELLEK` / `PED` (ölçüm komutları) uygulamada kullanılmıyor; gelen cevapları yok sayılıyor.

**Denenmedi:** gerçek yeni kart yok; yalnız derleme, birim testleri ve sayfanın sahte köprüyle tarayıcıda açılışı denendi.

### Eski (kamerasız) gözlük

0005 karakteristiği yoksa `kameraVar = false`: Ayarlar'daki Kamera bölümü, galeri ve "Fotoğraf çek" eylemi gizlenir,
özellik listesinde 89/91/92 "Kameralı gözlük (v2) gerekir" görünür. "Ne görüyorsun" gibi sözler önceki gibi yazı olarak
Remi'ye gider. Başka hiçbir eski akış değişmedi.

### Ayarlar ve gizlilik

- Kamera **varsayılan kapalı**. İlk açılışta tam ekran not: neden, ne zaman, nereye gider, telefonda ne kalır, çevrendekiler.
  KVKK aydınlatma metnine "Kamera" maddesi eklendi.
- Fotoğrafları telefonda sakla: varsayılan kapalı. Kapatınca "telefondaki fotoğraflar da silinsin mi?" diye sorar.
- Galeri: Gözlük sekmesi → Fotoğraflar (son 30 küçük resim; dokununca büyük resim, soru, Remi'nin cevabı, Sil).
- Sunucuya gönderilen sohbet ve fotoğraf, cevap gelince siliniyor (`DELETE /api/conversations/{id}`, olmazsa ek).

### Deneme gözlüğü (yönetici, telefonu sallama)

Kamera istekleri telefonun arka kamerasına gider (`TelefonKamera`). Kamera açılınca kamera izni istenir; ekrandaki
sap kumandasına "Kamera: ne görüyorsun?" düğmesi gelir. Uygulama ön plandayken çalışır (servis `camera` türünde ön plan
servisi değil; deneme gözlüğü zaten uygulama açıkken kullanılır).

## Remi API: resim desteği (koddan bulunan)

- Gözlüğün kullandığı **`POST /api/kubit/sor`** (Kübit anahtarıyla) yalnız `{"soru": "…"}` alır; resim alanı yok
  (`GozlukServis.remiyeSor`, `KubitServis`). **Görsel soru için kullanılamaz.**
- Remi web uygulaması (`app.js`) resim gönderebiliyor: `POST /api/attachments?name=…` (gövde ham dosya,
  `application/octet-stream`, en fazla 5 MB) → `{id}`; sonra `POST /api/chat` içinde `attachment_ids`; sonuç
  `GET /api/jobs/{job_id}` → `state: done`, `result.text`. Yüklemede web arayüzü "Fotoğraf inceleniyor…" yazıyor.
- Android bu yolu **oturum anahtarıyla** (Remi hesabına giriş, `Authorization: Bearer`) kullanıyor:
  `/api/attachments` → `/api/chat` (`message`, `attachment_ids`, `conversation_id: null`, `mode: "chat"`,
  `language: "tr"`, `past_chats: false`, `tool: ""`) → `/api/jobs/{id}` yoklama (1.2 sn, en fazla 3 dk) → sohbeti sil.
  Giriş yapılmamışsa gözlük "Remi hesabına giriş yap" der. Kübit anahtarı tek başına yetmez.

Sunucu kodu bu depoda yok; aşağıdakiler **doğrulanmadı**, sunucu tarafında bakılması gerekenler:

1. `/api/attachments` Bearer oturumla JPEG kabul ediyor mu (web istemcisi de Bearer gönderiyor, büyük ihtimalle evet).
2. **Resim, soruyla birlikte görüntü destekli modele gidiyor mu, yoksa yüklemede tek seferlik genel bir açıklamaya mı
   çevriliyor?** Web istemcisindeki "Fotoğraf inceleniyor…" ve README'deki "ekran görüntüsü açıklamaları sohbet mesajı
   olarak" ifadesi ikincisini düşündürüyor. Öyleyse "bunu oku" için açıklama yazının tamamını içermeli (OCR metni de
   eklenmeli) ya da chat aşamasında resim, mesajla birlikte modele verilmeli.
3. `/api/chat` `model_id`, `effort`, `quality` gibi alanlar olmadan varsayılanlarla çalışıyor mu (Android göndermiyor).
   Varsayılan model görüntü desteklemiyorsa, görüntü destekli modelin `model_id`'si Android'e bildirilmeli.
4. `DELETE /api/conversations/{id}` sohbetin eklerini (fotoğrafı) da siliyor mu. Silmiyorsa KVKK notu güncellenmeli
   ya da ek ayrıca silinmeli.
5. **Önerilen temiz çözüm:** Kübit anahtarıyla çalışan ayrı bir uç:
   `POST /api/kubit/gor` (gövde: `{"soru": "…", "resim": "<base64 jpeg>"}` ya da multipart) → `{"id"}`; sonuç aynı
   `GET /api/kubit/sor/{id}` ile. Resim saklanmadan doğrudan görüntü destekli modele verilsin, sohbet kaydı açılmasın.
   Bu gelirse Android'de yalnız `GozlukServis.gorselSor` değişir; hesap girişi şartı da kalkar.

Hata durumunda gözlüğün söylediği: 401 → yeniden giriş yap; 413 → çözünürlüğü düşür; 404/405 → sunucu güncellenmeli.

## Denenmedi

Gerçek kameralı gözlük ve gerçek sunucuyla uçtan uca deneme yapılmadı (bu ortamda cihaz yok). Derleme, birim testleri ve
ayar sayfasının tarayıcıda sahte köprüyle açılışı denendi.
