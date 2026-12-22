// =====================================================================================
//  remi_cekirdek.h — donanımdan bağımsız saf mantık (ESP32'de ve masaüstünde aynı kod)
//
//  IMA-ADPCM ses paketleri · CRC-32 · fotoğraf parçalama/birleştirme · FOTO komutu · pil yüzdesi ·
//  mikrofon süzgeci · PCM halkası · dokunma, kaydırma ve takma algılama. Arduino'ya bağımlı değildir: masaüstü testi
//  `test/test_cekirdek.cpp` bu dosyayı doğrudan içerir.
// =====================================================================================
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

namespace remi {

inline int sinirla(int x, int alt, int ust) { return x < alt ? alt : (x > ust ? ust : x); }

// ---------------- IMA ADPCM (eski gözlükle bit bit aynı) ----------------
static const int16_t ADIM[89] = {7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,
  130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,
  1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,
  16818,18500,20350,22385,24623,27086,29794,32767};
static const int8_t INDEKS[16] = {-1,-1,-1,-1,2,4,6,8,-1,-1,-1,-1,2,4,6,8};

struct Adpcm { int tahmin = 0; int indeks = 0; };

inline uint8_t adpcmKodla(Adpcm &d, int16_t ornek) {
  int adim = ADIM[d.indeks], fark = ornek - d.tahmin; uint8_t kod = 0;
  if (fark < 0) { kod = 8; fark = -fark; }
  int degisim = adim >> 3;
  if (fark >= adim) { kod |= 4; fark -= adim; degisim += adim; }
  adim >>= 1;
  if (fark >= adim) { kod |= 2; fark -= adim; degisim += adim; }
  adim >>= 1;
  if (fark >= adim) { kod |= 1; degisim += adim; }
  d.tahmin += (kod & 8) ? -degisim : degisim;
  d.tahmin = sinirla(d.tahmin, -32768, 32767);
  d.indeks = sinirla(d.indeks + INDEKS[kod], 0, 88);
  return kod;
}

inline int16_t adpcmCoz(Adpcm &d, uint8_t kod) {
  int adim = ADIM[d.indeks], degisim = adim >> 3;
  if (kod & 4) degisim += adim;
  if (kod & 2) degisim += adim >> 1;
  if (kod & 1) degisim += adim >> 2;
  d.tahmin += (kod & 8) ? -degisim : degisim;
  d.tahmin = sinirla(d.tahmin, -32768, 32767);
  d.indeks = sinirla(d.indeks + INDEKS[kod], 0, 88);
  return (int16_t)d.tahmin;
}

// Ses paketi: [sıra][tahmin düşük][tahmin yüksek][indeks] + n/2 bayt (önce düşük yarım bayt).
// Her paket kendi başlangıç durumunu taşır; paket kaybı sonrakileri bozmaz.
const int SES_BASLIK = 4;

inline int sesPaketiKodla(Adpcm &d, const int16_t *pcm, int n, uint8_t sira, uint8_t *paket) {
  n &= ~1;
  paket[0] = sira;
  paket[1] = (uint8_t)(d.tahmin & 0xFF);
  paket[2] = (uint8_t)((d.tahmin >> 8) & 0xFF);
  paket[3] = (uint8_t)d.indeks;
  for (int i = 0; i < n; i++) {
    uint8_t k = adpcmKodla(d, pcm[i]);
    if (i & 1) paket[SES_BASLIK + i / 2] |= (uint8_t)(k << 4); else paket[SES_BASLIK + i / 2] = k;
  }
  return SES_BASLIK + n / 2;
}

// pcm en az 2*(boy-4) örnek tutmalı. Döner: örnek sayısı (geçersiz paket için 0).
inline int sesPaketiCoz(const uint8_t *p, int boy, int16_t *pcm) {
  if (boy <= SES_BASLIK) return 0;
  Adpcm d; d.tahmin = (int16_t)(p[1] | (p[2] << 8)); d.indeks = sinirla(p[3], 0, 88);
  int n = 0;
  for (int i = SES_BASLIK; i < boy; i++) {
    pcm[n++] = adpcmCoz(d, p[i] & 0x0F);
    pcm[n++] = adpcmCoz(d, p[i] >> 4);
  }
  return n;
}

// ---------------- CRC-32 (IEEE 802.3 / zlib / java.util.zip.CRC32) ----------------
// Yarım bayt tablosuyla: 64 bayt tablo, ESP32'de 80 MHz'te ~100 KB için birkaç on ms.
inline uint32_t crc32Guncelle(uint32_t crc, const uint8_t *veri, size_t n) {
  static const uint32_t T[16] = {
    0x00000000, 0x1DB71064, 0x3B6E20C8, 0x26D930AC, 0x76DC4190, 0x6B6B51F4, 0x4DB26158, 0x5005713C,
    0xEDB88320, 0xF00F9344, 0xD6D6A3E8, 0xCB61B38C, 0x9B64C2B0, 0x86D3D2D4, 0xA00AE278, 0xBDBDF21C};
  crc = ~crc;
  for (size_t i = 0; i < n; i++) {
    crc ^= veri[i];
    crc = (crc >> 4) ^ T[crc & 0x0F];
    crc = (crc >> 4) ^ T[crc & 0x0F];
  }
  return ~crc;
}
inline uint32_t crc32(const uint8_t *veri, size_t n) { return crc32Guncelle(0, veri, n); }

// ---------------- fotoğraf parçalama (gözlük) / birleştirme (telefon, test) ----------------
// Parça: [sıra düşük][sıra yüksek] + veri. Veri boyu = MTU − 5 (3 ATT başlığı + 2 sıra baytı).
const int PARCA_BASLIK = 2;
const int MTU_EN_AZ = 23, MTU_EN_COK = 517;

inline size_t parcaVeriBoyu(int mtu) {
  return (size_t)(sinirla(mtu, MTU_EN_AZ, MTU_EN_COK) - 3 - PARCA_BASLIK);
}
inline size_t parcaSayisi(size_t toplam, size_t veriBoyu) { return (toplam + veriBoyu - 1) / veriBoyu; }

// sira'ncı parçayı cikti'ya yazar (cikti en az PARCA_BASLIK + veriBoyu bayt). Döner: parça boyu, yoksa 0.
inline size_t parcaHazirla(const uint8_t *veri, size_t toplam, size_t veriBoyu, uint32_t sira, uint8_t *cikti) {
  size_t bas = (size_t)sira * veriBoyu;
  if (veriBoyu == 0 || sira > 0xFFFF || bas >= toplam) return 0;
  size_t n = toplam - bas < veriBoyu ? toplam - bas : veriBoyu;
  cikti[0] = (uint8_t)(sira & 0xFF);
  cikti[1] = (uint8_t)(sira >> 8);
  memcpy(cikti + PARCA_BASLIK, veri + bas, n);
  return PARCA_BASLIK + n;
}

// Telefon tarafının yapacağı işin başvuru uygulaması (Android oturumu için örnek, testte kullanılır).
struct Birlestirici {
  uint8_t *tampon = nullptr; size_t kapasite = 0, beklenen = 0, alinan = 0;
  uint32_t beklenenCrc = 0; uint16_t sonrakiSira = 0; bool bozuk = false;

