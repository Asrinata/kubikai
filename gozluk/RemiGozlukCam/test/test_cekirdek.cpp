// Masaüstü birim testleri: remi_cekirdek.h (ADPCM, CRC-32, parçalama/birleştirme, komut, pil, sigma-delta)
// Çalıştır: gozluk/RemiGozlukCam/test/calistir.sh
#include "../remi_cekirdek.h"
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>

using namespace remi;

static int basarisiz = 0, toplam = 0;
#define KONTROL(kosul) do { toplam++; if (!(kosul)) { basarisiz++; \
  std::printf("  HATA %s:%d  %s\n", __FILE__, __LINE__, #kosul); } } while (0)

static uint32_t tohum = 12345;
static uint32_t rastgele() { tohum = tohum * 1664525u + 1013904223u; return tohum >> 8; }

// ---- başvuru: eski ESP32-C3 kodundaki ADPCM (git show fa83b60^:gozluk/RemiGozluk/RemiGozluk.ino) ----
#pragma GCC diagnostic ignored "-Wmisleading-indentation"   // eski kod olduğu gibi
namespace eski {
static int constrain(int x, int a, int b) { return x < a ? a : (x > b ? b : x); }
struct Adpcm { int tahmin = 0; int indeks = 0; };
uint8_t adpcmKodla(Adpcm &d, int16_t ornek) {
  int adim = ADIM[d.indeks], fark = ornek - d.tahmin; uint8_t kod = 0;
  if (fark < 0) { kod = 8; fark = -fark; }
  int degisim = adim >> 3;
  if (fark >= adim) { kod |= 4; fark -= adim; degisim += adim; } adim >>= 1;
  if (fark >= adim) { kod |= 2; fark -= adim; degisim += adim; } adim >>= 1;
  if (fark >= adim) { kod |= 1; degisim += adim; }
  d.tahmin += (kod & 8) ? -degisim : degisim;
  d.tahmin = constrain(d.tahmin, -32768, 32767);
  d.indeks = constrain(d.indeks + INDEKS[kod], 0, 88);
  return kod;
}
int16_t adpcmCoz(Adpcm &d, uint8_t kod) {
  int adim = ADIM[d.indeks], degisim = adim >> 3;
  if (kod & 4) degisim += adim; if (kod & 2) degisim += adim >> 1; if (kod & 1) degisim += adim >> 2;
  d.tahmin += (kod & 8) ? -degisim : degisim;
  d.tahmin = constrain(d.tahmin, -32768, 32767);
  d.indeks = constrain(d.indeks + INDEKS[kod], 0, 88);
  return d.tahmin;
}
}  // namespace eski

static uint32_t crcBitBit(const uint8_t *v, size_t n) {
  uint32_t c = 0xFFFFFFFFu;
  for (size_t i = 0; i < n; i++) { c ^= v[i]; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1))); }
  return ~c;
}

static void testCrc() {
  std::printf("CRC-32\n");
  const char *s = "123456789";
  KONTROL(crc32((const uint8_t *)s, 9) == 0xCBF43926u);           // standart kontrol değeri
  KONTROL(crc32(nullptr, 0) == 0);
  std::vector<uint8_t> v(70001); for (auto &b : v) b = (uint8_t)rastgele();
  KONTROL(crc32(v.data(), v.size()) == crcBitBit(v.data(), v.size()));
  uint32_t c = crc32Guncelle(0, v.data(), 1000);                   // parça parça = tek seferde
  c = crc32Guncelle(c, v.data() + 1000, v.size() - 1000);
  KONTROL(c == crc32(v.data(), v.size()));
}

