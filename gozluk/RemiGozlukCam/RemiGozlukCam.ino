// =====================================================================================
//  Remi Gözlük v2 — kameralı, ekransız akıllı gözlük yazılımı (AI-Thinker ESP32-CAM)
//
//  Donanım:  ESP32-CAM (ESP32, 4 MB PSRAM, OV2640)  ·  INMP441 mikrofon (I2S1)
//            PAM8302 amfi + 8Ω hoparlör (GPIO1/U0T sigma-delta → 1kΩ/22nF süzgeç)  ·  TTP223 dokunmatik
//            3.7V LiPo + TP4056  ·  pil ölçümü: 82k/100k bölücü → GPIO12 (ADC2)  ·  gizlilik ışığı: GPIO4
//  Ortak plan (pinler, güç, protokol): gozluk/KAMERA_PLAN.md
//
//  Telefonla tek bağlantı: Bluetooth LE. Ses 16 kHz IMA-ADPCM (eski gözlükle aynı paketler, aynı UUID'ler,
//  aynı KONTROL komutları: eski telefon uygulaması değişmeden çalışır). Yeni: KONTROL'e `FOTO` yazılınca
//  kamera açılır, JPEG 0005 karakteristiğinden parça parça gelir, sonra kamera yine kapanır.
//
//  Dokunma:  basılı tut = konuş  ·  1/2/3 dokunuş = telefona bildirilir. FOTODOKUN:n açıksa ve telefon
//            0005'e aboneyse n dokunuş fotoğraf çeker ("ne görüyorsun"). Varsayılan kapalı.
//
//  Derleme:  arduino-cli compile --fqbn esp32:esp32:esp32cam gozluk/RemiGozlukCam
//            (Arduino ESP32 çekirdeği 3.x, NimBLE-Arduino 2.x). Yükleme ve ilk açılış: README.md
// =====================================================================================
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <Preferences.h>
#include "esp_sleep.h"
#include "esp_camera.h"
#include "driver/i2s_std.h"
#include "driver/sdm.h"
#include "driver/gptimer.h"
#include "driver/gpio.h"
#include "driver/rtc_io.h"
#include "soc/rtc_cntl_reg.h"
#include "driver/ledc.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_log.h"
#include "remi_cekirdek.h"

using namespace remi;

#define SURUM "k1"

// Pil bölücüsü takılı değilse 0 yap: yüzde -1 gider.
#ifndef PIL_BOLUCU
#define PIL_BOLUCU 1
#endif
const int PIL_UST_K = 82, PIL_ALT_K = 100;          // pil+ → 82k → GPIO12 → 100k → GND
const int FOTO_PIL_EN_AZ = 3450;                    // bunun altında kamera açılmaz (FOTO! PIL)

// GPIO1 (U0T) ses çıkışıdır. HATA_AYIKLA=1 ile derlenirse seri günlük (115200) GPIO1'den akar ve
// hoparlör SUSAR (ikisi aynı pini kullanamaz). RX (GPIO3) her durumda amfi SD pini olur.
#ifndef HATA_AYIKLA
#define HATA_AYIKLA 0
#endif
#if HATA_AYIKLA
#define G(...) Serial.printf(__VA_ARGS__)
#else
#define G(...) do {} while (0)
#endif

// ---------------- pinler (KAMERA_PLAN.md bölüm 2) ----------------
const int MIK_SCK = 14, MIK_WS = 15, MIK_SD = 13;   // INMP441 (L/R → GND: sol kanal), I2S1
const int HOP = 1;                                  // U0T: sigma-delta → 1kΩ → (22nF GND'ye) → PAM8302 A+
const int AMFI_SD = 3;                              // PAM8302 SD (UART RX pini; bağlı değilse amfi hep açık)
const int DOKUN = 2;                                // TTP223 OUT (ext0 ile uykudan uyandırır)
const int PIL = 12;                                 // ADC2_CH5, bölücü. Açılış pini: eFuse adımı zorunlu (README)
const int LED = 33;                                 // kart üstü kırmızı LED (ters mantık), kayıtta yanar
const int FLAS = 4;                                 // beyaz flaş LED: yalnız kamera açıkken, düşük PWM (gizlilik ışığı)
const int ISIK_DOLULUK = 8;                         // 10 bit'te 8/1024 ≈ %0.8: görünür ama göz almaz
// kamera (AI-Thinker)
const int CAM_PWDN = 32, CAM_XCLK = 0, CAM_SIOD = 26, CAM_SIOC = 27, CAM_VSYNC = 25, CAM_HREF = 23, CAM_PCLK = 22;
const int CAM_D7 = 35, CAM_D6 = 34, CAM_D5 = 39, CAM_D4 = 36, CAM_D3 = 21, CAM_D2 = 19, CAM_D1 = 18, CAM_D0 = 5;

