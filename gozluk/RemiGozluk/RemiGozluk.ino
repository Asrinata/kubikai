// =====================================================================================
//  Remi Gözlük — ekransız akıllı gözlük yazılımı (ESP32-C3 Super Mini)
//
//  Donanım:  INMP441 mikrofon (I2S)  ·  PAM8302 amfi + 8Ω hoparlör (I2S PDM çıkışı + 1kΩ/22nF süzgeç)
//            TTP223 dokunmatik  ·  3.7V LiPo + TP4056  ·  (isteğe bağlı) pil ölçümü için 2×100kΩ bölücü
//
//  Telefonla tek bağlantı: Bluetooth LE (Wi-Fi/hotspot gerekmez). Ses 16 kHz, IMA-ADPCM (4 bit) olarak
//  ~8 KB/sn gider/gelir. Her ses paketi kendi ADPCM durumunu taşır: bir paket kaybolsa da ses kaymaz.
//  Protokolün diğer ucu: android/app/src/main/java/com/asrin/kubik/GozlukServis.java
//
//  Dokunma:  basılı tut = konuş (bırakınca Remi'ye gider)   ·  1 dokunuş / 2 dokunuş / 3 dokunuş = telefona
//            bildirilir, ne yapacağını uygulamadan seçersin (varsayılan: sustur·tekrar / müzik / saat+pil).
//
//  Derleme: Arduino IDE · Kart "ESP32C3 Dev Module" · USB CDC On Boot: Enabled · Kütüphane: NimBLE-Arduino 2.x
//           (Arduino ESP32 çekirdeği 3.x gerekir: ESP_I2S kütüphanesi onunla gelir.)
// =====================================================================================
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <ESP_I2S.h>
#include <Preferences.h>
#include "esp_sleep.h"

#define SURUM "g1"

// ---------------- pinler (Super Mini) ----------------
const int MIK_SCK = 6, MIK_WS = 5, MIK_SD = 4;     // INMP441 (L/R -> GND: sol kanal)
const int HOP_PDM = 7, HOP_CLK = 10;               // PDM çıkışı -> 1kΩ -> (22nF GND'ye) -> PAM8302 A+ ; CLK boşta kalır
const int AMFI_SD = 21;                            // PAM8302 SD (isteğe bağlı: bağlı değilse amfi hep açık)
const int DOKUN = 3;                               // TTP223 OUT (uykudan uyandırır)
const int PIL = 1;                                 // pil+ -> 100k -> GPIO1 -> 100k -> GND (isteğe bağlı)
const int LED = 8;                                 // kart üstü LED (ters mantık)

// ---------------- Bluetooth ----------------
#define SERVIS_UUID  "5e3a0001-7265-6d69-2d67-6f7a6c756b00"
#define KONTROL_UUID "5e3a0002-7265-6d69-2d67-6f7a6c756b00"   // metin satırları (iki yön)
#define SES_UP_UUID  "5e3a0003-7265-6d69-2d67-6f7a6c756b00"   // mikrofon -> telefon (notify)
#define SES_DN_UUID  "5e3a0004-7265-6d69-2d67-6f7a6c756b00"   // telefon -> hoparlör (write no response)

const int ORNEK = 16000;
const int PAKET_ORNEK = 480;                       // 30 ms: 240 bayt ADPCM + 4 bayt başlık
const uint32_t KAYIT_MAX_MS = 20000, UYKU_MS = 10UL * 60 * 1000;

I2SClass i2s;
Preferences tercih;
NimBLEServer *sunucu;
NimBLECharacteristic *kontrolKar, *sesUpKar, *sesDnKar;
volatile bool bagli = false;
uint16_t baglantiNo = 0xFFFF;
bool uykuAcik = true;                              // uygulamadan kapatılabilir (UYKU:0)
int sesSeviye = 80, mikKazanc = 2;                 // 0..100 ; mikrofon kazancı 0..4 (her adım ×2)
uint32_t sonEtkinlik = 0;

enum Kip { BOS, KAYIT, CALMA };
volatile Kip kip = BOS;
enum I2SKip { I2S_YOK, I2S_MIK, I2S_HOP };
I2SKip i2sKip = I2S_YOK;

// ---------------- IMA ADPCM ----------------
static const int16_t ADIM[89] = {7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,
  130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,
  1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,
  16818,18500,20350,22385,24623,27086,29794,32767};
static const int8_t INDEKS[16] = {-1,-1,-1,-1,2,4,6,8,-1,-1,-1,-1,2,4,6,8};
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