static void testAdpcm() {
  std::printf("ADPCM\n");
  // 1) eski kodla bit bit aynı (rastgele + sinüs + uçlar)
  Adpcm y; eski::Adpcm e; bool ayni = true;
  for (int i = 0; i < 200000; i++) {
    int16_t x = (i % 3 == 0) ? (int16_t)(rastgele() & 0xFFFF)
              : (int16_t)(20000 * std::sin(i * 0.05) + ((i / 5000) % 2 ? 32767 : 0) * ((i % 97) == 0));
    uint8_t a = adpcmKodla(y, x), b = eski::adpcmKodla(e, x);
    if (a != b || y.tahmin != e.tahmin || y.indeks != e.indeks) ayni = false;
    int16_t ca = adpcmCoz(y, a), cb = eski::adpcmCoz(e, a);
    if (ca != cb) ayni = false;
  }
  KONTROL(ayni);

  // 2) paketler: 480 örnek → 244 bayt; kodlayıcı ile çözücü aynı yere varır; SNR yeterli
  const int N = 480, PAKET = 40;
  std::vector<int16_t> giris(N * PAKET), cikis;
  for (int i = 0; i < N * PAKET; i++)
    giris[i] = (int16_t)(8000 * std::sin(2 * M_PI * 440 * i / 16000.0) + 3000 * std::sin(2 * M_PI * 1700 * i / 16000.0));
  Adpcm d; std::vector<std::vector<uint8_t>> paketler;
  for (int p = 0; p < PAKET; p++) {
    std::vector<uint8_t> pk(SES_BASLIK + N / 2);
    int boy = sesPaketiKodla(d, &giris[p * N], N, (uint8_t)p, pk.data());
    KONTROL(boy == 244);
    KONTROL(pk[0] == (uint8_t)p);
    paketler.push_back(pk);
  }
  double sinyal = 0, gurultu = 0;
  int16_t pcm[N];
  for (int p = 0; p < PAKET; p++) {
    int n = sesPaketiCoz(paketler[p].data(), (int)paketler[p].size(), pcm);
    KONTROL(n == N);
    for (int i = 0; i < n; i++) { double a = giris[p * N + i], b = pcm[i]; sinyal += a * a; gurultu += (a - b) * (a - b); }
  }
  double snr = 10 * std::log10(sinyal / gurultu);
  std::printf("  SNR = %.1f dB\n", snr);
  KONTROL(snr > 20);

  // 3) bir paket kaybolsa da sonrakiler aynı çözülür (her paket kendi durumunu taşır)
  int16_t a[N], b[N];
  sesPaketiCoz(paketler[7].data(), 244, a);
  for (int p = 0; p < 7; p += 2) { int16_t t[N]; sesPaketiCoz(paketler[p].data(), 244, t); }   // 1,3,5 kayıp
  sesPaketiCoz(paketler[7].data(), 244, b);
  KONTROL(std::equal(a, a + N, b));

  // 4) yarım bayt sırası: önce düşük yarım (Android tarafıyla aynı)
  Adpcm k; int16_t iki[2] = {10000, -10000}; uint8_t pk[SES_BASLIK + 1];
  sesPaketiKodla(k, iki, 2, 0, pk);
  Adpcm k2; uint8_t ilk = adpcmKodla(k2, 10000), ikinci = adpcmKodla(k2, -10000);
  KONTROL(pk[4] == (uint8_t)(ilk | (ikinci << 4)));
  KONTROL(sesPaketiCoz(pk, 4, pcm) == 0);                          // başlıktan kısa: geçersiz
}

static void testParcalama() {
  std::printf("Parçalama / birleştirme\n");
  const int mtular[] = {23, 100, 185, 247, 517, 10, 9999};
  const size_t boylar[] = {1, 17, 241, 242, 243, 484, 485, 50000, 131071};
  for (int mtu : mtular) for (size_t boy : boylar) {
    std::vector<uint8_t> foto(boy); for (auto &x : foto) x = (uint8_t)rastgele();
    uint32_t crc = crc32(foto.data(), boy);
    size_t vb = parcaVeriBoyu(mtu);
    KONTROL(vb + PARCA_BASLIK + 3 <= (size_t)std::max(23, std::min(mtu, 517)));   // ATT yüküne sığar
    std::vector<uint8_t> hedef(boy), parca(PARCA_BASLIK + vb);
    Birlestirici bir; bir.basla(hedef.data(), hedef.size(), boy, crc);
    size_t adet = parcaSayisi(boy, vb), say = 0;
    for (uint32_t s = 0;; s++) {
      size_t n = parcaHazirla(foto.data(), boy, vb, s, parca.data());
      if (!n) break;
      KONTROL(bir.parcaEkle(parca.data(), n));
      say++;
    }
    KONTROL(say == adet);
    KONTROL(bir.tamam());
  }
  // eksik parça, yinelenen parça, bozuk veri yakalanır
  std::vector<uint8_t> foto(5000); for (auto &x : foto) x = (uint8_t)rastgele();
  uint32_t crc = crc32(foto.data(), foto.size());
  size_t vb = parcaVeriBoyu(247); std::vector<uint8_t> h(5000), p(PARCA_BASLIK + vb);
  { Birlestirici b; b.basla(h.data(), h.size(), foto.size(), crc);
    size_t n = parcaHazirla(foto.data(), foto.size(), vb, 0, p.data()); b.parcaEkle(p.data(), n);
    n = parcaHazirla(foto.data(), foto.size(), vb, 2, p.data());
    KONTROL(!b.parcaEkle(p.data(), n)); KONTROL(!b.tamam()); }
  { Birlestirici b; b.basla(h.data(), h.size(), foto.size(), crc);
    size_t n = parcaHazirla(foto.data(), foto.size(), vb, 0, p.data()); b.parcaEkle(p.data(), n);
    KONTROL(!b.parcaEkle(p.data(), n)); }
  { Birlestirici b; b.basla(h.data(), h.size(), foto.size(), crc);
    for (uint32_t s = 0;; s++) { size_t n = parcaHazirla(foto.data(), foto.size(), vb, s, p.data()); if (!n) break;
      if (s == 3) p[10] ^= 0x40; b.parcaEkle(p.data(), n); }
    KONTROL(b.alinan == foto.size()); KONTROL(!b.tamam()); }
  { Birlestirici b; b.basla(h.data(), 100, foto.size(), crc); KONTROL(b.bozuk); }
  KONTROL(parcaHazirla(foto.data(), foto.size(), vb, 9999, p.data()) == 0);
  KONTROL(parcaVeriBoyu(247) == 242);
  KONTROL(parcaVeriBoyu(23) == 18);
}