// ---------------- Bluetooth ----------------
#define SERVIS_UUID  "5e3a0001-7265-6d69-2d67-6f7a6c756b00"
#define KONTROL_UUID "5e3a0002-7265-6d69-2d67-6f7a6c756b00"   // metin satırları (iki yön)
#define SES_UP_UUID  "5e3a0003-7265-6d69-2d67-6f7a6c756b00"   // mikrofon → telefon (notify)
#define SES_DN_UUID  "5e3a0004-7265-6d69-2d67-6f7a6c756b00"   // telefon → hoparlör (write no response)
#define FOTO_UUID    "5e3a0005-7265-6d69-2d67-6f7a6c756b00"   // fotoğraf parçaları (notify)

const int ORNEK = 16000;
const int PAKET_ORNEK = 480;                        // 30 ms: 240 bayt ADPCM + 4 bayt başlık
const uint32_t KAYIT_MAX_MS = 20000, UYKU_MS = 10UL * 60 * 1000, FOTO_ZAMAN_MS = 20000, PARCA_ZAMAN_MS = 3500;
const int CPU_BOS = 80, CPU_KAMERA = 240;

Preferences tercih;
NimBLEServer *sunucu;
NimBLECharacteristic *kontrolKar, *sesUpKar, *sesDnKar, *fotoKar;
volatile bool bagli = false, fotoAbone = false;
volatile uint16_t baglantiNo = 0xFFFF;
uint32_t baglandiMs = 0; bool mtuIstendi = false;
bool uykuAcik = true;                               // uygulamadan kapatılabilir (UYKU:0)
int sesSeviye = 80, mikKazanc = 2, fotoDokun = 0;   // ses 0..100 ; mikrofon 0..4 (her adım ×2) ; 0 = kapalı
uint32_t sonEtkinlik = 0;

enum Kip { BOS, KAYIT, CALMA };
volatile Kip kip = BOS;

void uyu();
void gonder(const String &satir);

// ---------------- telefondan gelen ses (halka tampon, paket olarak) ----------------
const int HALKA = 96;                               // ~2.9 sn
uint8_t halka[HALKA][244]; uint16_t halkaBoy[HALKA];
volatile int yazI = 0, okuI = 0;
volatile bool akisBitti = false;
portMUX_TYPE kilit = portMUX_INITIALIZER_UNLOCKED;
int halkaDolu() { return (yazI - okuI + HALKA) % HALKA; }
void halkaBosalt() { portENTER_CRITICAL(&kilit); okuI = yazI; portEXIT_CRITICAL(&kilit); }

// =====================================================================================
//  Ses çıkışı: sigma-delta (SDM) GPIO1 (U0T) + 16 kHz zamanlayıcı kesmesi
//
//  Neden LEDC PWM değil: 8 bit PWM 312.5 kHz'te tek, güçlü bir taşıyıcı üretir; 1kΩ/22nF (7.2 kHz) bunu ancak
//  ~33 dB bastırır ve PAM8302'nin kendi ~300 kHz anahtarlamasıyla karışınca duyulur fark tonları (vınlama)
//  çıkabilir. 10 bit PWM'de taşıyıcı 78 kHz'e iner, bastırma ~21 dB'ye düşer. Sigma-delta 10 MHz'te çalışır:
//  gürültü tek frekansta toplanmaz, MHz bandına yayılır; en düşük boşta-tonu 10 MHz/256 = 39 kHz'te kalır.
//  İkisi de 8 bit çözünürlük verir; yazılımdaki hata geri beslemesi (remi::yogunluga) nicemleme gürültüsünü
//  konuşma bandının altından yukarı iter.
// =====================================================================================
sdm_channel_handle_t sdmKanal = nullptr;
gptimer_handle_t zamanlayici = nullptr;
const uint32_t CIKIS_N = 4096;                      // 256 ms
int8_t cikisFifo[CIKIS_N];
volatile uint32_t cikisYazS = 0, cikisOkuS = 0;    // serbest sayaçlar (tek yazan, tek okuyan)
bool cikisAcik = false; int cikisHata = 0;

static bool IRAM_ATTR ornekKesmesi(gptimer_handle_t, const gptimer_alarm_event_data_t *, void *) {
  uint32_t o = cikisOkuS; int8_t d = 0;
  if (o != cikisYazS) { d = cikisFifo[o % CIKIS_N]; cikisOkuS = o + 1; }
  sdm_channel_set_pulse_density(sdmKanal, d);
  return false;
}

bool cikisKur() {
#if HATA_AYIKLA
  return false;                                     // GPIO1 seri günlükte
#endif
  sdm_config_t sc = {};
  sc.gpio_num = HOP; sc.clk_src = SDM_CLK_SRC_DEFAULT; sc.sample_rate_hz = 10 * 1000 * 1000;
  if (sdm_new_channel(&sc, &sdmKanal) != ESP_OK) return false;
  gptimer_config_t tc = {};
  tc.clk_src = GPTIMER_CLK_SRC_DEFAULT; tc.direction = GPTIMER_COUNT_UP; tc.resolution_hz = 16 * 1000 * 1000;
  if (gptimer_new_timer(&tc, &zamanlayici) != ESP_OK) return false;
  gptimer_alarm_config_t ac = {};
  ac.alarm_count = 16 * 1000 * 1000 / ORNEK; ac.reload_count = 0; ac.flags.auto_reload_on_alarm = true;
  gptimer_set_alarm_action(zamanlayici, &ac);
  gptimer_event_callbacks_t cb = {}; cb.on_alarm = ornekKesmesi;
  gptimer_register_event_callbacks(zamanlayici, &cb, nullptr);
  return true;
}