// ---------------- telefondan gelen ses (halka tampon, paket olarak) ----------------
const int HALKA = 96;                              // ~2.9 sn
uint8_t halka[HALKA][244]; uint16_t halkaBoy[HALKA];
volatile int yazI = 0, okuI = 0;
volatile bool akisBitti = false;
portMUX_TYPE kilit = portMUX_INITIALIZER_UNLOCKED;
int halkaDolu() { return (yazI - okuI + HALKA) % HALKA; }

// ---------------- yardımcılar ----------------
void gonder(const String &satir) {
  if (!bagli) return;
  kontrolKar->setValue((const uint8_t *)satir.c_str(), satir.length());
  kontrolKar->notify();
}
void amfi(bool acik) { digitalWrite(AMFI_SD, acik ? HIGH : LOW); }

void i2sKur(I2SKip yeni) {
  if (i2sKip == yeni) return;
  if (i2sKip != I2S_YOK) i2s.end();
  i2sKip = I2S_YOK;
  if (yeni == I2S_MIK) {
    i2s.setPins(MIK_SCK, MIK_WS, -1, MIK_SD);
    if (i2s.begin(I2S_MODE_STD, ORNEK, I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO, I2S_STD_SLOT_LEFT)) i2sKip = I2S_MIK;
  } else if (yeni == I2S_HOP) {
    i2s.setPinsPdmTx(HOP_CLK, HOP_PDM);
    if (i2s.begin(I2S_MODE_PDM_TX, ORNEK, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) i2sKip = I2S_HOP;
  }
}

// kısa sesler: 1 dinliyorum, 2 tamam, 3 hata, 4 bağlandı, 5 kapanıyor
void bip(int tur) {
  static const int16_t notalar[6][3] = {{0,0,0},{880,1320,0},{1320,0,0},{330,220,0},{660,880,1320},{880,660,440}};
  if (kip == KAYIT) return;
  i2sKur(I2S_HOP); amfi(true);
  int16_t tampon[160];
  for (int n = 0; n < 3 && notalar[tur][n]; n++) {
    float f = notalar[tur][n], faz = 0;
    for (int blok = 0; blok < 12; blok++) {           // 12 × 10 ms
      for (int i = 0; i < 160; i++) {
        float zarf = min(1.0f, min((blok * 160 + i) / 160.0f, (12 * 160 - (blok * 160 + i)) / 320.0f));
        tampon[i] = (int16_t)(sinf(faz) * 9000 * zarf * sesSeviye / 100); faz += 2 * PI * f / ORNEK;
      }
      i2s.write((uint8_t *)tampon, sizeof(tampon));
    }
  }
  memset(tampon, 0, sizeof(tampon)); for (int i = 0; i < 4; i++) i2s.write((uint8_t *)tampon, sizeof(tampon));
  if (kip != CALMA) amfi(false);
}

// ---------------- kayıt (basılı tutunca) ----------------
void kayitBaslat() {
  if (!bagli) { bip(3); return; }
  if (kip == CALMA) { portENTER_CRITICAL(&kilit); okuI = yazI; portEXIT_CRITICAL(&kilit); kip = BOS; gonder("CALMA:KESILDI"); }
  bip(1);
  i2sKur(I2S_MIK);
  kip = KAYIT;
  gonder("KAYIT:BASLA");
  digitalWrite(LED, LOW);
}
void kayitBitir(const char *neden) {
  if (kip != KAYIT) return;
  kip = BOS;
  i2sKur(I2S_YOK);
  digitalWrite(LED, HIGH);
  gonder(String("KAYIT:BITTI|") + neden);
}

void kayitDongu() {
  static Adpcm d; static int32_t ham[PAKET_ORNEK]; static uint8_t paket[4 + PAKET_ORNEK / 2];
  static uint8_t sira = 0; static float dc = 0; static uint32_t basla = 0;
  if (kip != KAYIT) { basla = 0; return; }
  if (!basla) { basla = millis(); d = Adpcm(); dc = 0; }
  size_t okunan = i2s.readBytes((char *)ham, sizeof(ham));
  int n = okunan / 4; if (n <= 0) return;
  paket[0] = sira++; paket[1] = d.tahmin & 0xFF; paket[2] = (d.tahmin >> 8) & 0xFF; paket[3] = d.indeks;
  for (int i = 0; i < n; i++) {
    float x = (float)(ham[i] >> 8);                  // 24 bit
    dc += (x - dc) * 0.002f;                          // DC kaydırmayı süz
    int32_t o = (int32_t)((x - dc) * (1 << mikKazanc) / 256.0f);
    int16_t s = (int16_t)constrain(o, -32768, 32767);
    uint8_t k = adpcmKodla(d, s);
    if (i & 1) paket[4 + i / 2] |= k << 4; else paket[4 + i / 2] = k;
  }
  if (bagli) { sesUpKar->setValue(paket, 4 + n / 2); sesUpKar->notify(); }
  if (millis() - basla > KAYIT_MAX_MS) kayitBitir("SURE");
}

// ---------------- çalma (telefondan gelen cevap) ----------------
void calmaDongu() {
  static int16_t pcm[PAKET_ORNEK];
  if (kip != CALMA) return;
  if (halkaDolu() == 0) {
    if (akisBitti) {
      int16_t sus[160] = {0}; for (int i = 0; i < 6; i++) i2s.write((uint8_t *)sus, sizeof(sus));
      kip = BOS; amfi(false); i2sKur(I2S_YOK); gonder("CALMA:BITTI");
    } else delay(2);
    return;
  }
  uint8_t *p = halka[okuI]; int boy = halkaBoy[okuI];
  Adpcm d; d.tahmin = (int16_t)(p[1] | (p[2] << 8)); d.indeks = constrain(p[3], 0, 88);
  int n = 0;
  for (int i = 4; i < boy; i++) {
    pcm[n++] = adpcmCoz(d, p[i] & 0x0F) * sesSeviye / 100;
    pcm[n++] = adpcmCoz(d, p[i] >> 4) * sesSeviye / 100;
  }
  portENTER_CRITICAL(&kilit); okuI = (okuI + 1) % HALKA; portEXIT_CRITICAL(&kilit);
  i2s.write((uint8_t *)pcm, n * 2);                 // DMA dolunca bekler: hızı ses belirler
  sonEtkinlik = millis();
}

void calmaHazirla() {
  if (kip == KAYIT) return;
  portENTER_CRITICAL(&kilit); okuI = yazI = 0; portEXIT_CRITICAL(&kilit);
  akisBitti = false;
  i2sKur(I2S_HOP); amfi(true);
  kip = CALMA;
}

// ---------------- Bluetooth geri çağrıları ----------------
class SunucuCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *s, NimBLEConnInfo &i) override {
    bagli = true; baglantiNo = i.getConnHandle();
    s->updateConnParams(i.getConnHandle(), 6, 12, 0, 300);   // 7.5–15 ms: ses için yeterli hız
  }
  void onDisconnect(NimBLEServer *, NimBLEConnInfo &, int) override {
    bagli = false; baglantiNo = 0xFFFF;
    if (kip == KAYIT) kayitBitir("KOPTU");
    NimBLEDevice::startAdvertising();
  }
};