  void basla(uint8_t *t, size_t kap, size_t bayt, uint32_t crc) {
    tampon = t; kapasite = kap; beklenen = bayt; beklenenCrc = crc; alinan = 0; sonrakiSira = 0;
    bozuk = bayt > kap;
  }
  // false: sıra atladı/yinelendi ya da taştı (fotoğraf atılmalı).
  bool parcaEkle(const uint8_t *p, size_t boy) {
    if (bozuk || boy < (size_t)PARCA_BASLIK) { bozuk = true; return false; }
    uint16_t sira = (uint16_t)(p[0] | (p[1] << 8));
    size_t n = boy - PARCA_BASLIK;
    if (sira != sonrakiSira || alinan + n > beklenen) { bozuk = true; return false; }
    memcpy(tampon + alinan, p + PARCA_BASLIK, n);
    alinan += n; sonrakiSira++;
    return true;
  }
  bool tamam() const { return !bozuk && alinan == beklenen && crc32(tampon, alinan) == beklenenCrc; }
};

// ---------------- FOTO komutu ----------------
enum FotoBoyut { FOTO_QVGA, FOTO_VGA, FOTO_SVGA };
enum FotoKomut { FOTO_DEGIL, FOTO_TAMAM, FOTO_GECERSIZ };

// "FOTO" → VGA (varsayılan) · "FOTO:QVGA|VGA|SVGA" · başka bir "FOTO:..." → FOTO_GECERSIZ.
// "FOTODOKUN:..." FOTO komutu değildir (ayrı ayar komutu).
inline FotoKomut fotoKomutuCoz(const char *s, FotoBoyut &boyut) {
  if (strncmp(s, "FOTO", 4) != 0) return FOTO_DEGIL;
  if (s[4] == 0) { boyut = FOTO_VGA; return FOTO_TAMAM; }
  if (s[4] != ':') return FOTO_DEGIL;
  const char *b = s + 5;
  if (strcmp(b, "QVGA") == 0) { boyut = FOTO_QVGA; return FOTO_TAMAM; }
  if (strcmp(b, "VGA") == 0) { boyut = FOTO_VGA; return FOTO_TAMAM; }
  if (strcmp(b, "SVGA") == 0) { boyut = FOTO_SVGA; return FOTO_TAMAM; }
  return FOTO_GECERSIZ;
}

// ---------------- pil ----------------
// adcMv: GPIO35'te (ADC1_CH7) ölçülen gerilim. ust/alt: bölücü dirençleri (kΩ). Döner: pil mV.
inline int pilMv(int adcMv, int ustK, int altK) { return (int)((long)adcMv * (ustK + altK) / altK); }
// Eski gözlükle aynı eğri: 3300 mV = %0, 4150 mV = %100. Makul aralık dışı (bölücü yok/bozuk) → -1.
inline int pilYuzde(int mv) {
  if (mv < 2800 || mv > 4600) return -1;              // pilGecerli ile aynı aralık
  return sinirla((mv - 3300) * 100 / (4150 - 3300), 0, 100);
}

// ---- pil eşikleri (mV, kamera ve ses kapalıyken). TEK YER: ilk kartta ölçülüp ayarlanacak ----
// 3600'ün altında ses ile kamera birlikte çalışmamalı: bu yazılımda zaten hiçbir gerilimde birlikte çalışmazlar.
const int PIL_FOTO = 3500;                            // altında fotoğraf yok (FOTO! PIL)
const int PIL_KAPAN = 3400;                           // art arda PIL_KAPAN_N ölçüm altındaysa derin uyku
const int PIL_AC = 3600;                              // düşük pilden kapandıysa bunun ÜSTÜNE çıkmadan açılmaz
const int PIL_KAPAN_N = 3;
const int PIL_SES_PAYI = 50, PIL_KAMERA_PAYI = 150;   // yük altında ölçülürse beklenen gerilim düşüşü

// Okuma yok (0) ya da makul aralık dışı: kablo kopuk, ölçüm hatası. Böyle bir okumayla hiçbir karar verilmez.
inline bool pilGecerli(int mv) { return mv >= 2800 && mv <= 4600; }
inline bool pilFotoOlur(int mv) { return !pilGecerli(mv) || mv >= PIL_FOTO; }
// Açılışta: dusuktenKapandi = son kapanma düşük pildendi.
inline bool pilAcilabilir(int mv, bool dusuktenKapandi) {
  return !pilGecerli(mv) || (dusuktenKapandi ? mv > PIL_AC : mv >= PIL_KAPAN);
}
struct PilNobeti {
  int dusuk = 0;
  bool guncelle(int mv) {                             // true: kapan
    dusuk = pilGecerli(mv) && mv < PIL_KAPAN ? dusuk + 1 : 0;   // geçersiz okuma da diziyi bozar
    return dusuk >= PIL_KAPAN_N;
  }
};

// Ortanca (n ≤ 32): tek tük bozuk ADC okumasını (ör. radyo yayını anında) ortalamadan dışlar. Diziyi sıralar.
inline int ortanca(int *a, int n) {
  if (n <= 0) return 0;
  for (int i = 1; i < n; i++) { int x = a[i], j = i - 1; while (j >= 0 && a[j] > x) { a[j + 1] = a[j]; j--; } a[j + 1] = x; }
  return (n & 1) ? a[n / 2] : (a[n / 2 - 1] + a[n / 2]) / 2;
}

// ---------------- mikrofon: 32 bit I2S yuvası → 16 bit ----------------
// Üst 24 bit geçerli. DC kaydırmayı süzer, 2^kazanc ile çarpar, taşmayı keser.
struct MikSuzgec {
  float dc = 0; bool ilk = true;
  int16_t isle(int32_t ham, int kazanc) {
    float x = (float)(ham >> 8);
    if (ilk) { dc = x; ilk = false; }                 // ilk örnekte otur: kayıt başında "pıt" olmasın
    dc += (x - dc) * 0.002f;
    float o = (x - dc) * (float)(1 << kazanc) / 256.0f;
    return (int16_t)(o < -32768.0f ? -32768 : o > 32767.0f ? 32767 : (int)o);
  }
};

// ---------------- 16 bit mono PCM halkası (tek yazan, tek okuyan; kilitsiz) ----------------
// Müzik ve arama sesi Bluetooth görevinden ses görevine (ve tersine) buradan geçer. Kapasite 2'nin kuvveti olmalı.
struct PcmHalka {
  int16_t *tampon = nullptr; uint32_t kapasite = 0, yazS = 0, okuS = 0;   // sayaçlar serbest akar
  void kur(int16_t *t, uint32_t kap) { tampon = t; kapasite = kap; yazS = okuS = 0; }
  uint32_t dolu() const { return __atomic_load_n(&yazS, __ATOMIC_ACQUIRE) - __atomic_load_n(&okuS, __ATOMIC_ACQUIRE); }
  uint32_t bos() const { return kapasite - dolu(); }
  // Hepsi sığmıyorsa hiç yazmaz (paket bölünmesin). kanal=2 → sol+sağ ortalaması mono olur.
  bool yaz(const int16_t *pcm, uint32_t n, int kanal = 1) {
    if (!tampon || bos() < n) return false;
    uint32_t y = yazS;
    for (uint32_t i = 0; i < n; i++)
      tampon[(y + i) & (kapasite - 1)] = kanal == 2 ? (int16_t)(((int)pcm[2 * i] + pcm[2 * i + 1]) / 2) : pcm[i];
    __atomic_store_n(&yazS, y + n, __ATOMIC_RELEASE);
    return true;
  }
  uint32_t oku(int16_t *pcm, uint32_t n) {
    uint32_t d = dolu(), o = okuS; if (n > d) n = d;
    for (uint32_t i = 0; i < n; i++) pcm[i] = tampon[(o + i) & (kapasite - 1)];
    __atomic_store_n(&okuS, o + n, __ATOMIC_RELEASE);
    return n;
  }
  void bosalt() { __atomic_store_n(&okuS, __atomic_load_n(&yazS, __ATOMIC_ACQUIRE), __ATOMIC_RELEASE); }   // yalnız okuyan taraf
};

// Telefonun saatiyle bizim saatimiz birebir aynı değildir; halka yavaşça dolar ya da boşalır.
// Her blokta okunacak örnek farkı: halka çok doluysa +1 (bir örnek at), çok boşsa −1 (bir örnek yinele).
inline int kaymaDuzelt(uint32_t dolu, uint32_t hedef) {
  if (dolu > hedef + hedef / 2) return 1;
  if (dolu < hedef / 2) return -1;
  return 0;
}

// ---------------- kaydırma hangi sesi değiştirir ----------------
enum SesHedef { SES_REMI, SES_MUZIK, SES_ARAMA };
inline SesHedef sesHedefi(bool aramada, bool muzikAkiyor, bool remiMesgul) {
  return aramada ? SES_ARAMA : (muzikAkiyor && !remiMesgul) ? SES_MUZIK : SES_REMI;
}
// Remi sesini 10'luk adımla değiştirir. true: değer gerçekten değişti (KAYDIR satırı yalnız o zaman gider).
inline bool remiSesAdim(int &ses, int yon) {
  int yeni = sinirla(ses + yon * 10, 0, 100);
  bool degisti = yeni != ses; ses = yeni;
  return degisti;
}

// ---------------- kapasitif dokunma (ESP32 dokunma V1: dokununca sayı DÜŞER) ----------------
const float DOKUN_AC = 0.08f, DOKUN_KAPA = 0.05f;     // tabana göre düşüş oranı (histerezis). Kasada ölçülüp ayarlanacak
const uint32_t PED_TAKILI_KALDI_MS = 30000;           // bundan uzun "dokunma" = nem/ter: taban yeniden alınır

struct Ped {
  float taban = 0; bool dokun = false; int aday = 0; uint32_t basladi = 0;
  bool kalici = false;                                // takma pad'i: saatlerce dokunuk kalabilir, taban yeniden alınmaz
  int onayN = 2;                                      // durum değişimi için art arda örnek sayısı