void amfi(bool acik) { digitalWrite(AMFI_SD, acik ? HIGH : LOW); }
uint32_t cikisBos() { return CIKIS_N - (cikisYazS - cikisOkuS); }

// Önce süzgeç orta gerilime otursun, sonra amfi açılsın: açılış/kapanış patlaması amfi kapalıyken olur.
void cikisAc() {
  if (cikisAcik || !sdmKanal) return;
  cikisOkuS = cikisYazS; cikisHata = 0;
  sdm_channel_enable(sdmKanal); sdm_channel_set_pulse_density(sdmKanal, 0);
  gptimer_enable(zamanlayici); gptimer_start(zamanlayici);
  cikisAcik = true;
  delay(20); amfi(true); delay(10);
}
void cikisKapat() {
  amfi(false);
  if (!cikisAcik) return;
  delay(5);
  gptimer_stop(zamanlayici); gptimer_disable(zamanlayici);
  sdm_channel_set_pulse_density(sdmKanal, 0); sdm_channel_disable(sdmKanal);
  cikisAcik = false;
}
// 16 bit örnekleri FIFO'ya yazar; yer yoksa bekler (hızı ses belirler).
void cikisYaz(const int16_t *pcm, int n) {
  for (int i = 0; i < n; i++) {
    while (cikisBos() == 0) delay(1);
    cikisFifo[cikisYazS % CIKIS_N] = yogunluga(pcm[i], cikisHata);
    cikisYazS = cikisYazS + 1;
  }
}
void cikisBitir() { uint32_t t = millis(); while (cikisOkuS != cikisYazS && millis() - t < 500) delay(1); }

// =====================================================================================
//  Mikrofon: INMP441, I2S1 (I2S0 kamerada). Kanal açılışta kurulur, yalnız kayıtta saat verir.
// =====================================================================================
i2s_chan_handle_t mikKanal = nullptr;
bool mikAcik = false;

bool mikKur() {
  i2s_chan_config_t cc = {};
  cc.id = I2S_NUM_1; cc.role = I2S_ROLE_MASTER; cc.dma_desc_num = 4; cc.dma_frame_num = 240; cc.auto_clear = false;
  if (i2s_new_channel(&cc, nullptr, &mikKanal) != ESP_OK) return false;
  i2s_std_config_t sc = {};
  sc.clk_cfg.sample_rate_hz = ORNEK; sc.clk_cfg.clk_src = I2S_CLK_SRC_DEFAULT; sc.clk_cfg.mclk_multiple = I2S_MCLK_MULTIPLE_256;
  sc.slot_cfg.data_bit_width = I2S_DATA_BIT_WIDTH_32BIT; sc.slot_cfg.slot_bit_width = I2S_SLOT_BIT_WIDTH_AUTO;
  sc.slot_cfg.slot_mode = I2S_SLOT_MODE_MONO; sc.slot_cfg.slot_mask = I2S_STD_SLOT_LEFT;
  sc.slot_cfg.ws_width = 32; sc.slot_cfg.ws_pol = false; sc.slot_cfg.bit_shift = true; sc.slot_cfg.msb_right = false;
  sc.gpio_cfg.mclk = I2S_GPIO_UNUSED; sc.gpio_cfg.bclk = (gpio_num_t)MIK_SCK; sc.gpio_cfg.ws = (gpio_num_t)MIK_WS;
  sc.gpio_cfg.dout = I2S_GPIO_UNUSED; sc.gpio_cfg.din = (gpio_num_t)MIK_SD;
  return i2s_channel_init_std_mode(mikKanal, &sc) == ESP_OK;
}
void mikAc() { if (mikKanal && !mikAcik && i2s_channel_enable(mikKanal) == ESP_OK) mikAcik = true; }
void mikKapat() { if (mikAcik) { i2s_channel_disable(mikKanal); mikAcik = false; } }

// ---------------- yardımcılar ----------------
void gonder(const String &satir) {
  if (!bagli) return;
  kontrolKar->setValue((const uint8_t *)satir.c_str(), satir.length());
  kontrolKar->notify();
}
void led(bool yanik) { digitalWrite(LED, yanik ? LOW : HIGH); }