// telefondan gelen komut satırları: küçük kuyruk (Bluetooth görevinden loop'a)
char satirlar[8][128]; volatile int satirYaz = 0, satirOku = 0;
class KontrolCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *k, NimBLEConnInfo &) override {
    NimBLEAttValue v = k->getValue();
    int sonraki = (satirYaz + 1) % 8; if (sonraki == satirOku) return;   // kuyruk dolu
    size_t n = min((size_t)127, (size_t)v.length());
    memcpy(satirlar[satirYaz], v.data(), n); satirlar[satirYaz][n] = 0;
    satirYaz = sonraki;
  }
};
class SesCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *k, NimBLEConnInfo &) override {
    NimBLEAttValue v = k->getValue();
    if (v.length() < 5 || v.length() > 244) return;
    portENTER_CRITICAL(&kilit);
    int sonraki = (yazI + 1) % HALKA;
    if (sonraki != okuI) { memcpy(halka[yazI], v.data(), v.length()); halkaBoy[yazI] = v.length(); yazI = sonraki; }
    portEXIT_CRITICAL(&kilit);
  }
};

void durumGonder() {
  int mv = analogReadMilliVolts(PIL) * 2;
  int yuzde = mv < 2500 ? -1 : constrain((mv - 3300) * 100 / (4150 - 3300), 0, 100);   // bölücü yoksa -1
  gonder("PIL:" + String(mv) + "|" + String(yuzde) + "|" + SURUM);
}

