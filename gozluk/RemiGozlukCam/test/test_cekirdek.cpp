// Masaüstü birim testleri: remi_cekirdek.h (ADPCM, CRC-32, parçalama/birleştirme, komut, pil, mikrofon, PCM halkası, dokunma)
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
  KONTROL(pilMv(2100, 100, 100) == 4200);
  KONTROL(pilMv(0, 100, 100) == 0);
  KONTROL(pilYuzde(4200) == 100);
  KONTROL(pilYuzde(4150) == 100);
  KONTROL(pilYuzde(PIL_KAPAN) == 0 && pilYuzde(PIL_KAPAN - 100) == 0);   // kapanma anında gösterge sıfırda
  KONTROL(pilYuzde((PIL_KAPAN + PIL_DOLU) / 2) == 50);
  KONTROL(pilYuzde(3000) == 0);
  KONTROL(pilYuzde(0) == -1);
  KONTROL(pilYuzde(5000) == -1);
  int a[5] = {2300, 2310, 4095, 2305, 0}; KONTROL(ortanca(a, 5) == 2305);   // uç değerler dışlanır
  int b[4] = {4, 1, 3, 2}; KONTROL(ortanca(b, 4) == 2);
  int c[1] = {7}; KONTROL(ortanca(c, 1) == 7);
  KONTROL(ortanca(c, 0) == 0);
}

static void testPilEsik() {
  std::printf("Pil eşikleri\n");
  KONTROL(pilFotoOlur(3500) && !pilFotoOlur(3499) && pilFotoOlur(4200));
  KONTROL(pilFotoOlur(0) && pilFotoOlur(5000));                    // ölçüm hatası fotoğrafı engellemez
  PilNobeti p;
  KONTROL(!p.guncelle(3399) && !p.guncelle(3399) && p.guncelle(3399));   // üç art arda düşük
  p = PilNobeti();
  for (int i = 0; i < 20; i++) KONTROL(!p.guncelle(i % 3 == 2 ? 3400 : 3300));   // araya iyi ölçüm girerse kapanmaz
  p = PilNobeti(); p.guncelle(3300); p.guncelle(3300);
  KONTROL(!p.guncelle(0) && !p.guncelle(3300) && !p.guncelle(3300) && p.guncelle(3300));   // hatalı okuma diziyi sıfırlar
  for (int bozuk : {0, -5, 1200, 2799, 4601, 9000}) {              // kopuk kablo asla kapatmaz, açılışı da engellemez
    PilNobeti q; for (int i = 0; i < 50; i++) KONTROL(!q.guncelle(bozuk));
    KONTROL(pilAcilabilir(bozuk, false) && pilAcilabilir(bozuk, true));
  }
  KONTROL(pilAcilabilir(3400, false) && !pilAcilabilir(3399, false));
  KONTROL(!pilAcilabilir(3500, true) && !pilAcilabilir(3600, true) && pilAcilabilir(3601, true));   // histerezis
  // aç-kapa döngüsü yok: kapanınca yükten kurtulan pil 100 mV toparlansa da açılmaz, şarjla bir kez açılır
  bool acik = true, bayrak = false; int kapanma = 0, acilma = 0; PilNobeti n;
  for (int i = 0; i < 1000; i++) {
    int bos = i < 500 ? 3550 - i / 2 : 3300 + (i - 500);
    if (acik) { if (n.guncelle(bos - 100)) { acik = false; bayrak = true; kapanma++; } }
    else if (pilAcilabilir(bos, bayrak)) { acik = true; bayrak = false; n = PilNobeti(); acilma++; }
  }
  KONTROL(kapanma == 1 && acilma == 1 && acik);
}

static void testMikrofon() {
  std::printf("Mikrofon süzgeci\n");
  MikSuzgec m; int enBuyuk = 0;
  for (int i = 0; i < 16000; i++) { int o = m.isle(200000 * 256, 2); enBuyuk = std::max(enBuyuk, std::abs(o)); }
  KONTROL(enBuyuk == 0);                                           // sabit DC baştan sona sıfır
  MikSuzgec k; int tepe = 0;
  for (int i = 0; i < 16000; i++) {
    int o = k.isle((int32_t)((100000 + 256 * 1000 * std::sin(2 * M_PI * 440 * i / 16000.0)) * 256), 2);
    if (i > 8000) tepe = std::max(tepe, std::abs(o));
  }
  KONTROL(std::abs(tepe - 4000) < 100);                            // 1000 birimlik sinüs × 4
  MikSuzgec t; t.isle(0, 4);
  KONTROL(t.isle(0x7FFFFF00, 4) == 32767); KONTROL(t.isle((int32_t)0x80000000, 4) == -32768);   // taşma kesilir
}