static void testKomut() {
  std::printf("FOTO komutu\n");
  FotoBoyut b = FOTO_SVGA;
  KONTROL(fotoKomutuCoz("FOTO", b) == FOTO_TAMAM && b == FOTO_VGA);
  KONTROL(fotoKomutuCoz("FOTO:QVGA", b) == FOTO_TAMAM && b == FOTO_QVGA);
  KONTROL(fotoKomutuCoz("FOTO:VGA", b) == FOTO_TAMAM && b == FOTO_VGA);
  KONTROL(fotoKomutuCoz("FOTO:SVGA", b) == FOTO_TAMAM && b == FOTO_SVGA);
  KONTROL(fotoKomutuCoz("FOTO:UXGA", b) == FOTO_GECERSIZ);
  KONTROL(fotoKomutuCoz("FOTO:", b) == FOTO_GECERSIZ);
  KONTROL(fotoKomutuCoz("FOTO:vga", b) == FOTO_GECERSIZ);
  KONTROL(fotoKomutuCoz("FOTODOKUN:2", b) == FOTO_DEGIL);
  KONTROL(fotoKomutuCoz("DURUM", b) == FOTO_DEGIL);
  KONTROL(fotoKomutuCoz("FOT", b) == FOTO_DEGIL);
}

static void testPil() {
  std::printf("Pil\n");
  KONTROL(pilMv(2308, 82, 100) == 4200);
  KONTROL(pilMv(0, 82, 100) == 0);
  KONTROL(pilYuzde(4200) == 100);
  KONTROL(pilYuzde(4150) == 100);
  KONTROL(pilYuzde(3300) == 0);
  KONTROL(pilYuzde(3725) == 50);
  KONTROL(pilYuzde(3000) == 0);
  KONTROL(pilYuzde(0) == -1);
  KONTROL(pilYuzde(5000) == -1);
  int a[5] = {2300, 2310, 4095, 2305, 0}; KONTROL(ortanca(a, 5) == 2305);   // uç değerler dışlanır
  int b[4] = {4, 1, 3, 2}; KONTROL(ortanca(b, 4) == 2);
  int c[1] = {7}; KONTROL(ortanca(c, 1) == 7);
  KONTROL(ortanca(c, 0) == 0);
}

static void testYogunluk() {
  std::printf("Sigma-delta yoğunluğu\n");
  // sabit girişte ortalama tam doğru (hata geri beslemesi kaymaz)
  const int16_t sabitler[] = {0, 1, 100, -100, 12345, -20000, 32767, -32768};
  for (int16_t s : sabitler) {
    int hata = 0; long top = 0; const int N = 65536;
    for (int i = 0; i < N; i++) top += yogunluga(s, hata);
    double ort = (double)top / N * 256;
    double hedef = std::min(std::max((double)s, -32768.0), 127.0 * 256);
    KONTROL(std::fabs(ort - hedef) < 1.0 || (s == 32767 && std::fabs(ort - 127 * 256) < 1.0));
  }
  int hata = 0; bool aralik = true;
  for (int i = 0; i < 100000; i++) { yogunluga((int16_t)(rastgele() & 0xFFFF), hata);
    if (hata < -256 || hata > 256) aralik = false; }
  KONTROL(aralik);
}

int main() {
  testCrc(); testAdpcm(); testParcalama(); testKomut(); testPil(); testYogunluk();
  std::printf("\n%d/%d kontrol geçti\n", toplam - basarisiz, toplam);
  return basarisiz ? 1 : 0;
}