  bool guncelle(int ham, uint32_t ms) {
    float x = (float)ham;
    if (taban <= 0) { taban = x; return dokun; }
    float dusus = (taban - x) / taban;
    bool yeni = dokun ? dusus > DOKUN_KAPA : dusus > DOKUN_AC;
    if (yeni != dokun) { if (++aday >= onayN) { dokun = yeni; aday = 0; basladi = ms; } }
    else aday = 0;
    if (x > taban) taban += (x - taban) / 8;          // sayı yükseldiyse: önceki taban dokunurken alınmış, hızla düzelt
    else if (!dokun && aday == 0) taban += (x - taban) / 512;   // yavaş kayma (sıcaklık, nem)
    if (dokun && !kalici && ms - basladi > PED_TAKILI_KALDI_MS) { taban = x; dokun = false; aday = 0; }
    return dokun;
  }
};

// Üç pad'den hareket çıkarır. Pad sırası: 0 = ön, 1 = orta, 2 = arka. Her ~10 ms'de bir guncelle() çağrılır.
enum Hareket { H_YOK, H_BASILI, H_BIRAKTI, H_DOKUNUS, H_ILERI, H_GERI };   // H_DOKUNUS: sayi alanında 1..3
const uint32_t BASILI_MS = 350, COKLU_MS = 320, BOSLUK_MS = 50, KAYMA_FARK_MS = 25, KAYMA_EN_COK_MS = 900;

struct HareketAlgila {
  bool onceki[3] = {false, false, false}; bool gezdi[3] = {false, false, false};
  uint32_t degdi[3] = {0, 0, 0}, birakti[3] = {0, 0, 0};
  bool temas = false, basili = false, kaydi = false, yoksay = false;
  uint32_t sonTemas = 0, sonYeni = 0, sonBirakma = 0;
  int sayi = 0, dokunusSayisi = 0;