void komutIsle(String s) {
  s.trim();
  if (s == "CAL:BASLA") calmaHazirla();
  else if (s == "CAL:BITTI") akisBitti = true;
  else if (s == "DUR") { if (kip == CALMA) { portENTER_CRITICAL(&kilit); okuI = yazI; portEXIT_CRITICAL(&kilit); akisBitti = true; } }
  else if (s.startsWith("BIP:")) bip(constrain(s.substring(4).toInt(), 1, 5));
  else if (s.startsWith("SES:")) { sesSeviye = constrain(s.substring(4).toInt(), 0, 100); tercih.putInt("ses", sesSeviye); }
  else if (s.startsWith("UYKU:")) { uykuAcik = s.substring(5).toInt() != 0; tercih.putBool("uyku", uykuAcik); }
  else if (s.startsWith("MIK:")) { mikKazanc = constrain(s.substring(4).toInt(), 0, 4); tercih.putInt("mik", mikKazanc); }
  else if (s == "DINLE") kayitBaslat();
  else if (s == "DINLEME") kayitBitir("TELEFON");
  else if (s == "DURUM") durumGonder();
  else if (s == "BUL") { for (int i = 0; i < 4; i++) { bip(4); delay(150); } }
  else if (s == "KAPAN") { bip(5); delay(300); uyu(); }
}

void uyu() {
  amfi(false); i2sKur(I2S_YOK); digitalWrite(LED, HIGH);
  NimBLEDevice::deinit(true);
  esp_deep_sleep_enable_gpio_wakeup(1ULL << DOKUN, ESP_GPIO_WAKEUP_GPIO_HIGH);
  esp_deep_sleep_start();
}

// ---------------- dokunma hareketleri ----------------
void dokunmaDongu() {
  static bool onceki = false; static uint32_t basildi = 0, sonBirakma = 0; static int sayi = 0; static bool uzun = false;
  bool simdi = digitalRead(DOKUN);
  uint32_t t = millis();
  if (simdi && !onceki) { basildi = t; uzun = false; sonEtkinlik = t; }
  if (simdi && !uzun && t - basildi > 350) { uzun = true; sayi = 0; kayitBaslat(); }
  if (!simdi && onceki) {
    if (uzun) kayitBitir("BIRAKTI");
    else { sayi++; sonBirakma = t; }
  }
  if (!simdi && sayi > 0 && t - sonBirakma > 320) { gonder("DOKUN:" + String(min(sayi, 3))); sayi = 0; }
  onceki = simdi;
}

void setup() {
  setCpuFrequencyMhz(80);                          // Bluetooth ve ses için yeter, pil daha uzun gider
  pinMode(LED, OUTPUT); digitalWrite(LED, HIGH);
  pinMode(AMFI_SD, OUTPUT); amfi(false);
  pinMode(DOKUN, INPUT);
  analogReadResolution(12);
  tercih.begin("remi", false);
  sesSeviye = tercih.getInt("ses", 80); mikKazanc = tercih.getInt("mik", 2); uykuAcik = tercih.getBool("uyku", true);

  NimBLEDevice::init("Remi Gozluk");
  NimBLEDevice::setMTU(247);
  NimBLEDevice::setPower(3);
  sunucu = NimBLEDevice::createServer();
  sunucu->setCallbacks(new SunucuCB());
  NimBLEService *s = sunucu->createService(SERVIS_UUID);
  kontrolKar = s->createCharacteristic(KONTROL_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::NOTIFY);
  kontrolKar->setCallbacks(new KontrolCB());
  sesUpKar = s->createCharacteristic(SES_UP_UUID, NIMBLE_PROPERTY::NOTIFY);
  sesDnKar = s->createCharacteristic(SES_DN_UUID, NIMBLE_PROPERTY::WRITE_NR);
  sesDnKar->setCallbacks(new SesCB());
  s->start();
  NimBLEAdvertising *rek = NimBLEDevice::getAdvertising();
  rek->setName("Remi Gozluk");
  rek->addServiceUUID(SERVIS_UUID);
  rek->enableScanResponse(true);
  rek->start();
  bip(4);
  sonEtkinlik = millis();
}

void loop() {
  static bool oncekiBagli = false; static uint32_t sonDurum = 0;
  dokunmaDongu();
  while (satirOku != satirYaz) { String s = String(satirlar[satirOku]); satirOku = (satirOku + 1) % 8; komutIsle(s); }
  if (bagli && !oncekiBagli) { delay(400); durumGonder(); bip(2); }
  oncekiBagli = bagli;
  if (kip == KAYIT) kayitDongu();
  else if (kip == CALMA) calmaDongu();
  else delay(10);
  if (bagli && millis() - sonDurum > 60000) { sonDurum = millis(); durumGonder(); }
  if (kip != BOS || bagli) sonEtkinlik = millis();
  if (uykuAcik && !bagli && kip == BOS && millis() - sonEtkinlik > UYKU_MS) uyu();   // 10 dk bağlantısız: uyu, dokununca uyanır
}