// kısa sesler: 1 dinliyorum, 2 tamam, 3 hata, 4 bağlandı, 5 kapanıyor
void bip(int tur) {
  static const int16_t notalar[6][3] = {{0,0,0},{880,1320,0},{1320,0,0},{330,220,0},{660,880,1320},{880,660,440}};
  if (kip == KAYIT) return;
  cikisAc();
  int16_t tampon[160];
  for (int n = 0; n < 3 && notalar[tur][n]; n++) {
    float f = notalar[tur][n], faz = 0;
    for (int blok = 0; blok < 12; blok++) {           // 12 × 10 ms
      for (int i = 0; i < 160; i++) {
        float zarf = min(1.0f, min((blok * 160 + i) / 160.0f, (12 * 160 - (blok * 160 + i)) / 320.0f));
        tampon[i] = (int16_t)(sinf(faz) * 9000 * zarf * sesSeviye / 100); faz += 2 * PI * f / ORNEK;
      }
      cikisYaz(tampon, 160);
    }
  }
  memset(tampon, 0, sizeof(tampon)); for (int i = 0; i < 4; i++) cikisYaz(tampon, 160);
  cikisBitir();
  if (kip != CALMA) cikisKapat();
}

// ---------------- kayıt (basılı tutunca) ----------------
void calmaKes() {
  if (kip != CALMA) return;
  halkaBosalt(); kip = BOS; cikisKapat(); gonder("CALMA:KESILDI");
}
void kayitBaslat() {
  if (!bagli) { bip(3); return; }
  calmaKes();
  bip(1);
  mikAc();
  kip = KAYIT;
  gonder("KAYIT:BASLA");
  led(true);
}
void kayitBitir(const char *neden) {
  if (kip != KAYIT) return;
  kip = BOS;
  mikKapat();
  led(false);
  gonder(String("KAYIT:BITTI|") + neden);
}

void kayitDongu() {
  static Adpcm d; static int32_t ham[PAKET_ORNEK]; static int16_t pcm[PAKET_ORNEK];
  static uint8_t paket[SES_BASLIK + PAKET_ORNEK / 2];
  static uint8_t sira = 0; static float dc = 0; static uint32_t basla = 0;
  if (kip != KAYIT) { basla = 0; return; }
  if (!basla) { basla = millis(); d = Adpcm(); dc = 0; }
  size_t okunan = 0;
  if (i2s_channel_read(mikKanal, ham, sizeof(ham), &okunan, 100) != ESP_OK && okunan == 0) return;
  int n = (int)(okunan / 4) & ~1; if (n <= 0) return;
  for (int i = 0; i < n; i++) {
    float x = (float)(ham[i] >> 8);                  // 24 bit
    dc += (x - dc) * 0.002f;                          // DC kaydırmayı süz
    int32_t o = (int32_t)((x - dc) * (1 << mikKazanc) / 256.0f);
    pcm[i] = (int16_t)constrain(o, -32768, 32767);
  }
  int boy = sesPaketiKodla(d, pcm, n, sira++, paket);
  if (bagli) { sesUpKar->setValue(paket, boy); sesUpKar->notify(); }
  if (millis() - basla > KAYIT_MAX_MS) kayitBitir("SURE");
}

// ---------------- çalma (telefondan gelen cevap) ----------------
void calmaDongu() {
  static int16_t pcm[PAKET_ORNEK];
  static uint32_t basladi = 0;
  if (kip != CALMA) { basladi = 0; return; }
  if (!basladi) basladi = millis();
  if (halkaDolu() == 0) {
    if (akisBitti) {
      cikisBitir();
      kip = BOS; cikisKapat(); gonder("CALMA:BITTI");
    } else delay(2);
    return;
  }
  // ilk paketlerde ~120 ms biriktir: Bluetooth gecikme dalgalanmasında ses kesilmesin
  if (cikisOkuS == cikisYazS && halkaDolu() < 4 && !akisBitti && millis() - basladi < 300) { delay(2); return; }
  if (cikisBos() < (uint32_t)PAKET_ORNEK) { delay(2); return; }   // FIFO dolu: döngü dokunmaya baksın
  int n = sesPaketiCoz(halka[okuI], halkaBoy[okuI], pcm);
  portENTER_CRITICAL(&kilit); okuI = (okuI + 1) % HALKA; portEXIT_CRITICAL(&kilit);
  for (int i = 0; i < n; i++) pcm[i] = (int16_t)(pcm[i] * sesSeviye / 100);
  cikisYaz(pcm, n);
  sonEtkinlik = millis();
}

void calmaHazirla() {
  if (kip == KAYIT) return;
  portENTER_CRITICAL(&kilit); okuI = 0; yazI = 0; portEXIT_CRITICAL(&kilit);
  akisBitti = false;
  cikisAc();
  kip = CALMA;
}

// =====================================================================================
//  Pil (GPIO12 = ADC2_CH5). ADC2'yi yalnız Wi-Fi sürücüsü kilitler; bu yazılımda Wi-Fi hiç başlatılmaz.
//  Her okumanın dönüş değeri denetlenir; 16 okumanın ortancası alınır (tek tük radyo kaynaklı sapma dışlanır).
//  Okuma olmazsa 0 döner, yüzde -1 gider. Ayrıntı: README.md "Pil ölçümü"
// =====================================================================================
adc_oneshot_unit_handle_t adc2 = nullptr;
adc_cali_handle_t adcKal = nullptr;
int pilHata = 0;