  bool bosta() const { return !temas && dokunusSayisi == 0; }

  Hareket guncelle(const bool ped[3], uint32_t ms) {
    bool herhangi = ped[0] || ped[1] || ped[2];
    if (yoksay) {                                     // uyandıran dokunuş: parmak kalkana kadar sayma
      if (herhangi) sonTemas = ms; else if (ms - sonTemas > BOSLUK_MS) yoksay = false;
      return H_YOK;
    }
    if (herhangi && !temas) { temas = true; basili = kaydi = false; for (int i = 0; i < 3; i++) gezdi[i] = onceki[i] = false; }
    if (temas) {
      for (int i = 0; i < 3; i++) {
        if (ped[i] && !onceki[i] && !gezdi[i]) { gezdi[i] = true; degdi[i] = ms; sonYeni = ms; }
        if (!ped[i] && onceki[i]) birakti[i] = ms;
        onceki[i] = ped[i];
      }
      if (herhangi) sonTemas = ms;
      if (!basili && !kaydi) {
        Hareket h = kayma3();
        if (h != H_YOK) { kaydi = true; dokunusSayisi = 0; return h; }
        if (herhangi && ms - sonYeni > BASILI_MS) { basili = true; dokunusSayisi = 0; return H_BASILI; }
      }
      if (!herhangi && ms - sonTemas > BOSLUK_MS) {   // parmak kalktı (pad'ler arası kısa boşluk sayılmaz)
        temas = false; sonBirakma = ms;
        if (basili) return H_BIRAKTI;
        if (!kaydi) {
          Hareket h = kayma2();
          if (h != H_YOK) { dokunusSayisi = 0; return h; }
          dokunusSayisi++;
        }
      }
    } else if (dokunusSayisi > 0 && ms - sonBirakma > COKLU_MS - BOSLUK_MS) {
      sayi = dokunusSayisi > 3 ? 3 : dokunusSayisi; dokunusSayisi = 0;
      return H_DOKUNUS;
    }
    return H_YOK;
  }