static void testHalka() {
  std::printf("PCM halkası\n");
  int16_t t[256], g[200], c[256]; PcmHalka h; h.kur(t, 256);
  KONTROL(h.dolu() == 0 && h.bos() == 256);
  h.yazS = h.okuS = 0xFFFFFF80u;                                   // sayaç taşmasında da doğru çalışmalı
  int16_t s = 0, b = 0; bool dogru = true;
  for (int tur = 0; tur < 2000; tur++) {
    uint32_t n = 1 + rastgele() % 200;
    int16_t geri = s;
    for (uint32_t i = 0; i < n; i++) g[i] = s++;
    uint32_t bos = h.bos(); bool yazildi = h.yaz(g, n);
    if (yazildi != (n <= bos)) dogru = false;
    if (!yazildi) s = geri;
    uint32_t m = h.oku(c, rastgele() % 256);
    for (uint32_t i = 0; i < m; i++) if (c[i] != b++) dogru = false;
  }
  KONTROL(dogru);
  h.bosalt(); KONTROL(h.dolu() == 0 && h.oku(c, 10) == 0);
  int16_t st[6] = {100, 200, -32768, -32768, 32767, 32767};
  KONTROL(h.yaz(st, 3, 2) && h.oku(c, 3) == 3 && c[0] == 150 && c[1] == -32768 && c[2] == 32767);   // stereo → mono
  PcmHalka bosH; KONTROL(!bosH.yaz(g, 1));                          // bellek ayrılamadıysa sessizce reddeder
  KONTROL(kaymaDuzelt(1000, 1000) == 0 && kaymaDuzelt(1600, 1000) == 1 && kaymaDuzelt(400, 1000) == -1);
}

static void testSesHedefi() {
  std::printf("Kaydırma sesi\n");
  KONTROL(sesHedefi(false, false, false) == SES_REMI);
  KONTROL(sesHedefi(false, true, false) == SES_MUZIK);
  KONTROL(sesHedefi(false, true, true) == SES_REMI);               // Remi konuşurken arkada müzik
  KONTROL(sesHedefi(true, true, true) == SES_ARAMA && sesHedefi(true, false, false) == SES_ARAMA);
  int s = 80;
  KONTROL(remiSesAdim(s, 1) && s == 90); KONTROL(remiSesAdim(s, 1) && s == 100);
  KONTROL(!remiSesAdim(s, 1) && s == 100);                         // sınırda değişmez: satır gitmez
  s = 5; KONTROL(remiSesAdim(s, -1) && s == 0); KONTROL(!remiSesAdim(s, -1) && s == 0);
}

// ---- dokunma benzetimi: her adım 10 ms ----
struct Sahne {
  Ped ped[3]; HareketAlgila h; uint32_t ms = 1000; std::vector<Hareket> olay; int sonSayi = 0;
  void sur(bool a, bool b, bool c, int sure) {
    const bool d[3] = {a, b, c};
    for (int i = 0; i < sure / 10; i++, ms += 10) {
      bool p[3]; for (int k = 0; k < 3; k++) p[k] = ped[k].guncelle((d[k] ? 800 : 1000) + (int)(rastgele() % 21) - 10, ms);
      Hareket x = h.guncelle(p, ms); if (x != H_YOK) { olay.push_back(x); if (x == H_DOKUNUS) sonSayi = h.sayi; }
    }
  }
  bool tek(Hareket x) { bool r = olay.size() == 1 && olay[0] == x; olay.clear(); return r; }
};

