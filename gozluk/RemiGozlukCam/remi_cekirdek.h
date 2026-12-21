// =====================================================================================
//  remi_cekirdek.h — donanımdan bağımsız saf mantık (ESP32'de ve masaüstünde aynı kod)
//
//  IMA-ADPCM ses paketleri · CRC-32 · fotoğraf parçalama/birleştirme · FOTO komutu · pil yüzdesi ·
//  16 bit PCM → 8 bit sigma-delta yoğunluğu. Arduino'ya bağımlı değildir: masaüstü testi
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
// adcMv: GPIO12'de (ADC2_CH5) ölçülen gerilim. ust/alt: bölücü dirençleri (kΩ). Döner: pil mV.
inline int pilMv(int adcMv, int ustK, int altK) { return (int)((long)adcMv * (ustK + altK) / altK); }
// Eski gözlükle aynı eğri: 3300 mV = %0, 4150 mV = %100. Makul aralık dışı (bölücü yok/bozuk) → -1.
inline int pilYuzde(int mv) {
  if (mv < 2800 || mv > 4600) return -1;
  return sinirla((mv - 3300) * 100 / (4150 - 3300), 0, 100);
}

// Ortanca (n ≤ 32): tek tük bozuk ADC okumasını (ör. radyo yayını anında) ortalamadan dışlar. Diziyi sıralar.
inline int ortanca(int *a, int n) {
  if (n <= 0) return 0;
  for (int i = 1; i < n; i++) { int x = a[i], j = i - 1; while (j >= 0 && a[j] > x) { a[j + 1] = a[j]; j--; } a[j + 1] = x; }
  return (n & 1) ? a[n / 2] : (a[n / 2 - 1] + a[n / 2]) / 2;
}

// ---------------- ses çıkışı: 16 bit → 8 bit sigma-delta yoğunluğu ----------------
// Birinci derece hata geri beslemesi: yuvarlama hatası bir sonraki örneğe eklenir, nicemleme gürültüsü
// düşük frekanslardan (konuşmanın ağırlığı) yukarı itilir; ortalama doğru kalır.
inline int8_t yogunluga(int16_t s, int &hata) {
  int x = (int)s + hata;                         // 16 bit ölçek
  int d = (x + (x >= 0 ? 128 : -128)) / 256;     // en yakın 8 bit
  d = sinirla(d, -128, 127);
  hata = sinirla(x - d * 256, -256, 256);
  return (int8_t)d;
}

}  // namespace remi