 private:
  // Üç pad sırayla: parmak kalkmadan karar verilir. Arka → ön = ileri.
  Hareket kayma3() const {
    if (!gezdi[0] || !gezdi[1] || !gezdi[2]) return H_YOK;
    if (sirali(degdi[2], degdi[1]) && sirali(degdi[1], degdi[0]) && degdi[0] - degdi[2] <= KAYMA_EN_COK_MS) return H_ILERI;
    if (sirali(degdi[0], degdi[1]) && sirali(degdi[1], degdi[2]) && degdi[2] - degdi[0] <= KAYMA_EN_COK_MS) return H_GERI;
    return H_YOK;
  }
  // Kısa kaydırma (komşu iki pad): değme ve bırakma aynı sırada olmalı; geniş parmakla tek dokunuştan böyle ayrılır.
  Hareket kayma2() const {
    for (int i = 0; i < 2; i++) {
      if (!gezdi[i] || !gezdi[i + 1] || gezdi[i == 0 ? 2 : 0]) continue;
      if (sirali(degdi[i + 1], degdi[i]) && sirali(birakti[i + 1], birakti[i])) return H_ILERI;
      if (sirali(degdi[i], degdi[i + 1]) && sirali(birakti[i], birakti[i + 1])) return H_GERI;
    }
    return H_YOK;
  }
  static bool sirali(uint32_t once, uint32_t sonra) { return (int32_t)(sonra - once) >= (int32_t)KAYMA_FARK_MS; }
};

}  // namespace remi