void pilKur() {
#if PIL_BOLUCU
  adc_oneshot_unit_init_cfg_t uc = {};
  uc.unit_id = ADC_UNIT_2; uc.ulp_mode = ADC_ULP_MODE_DISABLE;
  if (adc_oneshot_new_unit(&uc, &adc2) != ESP_OK) { adc2 = nullptr; return; }
  adc_oneshot_chan_cfg_t kc = {};
  kc.atten = ADC_ATTEN_DB_12; kc.bitwidth = ADC_BITWIDTH_12;
  adc_oneshot_config_channel(adc2, ADC_CHANNEL_5, &kc);           // ADC2_CH5 = GPIO12
  adc_cali_line_fitting_config_t lc = {};
  lc.unit_id = ADC_UNIT_2; lc.atten = ADC_ATTEN_DB_12; lc.bitwidth = ADC_BITWIDTH_12;
  if (adc_cali_create_scheme_line_fitting(&lc, &adcKal) != ESP_OK) adcKal = nullptr;
#endif
}

int pilOku() {
  if (!adc2 || !adcKal) return 0;
  int mv[16], n = 0;
  for (int i = 0; i < 16; i++) {
    int ham = 0, v = 0;
    if (adc_oneshot_read(adc2, ADC_CHANNEL_5, &ham) == ESP_OK && adc_cali_raw_to_voltage(adcKal, ham, &v) == ESP_OK) mv[n++] = v;
  }
  if (n < 12) { pilHata++; G("pil: ADC2 okunamadı (%d/16)\n", n); return 0; }
  return pilMv(ortanca(mv, n), PIL_UST_K, PIL_ALT_K);
}
void durumGonder() {
  int mv = pilOku();
  gonder("PIL:" + String(mv) + "|" + String(pilYuzde(mv)) + "|" + SURUM);
}

// =====================================================================================
//  Kamera: OV2640 yalnız fotoğraf anında açık (PWDN=32), sonra tamamen kapanır.
// =====================================================================================
bool kameraAcik = false;

// Gizlilik ışığı: kamera açıkken flaş LED'i çok düşük PWM'le yanar. Kamera XCLK'i LEDC zamanlayıcı 0 /
// kanal 0'ı kullanır; ışık zamanlayıcı 1 / kanal 1'de. Doluluk sabit ve küçük: tam parlaklık imkânsız.
void isik(bool acik) {
  if (acik) {
    ledc_timer_config_t t = {};
    t.speed_mode = LEDC_LOW_SPEED_MODE; t.duty_resolution = LEDC_TIMER_10_BIT; t.timer_num = LEDC_TIMER_1;
    t.freq_hz = 5000; t.clk_cfg = LEDC_AUTO_CLK;
    ledc_timer_config(&t);
    ledc_channel_config_t k = {};
    k.gpio_num = FLAS; k.speed_mode = LEDC_LOW_SPEED_MODE; k.channel = LEDC_CHANNEL_1; k.timer_sel = LEDC_TIMER_1;
    k.duty = ISIK_DOLULUK; k.hpoint = 0;
    ledc_channel_config(&k);
  } else {
    ledc_stop(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_1, 0);
    pinMode(FLAS, OUTPUT); digitalWrite(FLAS, LOW);   // pini LEDC'den geri al, kesin sönük
  }
}

void kameraKapat() {
  if (kameraAcik) { esp_camera_deinit(); kameraAcik = false; isik(false); }
  pinMode(CAM_PWDN, OUTPUT); digitalWrite(CAM_PWDN, HIGH);
}

// Düşük pilde çökmemek için: ses ve amfi kapalı, PWDN açılıp beslemeye zaman tanınır, kamera açılışındaki
// kısa akım tepesi boyunca brownout dedektörü geçici olarak susturulur ve hemen geri açılır.
const char *kameraAc(framesize_t boyut) {
  camera_config_t c = {};
  c.pin_pwdn = CAM_PWDN; c.pin_reset = -1; c.pin_xclk = CAM_XCLK;
  c.pin_sccb_sda = CAM_SIOD; c.pin_sccb_scl = CAM_SIOC;
  c.pin_d7 = CAM_D7; c.pin_d6 = CAM_D6; c.pin_d5 = CAM_D5; c.pin_d4 = CAM_D4;
  c.pin_d3 = CAM_D3; c.pin_d2 = CAM_D2; c.pin_d1 = CAM_D1; c.pin_d0 = CAM_D0;
  c.pin_vsync = CAM_VSYNC; c.pin_href = CAM_HREF; c.pin_pclk = CAM_PCLK;
  c.xclk_freq_hz = 20000000; c.ledc_timer = LEDC_TIMER_0; c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_JPEG; c.frame_size = boyut; c.jpeg_quality = 12;
  c.fb_count = 1; c.fb_location = CAMERA_FB_IN_PSRAM; c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  c.sccb_i2c_port = 1;

  digitalWrite(CAM_PWDN, LOW); delay(30);
  uint32_t bod = READ_PERI_REG(RTC_CNTL_BROWN_OUT_REG);
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);
  esp_err_t e = esp_camera_init(&c);
  delay(50);
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, bod);
  if (e != ESP_OK) { G("kamera: init %s\n", esp_err_to_name(e)); kameraKapat(); return "KAMERA"; }
  kameraAcik = true;
  isik(true);                                       // açılış tepesinden sonra: brownout payına eklenmesin