static void testDokunma() {
  std::printf("Dokunma, kaydırma, takma\n");
  for (int hiz = 40; hiz <= 200; hiz += 20) {                      // hızlı ve yavaş kaydırma, üst üste binen pad'lerle
    Sahne s; s.sur(0, 0, 0, 500); KONTROL(s.olay.empty());
    s.sur(0, 0, 1, hiz); s.sur(0, 1, 1, 30); s.sur(0, 1, 0, hiz); s.sur(1, 1, 0, 30); s.sur(1, 0, 0, hiz); s.sur(0, 0, 0, 600);
    KONTROL(s.tek(H_ILERI));
    s.sur(1, 0, 0, hiz); s.sur(0, 0, 0, 20); s.sur(0, 1, 0, hiz); s.sur(0, 0, 0, 20); s.sur(0, 0, 1, hiz); s.sur(0, 0, 0, 600);
    KONTROL(s.tek(H_GERI));                                        // pad'ler arasında kısa boşlukla
    s.sur(0, 1, 0, hiz); s.sur(1, 1, 0, 30); s.sur(1, 0, 0, hiz); s.sur(0, 0, 0, 600); KONTROL(s.tek(H_ILERI));   // iki pad
    s.sur(0, 1, 0, hiz); s.sur(0, 1, 1, 30); s.sur(0, 0, 1, hiz); s.sur(0, 0, 0, 600); KONTROL(s.tek(H_GERI));
  }
  for (int n = 1; n <= 4; n++) for (int pad = 0; pad < 3; pad++) { // 1-3 dokunuş, 4 dokunuş 3 sayılır
    Sahne s; s.sur(0, 0, 0, 300);
    for (int i = 0; i < n; i++) { s.sur(pad == 0, pad == 1, pad == 2, 100); s.sur(0, 0, 0, 150); }
    s.sur(0, 0, 0, 500);
    KONTROL(s.tek(H_DOKUNUS) && s.sonSayi == std::min(n, 3));
  }
  { Sahne s; s.sur(0, 0, 0, 300); s.sur(1, 1, 0, 120); s.sur(0, 0, 0, 600);          // geniş parmak: kaydırma değil
    KONTROL(s.tek(H_DOKUNUS) && s.sonSayi == 1);
    s.sur(1, 0, 0, 40); s.sur(1, 1, 0, 80); s.sur(1, 0, 0, 40); s.sur(0, 0, 0, 600);
    KONTROL(s.tek(H_DOKUNUS)); }
  { Sahne s; s.sur(0, 0, 0, 300); s.sur(0, 1, 0, 340); KONTROL(s.olay.empty()); s.sur(0, 1, 0, 60); KONTROL(s.tek(H_BASILI));
    s.sur(0, 1, 0, 20000); s.sur(1, 1, 1, 2000); KONTROL(s.olay.empty());            // 20 sn'lik konuşmada kopmaz
    s.sur(0, 0, 0, 200); KONTROL(s.tek(H_BIRAKTI)); s.sur(0, 0, 0, 1000); KONTROL(s.olay.empty()); }
  { Sahne s; s.h.yoksay = true; s.h.sonTemas = s.ms;                                 // uyandıran dokunuş
    for (auto &p : s.ped) p.taban = 1000;
    s.sur(0, 1, 0, 800); s.sur(0, 0, 0, 600); KONTROL(s.olay.empty());
    s.sur(0, 1, 0, 100); s.sur(0, 0, 0, 600); KONTROL(s.tek(H_DOKUNUS)); }
  { Ped p; uint32_t t = 0; bool d = false;                                           // su damlası: 30 sn sonra kendini toparlar
    for (int i = 0; i < 100; i++, t += 10) p.guncelle(1000, t);
    for (int i = 0; i < 2900; i++, t += 10) d = p.guncelle(850, t);
    KONTROL(d);
    for (int i = 0; i < 200; i++, t += 10) d = p.guncelle(850, t);
    KONTROL(!d);
    for (int i = 0; i < 100; i++, t += 10) d = p.guncelle(1000, t);
    KONTROL(!d && p.taban > 990); }
  { Ped p; uint32_t t = 0; bool d = false;                                           // sıcaklıkla yavaş kayma dokunma sayılmaz
    for (int i = 0; i < 60000; i++, t += 10) if (p.guncelle(1000 - i / 200, t)) d = true;
    KONTROL(!d); }
  { Ped p; p.kalici = true; p.onayN = 100; uint32_t t = 0; bool d = false;           // takma pad'i
    for (int i = 0; i < 200; i++, t += 10) p.guncelle(1000, t);
    for (int i = 0; i < 50; i++, t += 10) d = p.guncelle(700, t);
    KONTROL(!d);                                                                     // kısa temas: takılı değil
    for (int i = 0; i < 3600 * 100; i++, t += 10) d = p.guncelle(700, t);
    KONTROL(d);                                                                      // 1 saat takılı kalır
    for (int i = 0; i < 150; i++, t += 10) d = p.guncelle(1000, t);
    KONTROL(!d); }
  { Ped p; p.kalici = true; uint32_t t = 0; bool d = true;                           // takılıyken açıldı: çıkarınca taban düzelir
    for (int i = 0; i < 200; i++, t += 10) p.guncelle(700, t);
    for (int i = 0; i < 100; i++, t += 10) d = p.guncelle(1000, t);
    KONTROL(!d);
    for (int i = 0; i < 10; i++, t += 10) d = p.guncelle(700, t);
    KONTROL(d); }
}

int main() {
  testCrc(); testAdpcm(); testParcalama(); testKomut(); testPil(); testPilEsik(); testMikrofon(); testHalka(); testSesHedefi(); testDokunma();
  std::printf("\n%d/%d kontrol geçti\n", toplam - basarisiz, toplam);
  return basarisiz ? 1 : 0;
}