#if PIL_BOLUCU
  int mv = pilOku();                                // yük altındaki pil: çok düştüyse devam etme
  if (mv > 0 && mv < FOTO_PIL_EN_AZ - 150) { G("kamera: yükte pil %d mV\n", mv); kameraKapat(); return "PIL"; }
#endif
  return nullptr;
}

// JPEG'i PSRAM'e kopyalar, kamerayı kapatır. Döner: hata nedeni ya da nullptr.
const char *fotoCek(FotoBoyut b, uint8_t *&jpeg, size_t &boy) {
  jpeg = nullptr; boy = 0;
  if (!psramFound()) return "BELLEK";
#if PIL_BOLUCU
  int mv = pilOku();
  if (mv > 0 && mv < FOTO_PIL_EN_AZ) return "PIL";
#endif
  framesize_t fs = b == FOTO_QVGA ? FRAMESIZE_QVGA : b == FOTO_SVGA ? FRAMESIZE_SVGA : FRAMESIZE_VGA;
  setCpuFrequencyMhz(CPU_KAMERA);                   // ESP32'de kamera verisini işlemci toplar: 80 MHz'te kare taşar
  const char *hata = kameraAc(fs);
  if (!hata) {
    for (int i = 0; i < 3; i++) {                   // ilk kareler: pozlama/beyaz dengesi otursun
      camera_fb_t *at = esp_camera_fb_get();
      if (at) esp_camera_fb_return(at);
    }
    camera_fb_t *fb = esp_camera_fb_get();
    if (!fb || fb->format != PIXFORMAT_JPEG || fb->len < 100) hata = "CEKIM";
    else if (!(jpeg = (uint8_t *)ps_malloc(fb->len))) hata = "BELLEK";
    else { memcpy(jpeg, fb->buf, fb->len); boy = fb->len; }
    if (fb) esp_camera_fb_return(fb);
  }
  kameraKapat();
  setCpuFrequencyMhz(CPU_BOS);
  return hata;
}

// telefondan gelen komut satırları: küçük kuyruk (Bluetooth görevinden loop'a)
char satirlar[8][128]; volatile int satirYaz = 0, satirOku = 0;
// Kuyrukta bekleyen bir FOTO isteği var mı (telefon eksik/bozuk fotoğrafta yeniden FOTO yazar).
bool yeniFotoBekliyor() {
  FotoBoyut b;
  for (int i = satirOku; i != satirYaz; i = (i + 1) % 8) {
    char t[128]; strncpy(t, satirlar[i], sizeof(t)); t[127] = 0;
    String s(t); s.trim();
    if (fotoKomutuCoz(s.c_str(), b) != FOTO_DEGIL) return true;
  }
  return false;
}

// Parçalar 0005'ten notify ile gider; NimBLE tamponu dolunca kısa bekleyip yeniden dener.
// Telefon zaman aşımları (ANDROID_KAMERA.md): FOTO+ için 8 sn, parçalar arası 4 sn, toplam 45 sn.
const char *fotoGonder(const uint8_t *jpeg, size_t boy) {
  uint16_t mtu = sunucu->getPeerMTU(baglantiNo);
  size_t vb = parcaVeriBoyu(mtu);
  static uint8_t parca[MTU_EN_COK];
  uint32_t crc = crc32(jpeg, boy);
  char satir[48]; snprintf(satir, sizeof(satir), "FOTO+ %u %08lx", (unsigned)boy, (unsigned long)crc);
  gonder(satir);
  G("foto: %u bayt, crc %08lx, mtu %u, %u parça\n", (unsigned)boy, (unsigned long)crc, mtu, (unsigned)parcaSayisi(boy, vb));
  uint32_t basla = millis();
  for (uint32_t s = 0;; s++) {
    size_t n = parcaHazirla(jpeg, boy, vb, s, parca);
    if (!n) break;
    uint32_t parcaBasla = millis();
    while (!fotoKar->notify(parca, n, baglantiNo)) {
      if (!bagli) return "KOPTU";
      if (millis() - basla > FOTO_ZAMAN_MS || millis() - parcaBasla > PARCA_ZAMAN_MS) return "ZAMAN";
      delay(3);
    }
    if (!bagli) return "KOPTU";
    if (yeniFotoBekliyor()) return "YENI";        // eskisini bırak, yeni istek loop'ta baştan gönderilir
  }
  G("foto: %lu ms\n", (unsigned long)(millis() - basla));
  gonder("FOTO.");
  return nullptr;
}

void fotoIsle(FotoBoyut b, bool dokunmayla) {
  if (!bagli) return;
  if (!fotoAbone) { gonder("FOTO! ABONE"); return; }
  if (dokunmayla) gonder("FOTO:DOKUN");
  kayitBitir("FOTO");                               // gönderimde ses akışı durur
  calmaKes();
  uint8_t *jpeg; size_t boy;
  const char *hata = fotoCek(b, jpeg, boy);
  if (!hata) hata = fotoGonder(jpeg, boy);
  free(jpeg);
  if (hata && strcmp(hata, "KOPTU") != 0 && strcmp(hata, "YENI") != 0) gonder(String("FOTO! ") + hata);
  if (hata) G("foto: hata %s\n", hata);
  sonEtkinlik = millis();
}

// ---------------- Bluetooth geri çağrıları ----------------
class SunucuCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *s, NimBLEConnInfo &i) override {
    bagli = true; baglantiNo = i.getConnHandle(); baglandiMs = millis(); mtuIstendi = false;
    s->updateConnParams(i.getConnHandle(), 6, 12, 0, 300);   // 7.5–15 ms: ses ve fotoğraf için yeterli hız
    s->setDataLen(i.getConnHandle(), 251);                  // BLE 4.2 DLE: 247'lik paket tek radyo çerçevesine sığsın
  }
  void onDisconnect(NimBLEServer *, NimBLEConnInfo &, int) override {
    bagli = false; fotoAbone = false; baglantiNo = 0xFFFF;
    if (kip == KAYIT) kayitBitir("KOPTU");
    NimBLEDevice::startAdvertising();
  }
  void onMTUChange(uint16_t mtu, NimBLEConnInfo &) override { G("mtu: %u\n", mtu); }
};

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
class FotoCB : public NimBLECharacteristicCallbacks {
  void onSubscribe(NimBLECharacteristic *, NimBLEConnInfo &, uint16_t deger) override { fotoAbone = (deger & 1) != 0; }
};

volatile int fotoIstek = -1; bool fotoDokunla = false;   // dokunuştan gelen istek loop'ta işlenir

void komutIsle(String s) {
  s.trim();
  FotoBoyut fb;
  FotoKomut fk = fotoKomutuCoz(s.c_str(), fb);
  if (fk == FOTO_TAMAM) fotoIsle(fb, false);
  else if (fk == FOTO_GECERSIZ) gonder("FOTO! BOYUT");
  else if (s == "CAL:BASLA") calmaHazirla();
  else if (s == "CAL:BITTI") akisBitti = true;
  else if (s == "DUR") { if (kip == CALMA) { halkaBosalt(); akisBitti = true; } }
  else if (s.startsWith("BIP:")) bip(constrain(s.substring(4).toInt(), 1, 5));
  else if (s.startsWith("SES:")) { sesSeviye = constrain(s.substring(4).toInt(), 0, 100); tercih.putInt("ses", sesSeviye); }
  else if (s.startsWith("UYKU:")) { uykuAcik = s.substring(5).toInt() != 0; tercih.putBool("uyku", uykuAcik); }
  else if (s.startsWith("MIK:")) { mikKazanc = constrain(s.substring(4).toInt(), 0, 4); tercih.putInt("mik", mikKazanc); }
  else if (s.startsWith("FOTODOKUN:")) { fotoDokun = constrain(s.substring(10).toInt(), 0, 3); tercih.putInt("fdok", fotoDokun); }
  else if (s == "DINLE") kayitBaslat();
  else if (s == "DINLEME") kayitBitir("TELEFON");
  else if (s == "DURUM") durumGonder();
  else if (s == "BUL") { for (int i = 0; i < 4; i++) { bip(4); delay(150); } }
  else if (s == "KAPAN") { bip(5); delay(300); uyu(); }
}

// =====================================================================================
//  Uyku: derin uyku, TTP223 (GPIO2) ext0 ile uyandırır. Kamera PWDN'de, flaş ve amfi kapalı tutulur.
// =====================================================================================
void uyu() {
  kayitBitir("UYKU"); cikisKapat(); mikKapat(); kameraKapat(); led(false);
  NimBLEDevice::deinit(true);
  uint32_t t = millis();                            // parmak hâlâ değiyorsa hemen uyanmasın
  while (digitalRead(DOKUN) && millis() - t < 3000) delay(10);
  gpio_hold_en((gpio_num_t)CAM_PWDN);               // kamera güç kesmede kalsın (RTC pini)
  digitalWrite(FLAS, LOW); gpio_hold_en((gpio_num_t)FLAS);
  digitalWrite(AMFI_SD, LOW); gpio_hold_en((gpio_num_t)AMFI_SD);
  gpio_deep_sleep_hold_en();                        // dijital pinler (GPIO3) uykuda da tutulsun
  rtc_gpio_isolate(GPIO_NUM_12);                    // GPIO12 (pil bölücü): uykuda pad ayrılsın
  esp_sleep_enable_ext0_wakeup((gpio_num_t)DOKUN, 1);
  G("uyku\n");
#if HATA_AYIKLA
  Serial.flush();
#endif
  esp_deep_sleep_start();
}

// ---------------- dokunma hareketleri ----------------
bool uyanmaDokunusu = false;                        // uyandıran dokunuş hareket sayılmaz
void dokunmaDongu() {
  static bool onceki = false; static uint32_t basildi = 0, sonBirakma = 0; static int sayi = 0; static bool uzun = false;
  bool simdi = digitalRead(DOKUN);
  uint32_t t = millis();
  if (uyanmaDokunusu) { if (!simdi) uyanmaDokunusu = false; onceki = false; return; }
  if (simdi && !onceki) { basildi = t; uzun = false; sonEtkinlik = t; }
  if (simdi && !uzun && t - basildi > 350) { uzun = true; sayi = 0; kayitBaslat(); }
  if (!simdi && onceki) {
    if (uzun) kayitBitir("BIRAKTI");
    else { sayi++; sonBirakma = t; }
  }
  if (!simdi && sayi > 0 && t - sonBirakma > 320) {
    int n = min(sayi, 3);
    if (fotoDokun && n == fotoDokun && fotoAbone && bagli) { fotoIstek = FOTO_VGA; fotoDokunla = true; }
    else gonder("DOKUN:" + String(n));
    sayi = 0;
  }
  onceki = simdi;
}

void setup() {
  // pinleri önce güvenli duruma al, sonra uykudan kalan tutmaları bırak
  pinMode(CAM_PWDN, OUTPUT); digitalWrite(CAM_PWDN, HIGH);
  pinMode(FLAS, OUTPUT); digitalWrite(FLAS, LOW);
  gpio_hold_dis((gpio_num_t)CAM_PWDN); gpio_hold_dis((gpio_num_t)FLAS);
  gpio_hold_dis((gpio_num_t)AMFI_SD); gpio_deep_sleep_hold_dis();
  rtc_gpio_hold_dis(GPIO_NUM_12); rtc_gpio_deinit(GPIO_NUM_12);
  bool dokunarakUyandi = esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_EXT0;
  if (dokunarakUyandi) rtc_gpio_deinit((gpio_num_t)DOKUN);

#if HATA_AYIKLA
  Serial.begin(115200);
#else
  esp_log_level_set("*", ESP_LOG_NONE);             // GPIO1 sese ayrıldı; sürücü günlükleri de sussun
#endif
  pinMode(AMFI_SD, OUTPUT); amfi(false);            // UART RX'i GPIO3'ten ayırır
  pinMode(DOKUN, INPUT);
  uyanmaDokunusu = dokunarakUyandi && digitalRead(DOKUN);
  setCpuFrequencyMhz(CPU_BOS);                      // Bluetooth ve ses için yeter, pil daha uzun gider
  pinMode(LED, OUTPUT); led(false);
  pilKur();
  tercih.begin("remi", false);
  sesSeviye = tercih.getInt("ses", 80); mikKazanc = tercih.getInt("mik", 2); uykuAcik = tercih.getBool("uyku", true);
  fotoDokun = tercih.getInt("fdok", 0);   // telefon her bağlanışta FOTODOKUN:<n> gönderir

  if (!cikisKur()) G("ses çıkışı kurulamadı\n");
  if (!mikKur()) G("mikrofon kurulamadı\n");
  G("Remi Gözlük %s, PSRAM %s, pil %d mV\n", SURUM, psramFound() ? "var" : "YOK", pilOku());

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
  fotoKar = s->createCharacteristic(FOTO_UUID, NIMBLE_PROPERTY::NOTIFY);
  fotoKar->setCallbacks(new FotoCB());
  NimBLEAdvertising *rek = NimBLEDevice::getAdvertising();
  rek->setName("Remi Gozluk");
  rek->addServiceUUID(SERVIS_UUID);
  rek->enableScanResponse(true);
  rek->start();
  bip(4);
  sonEtkinlik = millis();
}

// MTU pazarlığı: telefon istemezse gözlük ister (247'yi NimBLEDevice::setMTU ile önerdik).
void mtuDongu() {
  if (!bagli || mtuIstendi || millis() - baglandiMs < 800) return;
  mtuIstendi = true;
  uint16_t mtu = sunucu->getPeerMTU(baglantiNo);
  if (mtu < 247) { int rc = ble_gattc_exchange_mtu(baglantiNo, nullptr, nullptr); G("mtu iste: %u → rc %d\n", mtu, rc); (void)rc; }
}

void loop() {
  static bool oncekiBagli = false; static uint32_t sonDurum = 0;
  dokunmaDongu();
  while (satirOku != satirYaz) { String s = String(satirlar[satirOku]); satirOku = (satirOku + 1) % 8; komutIsle(s); }
  if (fotoIstek >= 0) { FotoBoyut b = (FotoBoyut)fotoIstek; fotoIstek = -1; fotoIsle(b, fotoDokunla); fotoDokunla = false; }
  if (bagli && !oncekiBagli) { delay(400); durumGonder(); bip(2); }
  oncekiBagli = bagli;
  mtuDongu();
  if (kip == KAYIT) kayitDongu();
  else if (kip == CALMA) calmaDongu();
  else delay(10);
  if (bagli && millis() - sonDurum > 60000) { sonDurum = millis(); durumGonder(); }
  if (kip != BOS || bagli) sonEtkinlik = millis();
  if (uykuAcik && !bagli && kip == BOS && millis() - sonEtkinlik > UYKU_MS) uyu();   // 10 dk bağlantısız: uyu
}
