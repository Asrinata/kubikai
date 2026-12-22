// =====================================================================================
//  Remi Gözlük v3 — kameralı, ekransız akıllı gözlük yazılımı (LilyGO T-Micro32 Plus)
//
//  Donanım:  ESP32-PICO-V3-02 (8 MB flash + 2 MB PSRAM)  ·  OV2640  ·  ICS-43434 mikrofon + NS4168 amfi (tek I2S)
//            3'lü kaydırmalı dokunma + takınca algılama (ESP32'nin kendi dokunma birimi)  ·  LiPo, 100k/100k ölçüm
//  Ortak plan (pinler, güç, protokol): gozluk/KAMERA_PLAN.md
//
//  Telefonla iki bağlantı:
//   1. Bluetooth LE (Remi uygulaması): ses 16 kHz IMA-ADPCM, komutlar, fotoğraf. UUID'ler ve satırlar eskisiyle aynı,
//      eski uygulama değişmeden çalışır.
//   2. Klasik Bluetooth (KLASIK_BT=1): telefonun gözünde kulaklık. Müzik (A2DP + AVRCP) ve arama (HFP).
//
//  Dokunma:  basılı tut = konuş  ·  1/2/3 dokunuş = telefona bildirilir  ·  kaydır = o an çalanın sesi
//            Gelen arama: 1 dokunuş aç, 2 dokunuş reddet. Aramada: 2 dokunuş kapat.
//
//  Derleme:  arduino-cli compile --fqbn esp32:esp32:esp32:PSRAM=enabled,FlashSize=8M,FlashMode=dio,PartitionScheme=default_8MB
//                gozluk/RemiGozlukCam        (kısası: sh gozluk/RemiGozlukCam/derle.sh ; Arduino ESP32 çekirdeği 3.3.13; ek kütüphane gerekmez)
//  eFuse yakan hiçbir komut bu yazılımda YOKTUR. Yükleme ve ilk açılış: README.md
// =====================================================================================
#include <Arduino.h>
#include <Preferences.h>
#include <atomic>
#include "esp32-hal-bt.h"
#include "esp_bt.h"
#include "esp_bt_main.h"
#include "esp_gap_ble_api.h"
#include "esp_gatts_api.h"
#include "esp_gatt_common_api.h"
#include "esp_sleep.h"
#include "esp_timer.h"
#include "esp_heap_caps.h"
#include "esp_camera.h"
#include "driver/i2s_std.h"
#include "driver/gpio.h"
#include "driver/touch_sens.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "remi_cekirdek.h"

// Müzik ve arama. 0 ile derlenirse yalnız BLE kalır (bellek karşılaştırması ve sorun ayıklama için).
#ifndef KLASIK_BT
#define KLASIK_BT 1
#endif
#if KLASIK_BT
#include "esp_gap_bt_api.h"
#include "esp_a2dp_api.h"
#include "esp_avrc_api.h"
#include "esp_hf_client_api.h"
#endif

using namespace remi;

enum Kaynak { K_YOK, K_REMI, K_MUZIK, K_ARAMA };     // I2S'in o anki sahibi

#define SURUM "t1"
const char *AD = "Remi Gozluk";

#ifndef HATA_AYIKLA                                 // 1: seri günlük (115200) TX=1. Ses pinleriyle çakışmaz.
#define HATA_AYIKLA 0
#endif
#if HATA_AYIKLA
#define G(...) Serial.printf(__VA_ARGS__)
#else
#define G(...) do {} while (0)
#endif

// Çekirdek, kullanılmayan Bluetooth belleğini açılışta geri alır; hangilerini kullandığımızı bildiriyoruz.
extern "C" bool bleInUse(void) { return true; }
extern "C" bool btClassicInUse(void) { return KLASIK_BT; }

// ---------------- pinler (KAMERA_PLAN.md bölüm 2) ----------------
// !!! PCB onaylayana kadar bu iki satır tek değişecek yerdir. PCB'nin ilk çiziminde ikisi TERSTİ (mikrofon 0, amfi 7).
//     IO0 açılış pini: mikrofon çıkışı orayı düşük tutarsa kart yükleme kipinde takılır, o yüzden amfi girişi orada.
const int MIK_SD = 7;                               // mikrofon veri çıkışı → ESP32 (SOL kanal)
const int AMFI_DIN = 0;                             // ESP32 → amfi veri girişi (SAĞ kanal)

const int I2S_BCK = 8, I2S_WS = 15;
const int AMFI_CTRL = 4;                            // yüksek = açık (sağ kanal), düşük = kapalı
const int KAM_EN = 2;                               // (100k aşağı çekmeli) yüksek = kamera beslemesi açık. Uyarı LED'i aynı hatta: yazılım söndüremez
const int PIL = 35;                                 // ADC1_CH7, 100k/100k bölücü
const int PIL_UST_K = 100, PIL_ALT_K = 100;
// dokunma: ön 27 (T7), orta 12 (T5), arka 33 (T8), takınca 14 (T6)
const int PED_KANAL[4] = {7, 5, 8, 6};
// kamera (PWDN ve RESET pini yok)
const int CAM_XCLK = 26, CAM_SIOD = 25, CAM_SIOC = 21, CAM_PCLK = 5, CAM_VSYNC = 13, CAM_HREF = 37;
const int CAM_Y2 = 20, CAM_Y3 = 32, CAM_Y4 = 39, CAM_Y5 = 19, CAM_Y6 = 38, CAM_Y7 = 22, CAM_Y8 = 34, CAM_Y9 = 36;

const int ORNEK = 16000;                            // Remi konuşması
const int PAKET_ORNEK = 480;                        // 30 ms: 240 bayt ADPCM + 4 bayt başlık
const uint32_t KAYIT_MAX_MS = 20000, UYKU_MS = 10UL * 60 * 1000, FOTO_ZAMAN_MS = 20000, PARCA_ZAMAN_MS = 3500;
const uint32_t ESLESME_MS = 120000;                 // ESLES komutundan sonra görünür kalma süresi
const uint32_t PIL_NOBET_MS = 10000;                // düşük pil denetimi aralığı (eşikler: remi_cekirdek.h)
// 80 ↔ 160 aynı PLL'den (320 MHz) bölünür, geçiş radyoyu etkilemez. 240 başka PLL ister: Bluetooth açıkken KULLANMA.
const int CPU_BOS = 80, CPU_IS = 160;

Preferences tercih;
bool uykuAcik = true;                               // uygulamadan kapatılabilir (UYKU:0)
int sesSeviye = 80, mikKazanc = 2, fotoDokun = 0;   // Remi sesi 0..100 ; mikrofon 0..4 (her adım ×2) ; 0 = kapalı
uint32_t sonEtkinlik = 0;

enum Kip { BOS, KAYIT, CALMA };
volatile Kip kip = BOS;

// Bluetooth durumu (geri çağrılar yazar, loop okur)
volatile bool bagli = false, kontrolAbone = false, sesAbone = false, fotoAbone = false;
volatile uint16_t baglantiNo = 0, mtuBoy = 23;
volatile bool a2dpBagli = false, hfpBagli = false, muzikAkiyor = false, gelenArama = false, aramaVar = false, calDur = false;
volatile int muzikHz = 44100, muzikKanal = 2, aramaHz = 0;   // aramaHz: 0 = arama sesi yok, 8000 CVSD, 16000 mSBC
volatile int medyaSes = 90, aramaSes = 12;          // müzik 0..127 (AVRCP), arama 0..15 (HFP)

void uyu();
void gonder(const String &satir);

// ---------------- telefondan gelen Remi sesi (halka tampon, paket olarak) ----------------
const int HALKA = 96;                               // ~2.9 sn
uint8_t (*halka)[244] = nullptr; uint16_t halkaBoy[HALKA];   // 23 KB: PSRAM'de
volatile int yazI = 0, okuI = 0;
volatile bool akisBitti = false;
int halkaDolu() { return (yazI - okuI + HALKA) % HALKA; }
void halkaBosalt() { okuI = yazI; }                 // yalnız loop çağırır (okuyan taraf)

// =====================================================================================
//  Ses: tek I2S (I2S1), çift yönlü. I2S0'ı kamera kullanır. Mikrofon ve amfi aynı BCK/WS'i paylaşır.
//  32 bit stereo yuva: mikrofon SOL'dan okunur, hoparlör örneği iki yuvaya da yazılır (amfi SAĞ'ı dinler).
//
//  I2S'in bir anda tek sahibi olur: Remi (loop yazar/okur), müzik ya da arama (ses görevi yazar/okur).
//  Sahibi yalnız loop değiştirir: önce ses görevi durdurulur, saat değişir, sonra yeni sahip başlar.
// =====================================================================================
i2s_chan_handle_t txK = nullptr, rxK = nullptr;
bool i2sAcik = false; int i2sHz = 0;
volatile Kaynak kaynak = K_YOK;                     // Bluetooth görevi de okur
volatile int pompaIstek = K_YOK, pompaDurum = K_YOK;
TaskHandle_t sesGoreviH = nullptr;

const int BLOK = 128, DMA_BLOK = 6;                 // 6 × 128 × 8 bayt = 6 KB (her yön). 16 kHz'te 48 ms, 48 kHz'te 16 ms
int32_t cerceve[2 * BLOK];                          // I2S çerçeveleri (yalnız o anki sahip kullanır)
MikSuzgec mikSuzgec;

const uint32_t MUZIK_HALKA = 16384, ARAMA_HALKA = 4096;   // örnek; PSRAM'de 32 KB + 2 × 8 KB
PcmHalka muzikH, aramaGelen, aramaGiden;

void amfi(bool acik) { digitalWrite(AMFI_CTRL, acik ? HIGH : LOW); }

bool sesKur() {
  i2s_chan_config_t cc = {};
  cc.id = I2S_NUM_1; cc.role = I2S_ROLE_MASTER; cc.dma_desc_num = DMA_BLOK; cc.dma_frame_num = BLOK; cc.auto_clear = true;
  if (i2s_new_channel(&cc, &txK, &rxK) != ESP_OK) return false;
  i2s_std_config_t sc = {};
  sc.clk_cfg.sample_rate_hz = ORNEK; sc.clk_cfg.clk_src = I2S_CLK_SRC_DEFAULT; sc.clk_cfg.mclk_multiple = I2S_MCLK_MULTIPLE_256;
  sc.slot_cfg.data_bit_width = I2S_DATA_BIT_WIDTH_32BIT; sc.slot_cfg.slot_bit_width = I2S_SLOT_BIT_WIDTH_AUTO;
  sc.slot_cfg.slot_mode = I2S_SLOT_MODE_STEREO; sc.slot_cfg.slot_mask = I2S_STD_SLOT_BOTH;
  sc.slot_cfg.ws_width = 32; sc.slot_cfg.ws_pol = false; sc.slot_cfg.bit_shift = true; sc.slot_cfg.msb_right = false;
  sc.gpio_cfg.mclk = I2S_GPIO_UNUSED; sc.gpio_cfg.bclk = (gpio_num_t)I2S_BCK; sc.gpio_cfg.ws = (gpio_num_t)I2S_WS;
  sc.gpio_cfg.dout = (gpio_num_t)AMFI_DIN; sc.gpio_cfg.din = (gpio_num_t)MIK_SD;
  if (i2s_channel_init_std_mode(txK, &sc) != ESP_OK || i2s_channel_init_std_mode(rxK, &sc) != ESP_OK) return false;
  i2sHz = ORNEK;
  return true;
}

void i2sKapat() {
  amfi(false);                                      // önce amfi: saat kesilirken "pıt" sesi çıkmasın
  if (!i2sAcik) return;
  delay(3);
  i2s_channel_disable(txK); i2s_channel_disable(rxK); i2sAcik = false;
}
bool i2sAc(int hz) {
  if (!txK || !rxK) return false;
  if (i2sAcik && i2sHz == hz) return true;
  i2sKapat();
  if (i2sHz != hz) {
    i2s_std_clk_config_t kc = {};
    kc.sample_rate_hz = (uint32_t)hz; kc.clk_src = I2S_CLK_SRC_DEFAULT; kc.mclk_multiple = I2S_MCLK_MULTIPLE_256;
    if (i2s_channel_reconfig_std_clock(txK, &kc) != ESP_OK || i2s_channel_reconfig_std_clock(rxK, &kc) != ESP_OK) return false;
    i2sHz = hz;
  }
  if (i2s_channel_enable(txK) != ESP_OK) return false;
  if (i2s_channel_enable(rxK) != ESP_OK) { i2s_channel_disable(txK); return false; }
  i2sAcik = true;
  return true;
}

// n örneği hoparlöre yazar (DMA doluysa bekler). kazanc: 256 = tam ses.
void hoparlorYaz(const int16_t *pcm, int n, int kazanc) {
  for (int i = 0; i < n;) {
    int k = min(BLOK, n - i);
    for (int j = 0; j < k; j++) cerceve[2 * j] = cerceve[2 * j + 1] = ((int32_t)pcm[i + j] * kazanc) * 256;   // 16 bit → üst 16 bit
    size_t yazildi = 0;
    if (i2s_channel_write(txK, cerceve, k * 8, &yazildi, 100) != ESP_OK) return;
    i += k;
  }
}
// Mikrofondan n örneğe kadar okur (n ≤ BLOK). Döner: örnek sayısı.
int mikrofonOku(int16_t *pcm, int n, uint32_t bekleMs) {
  size_t okunan = 0;
  if (i2s_channel_read(rxK, cerceve, n * 8, &okunan, bekleMs) != ESP_OK && okunan == 0) return 0;
  int k = (int)(okunan / 8);
  for (int i = 0; i < k; i++) pcm[i] = mikSuzgec.isle(cerceve[2 * i], mikKazanc);
  return k;
}
void mikrofonBosalt() {                             // DMA'da bekleyen eski sesi at (bip sesi kayda girmesin)
  size_t n = 0; for (int i = 0; i < 2 * DMA_BLOK && i2s_channel_read(rxK, cerceve, sizeof(cerceve), &n, 0) == ESP_OK; i++) {}
  mikSuzgec = MikSuzgec();
}
void hoparlorBitir() { delay(DMA_BLOK * BLOK * 1000 / i2sHz + 2); }   // DMA'daki son örnekler de çalınsın

// Müzik ve arama: loop fotoğraf gönderirken bile ses kesilmesin diye ayrı görev (çekirdek 1; Bluetooth çekirdek 0'da).
void sesGorevi(void *) {
  static int16_t b[BLOK + 1];
  int k = K_YOK; bool biriktir = true;
  for (;;) {
    int istek = pompaIstek;
    if (istek != k) {
      k = istek; biriktir = true;
      if (k == K_MUZIK) muzikH.bosalt();
      if (k == K_ARAMA) { aramaGelen.bosalt(); mikrofonBosalt(); }
      pompaDurum = k;
    }
    if (k == K_YOK) { ulTaskNotifyTake(pdTRUE, portMAX_DELAY); continue; }

    PcmHalka &h = k == K_MUZIK ? muzikH : aramaGelen;
    uint32_t hedef = k == K_MUZIK ? (uint32_t)i2sHz * 15 / 100 : (uint32_t)i2sHz * 3 / 100;   // 150 ms / 30 ms
    if (k == K_ARAMA) {                             // döngünün hızını mikrofon belirler
      int n = mikrofonOku(b, BLOK, 50);
      if (n > 0) aramaGiden.yaz(b, n);
      else vTaskDelay(1);
    }
    uint32_t dolu = h.dolu();
    if (biriktir && dolu < hedef) { if (k == K_MUZIK) vTaskDelay(pdMS_TO_TICKS(5)); continue; }
    biriktir = false;
    int f = kaymaDuzelt(dolu, hedef);
    int n = (int)h.oku(b, BLOK + f);
    if (n < BLOK) {                                 // −1: son örneği yinele. Daha azsa kesinti: sıfırla ve yeniden biriktir
      if (n < BLOK - 1) biriktir = true;
      int16_t son = n == BLOK - 1 ? b[n - 1] : 0;
      for (; n < BLOK; n++) b[n] = son;
    }
    int m = medyaSes;
    hoparlorYaz(b, BLOK, k == K_MUZIK ? m * m * 256 / (127 * 127) : (aramaSes + 1) * 16);
  }
}

void pompaAyarla(int k) {
  if (pompaDurum == k) return;
  pompaIstek = k; xTaskNotifyGive(sesGoreviH);
  while (pompaDurum != k) delay(1);
}
// I2S'in sahibini değiştirir (yalnız loop görevinden). Döner: ses hazır mı.
bool sesSec(Kaynak k, int hz) {
  if (k == kaynak && (k == K_YOK || (i2sAcik && i2sHz == hz))) return true;
  pompaAyarla(K_YOK);
  if (k == K_YOK) { i2sKapat(); kaynak = k; return true; }
  if (!i2sAc(hz)) { i2sKapat(); kaynak = K_YOK; return false; }
  kaynak = k;
  if (k != K_REMI) { delay(5); amfi(true); pompaAyarla(k); }   // Remi'de amfiyi yalnız çalarken açarız
  return true;
}
// Remi'nin hoparlörünü hazırlar. Aramada false: arama sesi kesilmez.
bool remiHoparlor() {
  if (aramaHz || !sesSec(K_REMI, ORNEK)) return false;
  if (!digitalRead(AMFI_CTRL)) { delay(5); amfi(true); delay(10); }
  return true;
}

// Boşta kalınca sesin sahibini seçer: arama > Remi > müzik > kapalı.
void sesYonet() {
  if (kip != BOS) return;                           // Remi kendi yönetir (arama başlayınca loop onu keser)
  if (aramaHz) sesSec(K_ARAMA, aramaHz);
  else if (muzikAkiyor) sesSec(K_MUZIK, muzikHz);
  else sesSec(K_YOK, 0);
}

// kısa sesler: 1 dinliyorum, 2 tamam, 3 hata, 4 bağlandı, 5 kapanıyor
void bip(int tur) {
  static const int16_t notalar[6][3] = {{0,0,0},{880,1320,0},{1320,0,0},{330,220,0},{660,880,1320},{880,660,440}};
  if (kip == KAYIT || !remiHoparlor()) return;
  int16_t tampon[160];
  for (int n = 0; n < 3 && notalar[tur][n]; n++) {
    float f = notalar[tur][n], faz = 0;
    for (int blok = 0; blok < 12; blok++) {           // 12 × 10 ms
      for (int i = 0; i < 160; i++) {
        float zarf = min(1.0f, min((blok * 160 + i) / 160.0f, (12 * 160 - (blok * 160 + i)) / 320.0f));
        tampon[i] = (int16_t)(sinf(faz) * 9000 * zarf); faz += 2 * PI * f / ORNEK;
      }
      hoparlorYaz(tampon, 160, sesSeviye * 256 / 100);
    }
  }
  hoparlorBitir();
  if (kip != CALMA) amfi(false);                    // I2S'i sesYonet kapatır
}

// =====================================================================================
//  Bluetooth LE: Bluedroid GATT sunucusu. (NimBLE klasik Bluetooth ile birlikte çalışmaz.)
// =====================================================================================
#define REMI_UUID(n) {0x00, 0x6b, 0x75, 0x6c, 0x7a, 0x6f, 0x67, 0x2d, 0x69, 0x6d, 0x65, 0x72, n, 0x00, 0x3a, 0x5e}
static const uint8_t U_SERVIS[16]  = REMI_UUID(0x01);   // 5e3a0001-7265-6d69-2d67-6f7a6c756b00
static const uint8_t U_KONTROL[16] = REMI_UUID(0x02);   // metin satırları (iki yön)
static const uint8_t U_SES_UP[16]  = REMI_UUID(0x03);   // mikrofon → telefon (notify)
static const uint8_t U_SES_DN[16]  = REMI_UUID(0x04);   // telefon → hoparlör (write no response)
static const uint8_t U_FOTO[16]    = REMI_UUID(0x05);   // fotoğraf parçaları (notify)

static const uint16_t U_BIRINCIL = ESP_GATT_UUID_PRI_SERVICE, U_KAR = ESP_GATT_UUID_CHAR_DECLARE, U_CCC = ESP_GATT_UUID_CHAR_CLIENT_CONFIG;
static const uint8_t OZ_KONTROL = ESP_GATT_CHAR_PROP_BIT_WRITE | ESP_GATT_CHAR_PROP_BIT_NOTIFY;
static const uint8_t OZ_NOTIFY = ESP_GATT_CHAR_PROP_BIT_NOTIFY, OZ_YAZ = ESP_GATT_CHAR_PROP_BIT_WRITE_NR;
static uint8_t cccBos[2] = {0, 0};

enum { A_SRV, A_KON_D, A_KON, A_KON_C, A_UP_D, A_UP, A_UP_C, A_DN_D, A_DN, A_FO_D, A_FO, A_FO_C, A_SAYI };
#define OZNITELIK16(uuid, izin, enCok, boy, deger) \
  {{ESP_GATT_AUTO_RSP}, {ESP_UUID_LEN_16, (uint8_t *)&uuid, izin, enCok, boy, (uint8_t *)deger}}
#define OZNITELIK128(uuid, izin) {{ESP_GATT_AUTO_RSP}, {ESP_UUID_LEN_128, (uint8_t *)uuid, izin, 244, 0, nullptr}}
#define CCC OZNITELIK16(U_CCC, ESP_GATT_PERM_READ | ESP_GATT_PERM_WRITE, 2, 2, cccBos)
static const esp_gatts_attr_db_t TABLO[A_SAYI] = {
  OZNITELIK16(U_BIRINCIL, ESP_GATT_PERM_READ, 16, 16, U_SERVIS),
  OZNITELIK16(U_KAR, ESP_GATT_PERM_READ, 1, 1, &OZ_KONTROL), OZNITELIK128(U_KONTROL, ESP_GATT_PERM_WRITE), CCC,
  OZNITELIK16(U_KAR, ESP_GATT_PERM_READ, 1, 1, &OZ_NOTIFY), OZNITELIK128(U_SES_UP, 0), CCC,
  OZNITELIK16(U_KAR, ESP_GATT_PERM_READ, 1, 1, &OZ_YAZ), OZNITELIK128(U_SES_DN, ESP_GATT_PERM_WRITE),
  OZNITELIK16(U_KAR, ESP_GATT_PERM_READ, 1, 1, &OZ_NOTIFY), OZNITELIK128(U_FOTO, 0), CCC,
};
static uint16_t tutamak[A_SAYI];
static esp_gatt_if_t gattIf = ESP_GATT_IF_NONE;
static esp_bd_addr_t bleAdres;
static volatile bool bleKapaniyor = false;

// Gönderilip yığından henüz onayı (CONF) dönmemiş bildirimler. Pencere, Bluedroid kuyruğunun RAM'i doldurmasını önler.
static std::atomic<int> yoldaki{0};
const int PENCERE = 8;

bool bildir(int oz, const uint8_t *veri, size_t n) {
  if (!bagli || yoldaki.load() >= PENCERE) return false;
  yoldaki++;
  if (esp_ble_gatts_send_indicate(gattIf, baglantiNo, tutamak[oz], (uint16_t)n, (uint8_t *)veri, false) == ESP_OK) return true;
  yoldaki--;
  return false;
}
void gonder(const String &satir) {
  uint32_t t = millis();
  while (bagli && kontrolAbone && !bildir(A_KON, (const uint8_t *)satir.c_str(), satir.length()) && millis() - t < 300) delay(2);
}

// telefondan gelen komut satırları: küçük kuyruk (Bluetooth görevinden loop'a)
char satirlar[8][128]; volatile int satirYaz = 0, satirOku = 0;

static esp_ble_adv_params_t reklam = {
  .adv_int_min = 0x40, .adv_int_max = 0x80,         // 40–80 ms
  .adv_type = ADV_TYPE_IND, .own_addr_type = BLE_ADDR_TYPE_PUBLIC, .peer_addr = {}, .peer_addr_type = BLE_ADDR_TYPE_PUBLIC,
  .channel_map = ADV_CHNL_ALL, .adv_filter_policy = ADV_FILTER_ALLOW_SCAN_ANY_CON_ANY};

static void gapBle(esp_gap_ble_cb_event_t o, esp_ble_gap_cb_param_t *) {
  static int hazir = 0;
  if (o == ESP_GAP_BLE_ADV_DATA_RAW_SET_COMPLETE_EVT) hazir |= 1;
  else if (o == ESP_GAP_BLE_SCAN_RSP_DATA_RAW_SET_COMPLETE_EVT) hazir |= 2;
  else return;
  if (hazir == 3) esp_ble_gap_start_advertising(&reklam);
}

static void reklamVerisi() {
  uint8_t r[21] = {2, ESP_BLE_AD_TYPE_FLAG, ESP_BLE_ADV_FLAG_GEN_DISC | (KLASIK_BT ? 0 : ESP_BLE_ADV_FLAG_BREDR_NOT_SPT),
                   17, ESP_BLE_AD_TYPE_128SRV_CMPL};
  memcpy(r + 5, U_SERVIS, 16);
  uint8_t y[31]; size_t n = strlen(AD);
  y[0] = (uint8_t)(n + 1); y[1] = ESP_BLE_AD_TYPE_NAME_CMPL; memcpy(y + 2, AD, n);
  esp_ble_gap_config_adv_data_raw(r, sizeof(r));
  esp_ble_gap_config_scan_rsp_data_raw(y, n + 2);
}

// Müzik ya da arama varken BLE radyoyu seyrek kullansın (30–50 ms); yoksa Remi sesi ve fotoğraf için 7.5–15 ms.
static void bleHiz(bool hizli) {
  esp_ble_conn_update_params_t p = {};
  memcpy(p.bda, bleAdres, sizeof(p.bda));
  p.min_int = hizli ? 6 : 24; p.max_int = hizli ? 12 : 40; p.latency = 0; p.timeout = 300;
  esp_ble_gap_update_conn_params(&p);
}

static void gattYazildi(uint16_t h, const uint8_t *v, uint16_t n) {
  if (h == tutamak[A_KON]) {
    int sonraki = (satirYaz + 1) % 8; if (sonraki == satirOku) return;   // kuyruk dolu
    size_t k = min((size_t)127, (size_t)n);
    memcpy(satirlar[satirYaz], v, k); satirlar[satirYaz][k] = 0;
    satirYaz = sonraki;
  } else if (h == tutamak[A_DN]) {
    if (n < 5 || n > 244 || !halka) return;
    int sonraki = (yazI + 1) % HALKA;
    if (sonraki != okuI) { memcpy(halka[yazI], v, n); halkaBoy[yazI] = n; yazI = sonraki; }
  } else if (n == 2) {
    bool acik = v[0] & 1;
    if (h == tutamak[A_KON_C]) kontrolAbone = acik;
    else if (h == tutamak[A_UP_C]) sesAbone = acik;
    else if (h == tutamak[A_FO_C]) fotoAbone = acik;
  }
}

static void abonelikSil() { kontrolAbone = false; sesAbone = false; fotoAbone = false; }

static void gattBle(esp_gatts_cb_event_t o, esp_gatt_if_t ifc, esp_ble_gatts_cb_param_t *p) {
  switch (o) {
    case ESP_GATTS_REG_EVT:
      gattIf = ifc;
      esp_ble_gatts_create_attr_tab(TABLO, ifc, A_SAYI, 0);
      break;
    case ESP_GATTS_CREAT_ATTR_TAB_EVT:
      if (p->add_attr_tab.status != ESP_GATT_OK || p->add_attr_tab.num_handle != A_SAYI) { G("gatt: tablo kurulamadı\n"); break; }
      memcpy(tutamak, p->add_attr_tab.handles, sizeof(tutamak));
      esp_ble_gatts_start_service(tutamak[A_SRV]);
      reklamVerisi();
      break;
    case ESP_GATTS_CONNECT_EVT:
      memcpy(bleAdres, p->connect.remote_bda, sizeof(bleAdres));
      baglantiNo = p->connect.conn_id; mtuBoy = 23; yoldaki = 0;
      abonelikSil();
      bagli = true;
      bleHiz(true);
      esp_ble_gap_set_pkt_data_len(bleAdres, 251);  // BLE 4.2 DLE: 247'lik paket tek radyo çerçevesine sığsın
      break;
    case ESP_GATTS_DISCONNECT_EVT:
      bagli = false; abonelikSil(); yoldaki = 0;
      for (int i : {A_KON_C, A_UP_C, A_FO_C}) esp_ble_gatts_set_attr_value(tutamak[i], 2, cccBos);   // abonelik yeni bağlantıya taşmasın
      if (!bleKapaniyor) esp_ble_gap_start_advertising(&reklam);
      break;
    case ESP_GATTS_MTU_EVT: mtuBoy = p->mtu.mtu; G("mtu: %u\n", p->mtu.mtu); break;
    case ESP_GATTS_CONF_EVT: if (yoldaki.load() > 0) yoldaki--; break;
    case ESP_GATTS_WRITE_EVT: if (!p->write.is_prep) gattYazildi(p->write.handle, p->write.value, p->write.len); break;
    default: break;
  }
}

// =====================================================================================
//  Klasik Bluetooth: müzik (A2DP alıcı + AVRCP) ve arama (HFP eller serbest)
// =====================================================================================
volatile uint32_t eslesmeBitis = 0; volatile bool esleme = false;   // görünür müyüz
bool muzikDurdurduk = false, cevapBekle = false;    // Remi için müziği biz duraklattık; bitince sürdüreceğiz
uint32_t remiSon = 0;

#if KLASIK_BT
static esp_bd_addr_t esliler[5]; static int esliSayi = 0;   // eşleşme kipi dışında yeni cihaz kabul edilmez
static volatile bool sesBildirIste = false, disAriyor = false;   // disAriyor: giden arama çalıyor
static uint8_t avrcEtiket = 0;

static void esliOku() { int n = 5; if (esp_bt_gap_get_bond_device_list(&n, esliler) != ESP_OK) n = 0; esliSayi = min(n, 5); }
static void gorunur(bool acik) {
  esleme = acik;
  esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, acik ? ESP_BT_GENERAL_DISCOVERABLE : ESP_BT_NON_DISCOVERABLE);
}

static void gapKlasik(esp_bt_gap_cb_event_t o, esp_bt_gap_cb_param_t *p) {
  if (o == ESP_BT_GAP_CFM_REQ_EVT) esp_bt_gap_ssp_confirm_reply(p->cfm_req.bda, esleme);
  else if (o == ESP_BT_GAP_AUTH_CMPL_EVT && p->auth_cmpl.stat == ESP_BT_STATUS_SUCCESS) {
    bool taniyor = false;
    for (int i = 0; i < esliSayi; i++) if (!memcmp(esliler[i], p->auth_cmpl.bda, 6)) taniyor = true;
    if (taniyor) return;
    if (!esleme) { esp_bt_gap_remove_bond_device(p->auth_cmpl.bda); G("klasik: izinsiz eşleşme silindi\n"); return; }
    esliOku(); gorunur(false);
  }
}

// PCM kod çözülmüş gelir (SBC çözücü Bluedroid'de); mono yapılıp PSRAM halkasına yazılır.
static void muzikVeri(const uint8_t *v, uint32_t n) {
  if (kaynak == K_MUZIK) muzikH.yaz((const int16_t *)v, n / (2 * muzikKanal), muzikKanal);
}
static void a2dpOlay(esp_a2d_cb_event_t o, esp_a2d_cb_param_t *p) {
  if (o == ESP_A2D_CONNECTION_STATE_EVT) {
    a2dpBagli = p->conn_stat.state == ESP_A2D_CONNECTION_STATE_CONNECTED;
    if (!a2dpBagli) muzikAkiyor = false;
  } else if (o == ESP_A2D_AUDIO_STATE_EVT) muzikAkiyor = p->audio_stat.state == ESP_A2D_AUDIO_STATE_STARTED;
  else if (o == ESP_A2D_AUDIO_CFG_EVT && p->audio_cfg.mcc.type == ESP_A2D_MCT_SBC) {
    int f = p->audio_cfg.mcc.cie.sbc_info.samp_freq;
    muzikHz = f & ESP_A2D_SBC_CIE_SF_48K ? 48000 : f & ESP_A2D_SBC_CIE_SF_32K ? 32000 : f & ESP_A2D_SBC_CIE_SF_16K ? 16000 : 44100;
    muzikKanal = p->audio_cfg.mcc.cie.sbc_info.ch_mode & ESP_A2D_SBC_CIE_CH_MODE_MONO ? 1 : 2;
  }
}
static void avrcCt(esp_avrc_ct_cb_event_t, esp_avrc_ct_cb_param_t *) {}
static void avrcTg(esp_avrc_tg_cb_event_t o, esp_avrc_tg_cb_param_t *p) {
  if (o == ESP_AVRC_TG_SET_ABSOLUTE_VOLUME_CMD_EVT) medyaSes = p->set_abs_vol.volume & 0x7F;
  else if (o == ESP_AVRC_TG_REGISTER_NOTIFICATION_EVT && p->reg_ntf.event_id == ESP_AVRC_RN_VOLUME_CHANGE) {
    esp_avrc_rn_param_t r = {}; r.volume = (uint8_t)medyaSes;
    esp_avrc_tg_send_rn_rsp(ESP_AVRC_RN_VOLUME_CHANGE, ESP_AVRC_RN_RSP_INTERIM, &r);
    sesBildirIste = true;
  }
}
static void avrcTus(uint8_t tus) {
  if (!a2dpBagli) return;
  avrcEtiket = (avrcEtiket + 1) & 0x0F;
  esp_avrc_ct_send_passthrough_cmd(avrcEtiket, tus, ESP_AVRC_PT_CMD_STATE_PRESSED);
  esp_avrc_ct_send_passthrough_cmd(avrcEtiket, tus, ESP_AVRC_PT_CMD_STATE_RELEASED);
}

static void aramaVeri(const uint8_t *v, uint32_t n) {
  aramaGelen.yaz((const int16_t *)v, n / 2);
  esp_hf_client_outgoing_data_ready();              // gelen her paket için bir giden paket
}
static uint32_t aramaGonder(uint8_t *v, uint32_t n) {
  if (kaynak != K_ARAMA || aramaGiden.dolu() * 2 < n) return 0;
  while (aramaGiden.dolu() > 5 * n / 2) aramaGiden.oku((int16_t *)v, n / 2);   // birikmiş eski sesi at: gecikme büyümesin
  return aramaGiden.oku((int16_t *)v, n / 2) * 2;
}
static void hfpOlay(esp_hf_client_cb_event_t o, esp_hf_client_cb_param_t *p) {
  switch (o) {
    case ESP_HF_CLIENT_CONNECTION_STATE_EVT:
      hfpBagli = p->conn_stat.state == ESP_HF_CLIENT_CONNECTION_STATE_SLC_CONNECTED;
      if (p->conn_stat.state == ESP_HF_CLIENT_CONNECTION_STATE_DISCONNECTED) { gelenArama = false; aramaVar = false; disAriyor = false; aramaHz = 0; }
      break;
    case ESP_HF_CLIENT_AUDIO_STATE_EVT:
      if (p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_CONNECTED) aramaHz = 8000;
      else if (p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_CONNECTED_MSBC) aramaHz = 16000;
      else if (p->audio_stat.state == ESP_HF_CLIENT_AUDIO_STATE_DISCONNECTED) aramaHz = 0;
      break;
    case ESP_HF_CLIENT_CIND_CALL_EVT: aramaVar = p->call.status == ESP_HF_CALL_STATUS_CALL_IN_PROGRESS; break;
    case ESP_HF_CLIENT_CIND_CALL_SETUP_EVT:
      gelenArama = p->call_setup.status == ESP_HF_CALL_SETUP_STATUS_INCOMING;
      disAriyor = p->call_setup.status == ESP_HF_CALL_SETUP_STATUS_OUTGOING_DIALING
                  || p->call_setup.status == ESP_HF_CALL_SETUP_STATUS_OUTGOING_ALERTING;
      break;
    case ESP_HF_CLIENT_RING_IND_EVT: calDur = true; break;   // telefon zili ses olarak göndermiyorsa gözlük çalar
    case ESP_HF_CLIENT_VOLUME_CONTROL_EVT:
      if (p->volume_control.type == ESP_HF_VOLUME_CONTROL_TARGET_SPK) aramaSes = constrain(p->volume_control.volume, 0, 15);
      break;
    default: break;
  }
}

static bool klasikBaslat() {
  esp_bt_gap_register_callback(gapKlasik);
  esp_bt_gap_set_device_name(AD);
  esp_bt_cod_t cod = {};
  cod.major = ESP_BT_COD_MAJOR_DEV_AV; cod.minor = 1; cod.service = ESP_BT_COD_SRVC_AUDIO | ESP_BT_COD_SRVC_RENDERING;   // giyilebilir kulaklık
  esp_bt_gap_set_cod(cod, ESP_BT_INIT_COD);
  esp_bt_io_cap_t io = ESP_BT_IO_CAP_NONE;          // ekran yok: onaysız (just works) eşleşme, yalnız görünür kipteyken
  esp_bt_gap_set_security_param(ESP_BT_SP_IOCAP_MODE, &io, sizeof(io));
  esp_avrc_ct_register_callback(avrcCt);            // AVRCP, A2DP'den önce kurulmalı
  bool tamam = esp_avrc_ct_init() == ESP_OK;
  esp_avrc_tg_register_callback(avrcTg);
  tamam &= esp_avrc_tg_init() == ESP_OK;
  esp_avrc_rn_evt_cap_mask_t olaylar = {};
  esp_avrc_rn_evt_bit_mask_operation(ESP_AVRC_BIT_MASK_OP_SET, &olaylar, ESP_AVRC_RN_VOLUME_CHANGE);
  esp_avrc_tg_set_rn_evt_cap(&olaylar);
  esp_a2d_register_callback(a2dpOlay);
  tamam &= esp_a2d_sink_register_data_callback(muzikVeri) == ESP_OK;
  tamam &= esp_a2d_sink_init() == ESP_OK;
  esp_hf_client_register_callback(hfpOlay);
  tamam &= esp_hf_client_init() == ESP_OK;
  esp_hf_client_register_data_callback(aramaVeri, aramaGonder);
  esliOku();
  gorunur(esliSayi == 0);                           // eşli telefon yoksa kendiliğinden görünür
  return tamam;
}
// Eşli telefona biz bağlanırız (telefonlar kulaklığı kendiliğinden aramaz).
static void klasikBaglan() {
  if (!esliSayi || esleme) return;
  if (!hfpBagli) esp_hf_client_connect(esliler[0]);
  if (!a2dpBagli) esp_a2d_sink_connect(esliler[0]);
}
static void muzikTus(uint8_t tus) { avrcTus(tus); }
#define TUS_CAL ESP_AVRC_PT_CMD_PLAY
#define TUS_DUR ESP_AVRC_PT_CMD_PAUSE
#define TUS_ILERI ESP_AVRC_PT_CMD_FORWARD
#define TUS_GERI ESP_AVRC_PT_CMD_BACKWARD
#else
static const bool disAriyor = false;
static void muzikTus(uint8_t) {}
static void klasikBaglan() {}
#define TUS_CAL 0
#define TUS_DUR 0
#define TUS_ILERI 0
#define TUS_GERI 0
#endif

bool aramadaMi() { return aramaHz || aramaVar || gelenArama || disAriyor; }
void muzikDuraklat() { remiSon = millis(); if (muzikAkiyor && !muzikDurdurduk) { muzikDurdurduk = true; muzikTus(TUS_DUR); } }

bool bluetoothBaslat() {
  if (!btStartMode(KLASIK_BT ? BT_MODE_BTDM : BT_MODE_BLE)) return false;
  esp_bluedroid_config_t bc = BT_BLUEDROID_INIT_CONFIG_DEFAULT();
  if (esp_bluedroid_init_with_cfg(&bc) != ESP_OK || esp_bluedroid_enable() != ESP_OK) return false;
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT, ESP_PWR_LVL_P3);
  esp_ble_gatt_set_local_mtu(247);
  esp_ble_gap_register_callback(gapBle);
  esp_ble_gatts_register_callback(gattBle);
  esp_ble_gap_set_device_name(AD);
  bool tamam = esp_ble_gatts_app_register(0) == ESP_OK;
#if KLASIK_BT
  tamam &= klasikBaslat();
#endif
  return tamam;
}

// ---------------- kayıt (basılı tutunca) ----------------
void calmaKes() {
  if (kip != CALMA) return;
  halkaBosalt(); kip = BOS; amfi(false); gonder("CALMA:KESILDI");
}
void kayitBaslat() {
  if (aramadaMi() || kip == KAYIT) return;
  if (!bagli) { bip(3); return; }
  calmaKes();
  muzikDuraklat();
  bip(1);
  if (!sesSec(K_REMI, ORNEK)) { gonder("KAYIT:BITTI|HATA"); return; }
  amfi(false);
  mikrofonBosalt();
  kip = KAYIT;
  gonder("KAYIT:BASLA");
}
void kayitBitir(const char *neden) {
  if (kip != KAYIT) return;
  kip = BOS; cevapBekle = true; remiSon = millis();
  gonder(String("KAYIT:BITTI|") + neden);
}

void kayitDongu() {
  static Adpcm d; static int16_t pcm[PAKET_ORNEK]; static int n = 0;
  static uint8_t paket[SES_BASLIK + PAKET_ORNEK / 2];
  static uint8_t sira = 0; static uint32_t basla = 0;
  if (kip != KAYIT) { basla = 0; return; }
  if (!bagli) { kayitBitir("KOPTU"); basla = 0; return; }
  if (!basla) { basla = millis(); d = Adpcm(); n = 0; }
  n += mikrofonOku(pcm + n, min(BLOK, PAKET_ORNEK - n), 50);
  if (n == PAKET_ORNEK) {
    int boy = sesPaketiKodla(d, pcm, n, sira++, paket);
    if (sesAbone) bildir(A_UP, paket, boy);         // pencere doluysa paket düşer: canlı ses beklemez
    n = 0;
  }
  if (millis() - basla > KAYIT_MAX_MS) kayitBitir("SURE");
}

// ---------------- çalma (telefondan gelen Remi cevabı) ----------------
bool calmaBasladi = false;                          // ön biriktirme bitti mi
void calmaDongu() {
  static int16_t pcm[PAKET_ORNEK];
  static uint32_t basladi = 0;
  if (kip != CALMA) { basladi = 0; return; }
  if (!basladi) basladi = millis();
  if (halkaDolu() == 0) {
    if (akisBitti || !bagli) {
      hoparlorBitir();
      kip = BOS; basladi = 0; amfi(false); cevapBekle = false; remiSon = millis(); gonder("CALMA:BITTI");
    } else { calmaBasladi = false; basladi = millis(); delay(2); }
    return;
  }
  // ilk paketlerde ~120 ms biriktir: Bluetooth gecikme dalgalanmasında ses kesilmesin
  if (!calmaBasladi && halkaDolu() < 4 && !akisBitti && millis() - basladi < 300) { delay(2); return; }
  calmaBasladi = true;
  int n = sesPaketiCoz(halka[okuI], halkaBoy[okuI], pcm);
  okuI = (okuI + 1) % HALKA;
  hoparlorYaz(pcm, n, sesSeviye * 256 / 100);       // en çok ~30 ms bekler
  sonEtkinlik = millis();
}

void calmaHazirla() {
  if (kip == KAYIT) return;
  if (aramadaMi()) { gonder("CALMA:KESILDI"); return; }
  halkaBosalt();
  akisBitti = false; calmaBasladi = false;
  muzikDuraklat();
  if (remiHoparlor()) kip = CALMA; else gonder("CALMA:KESILDI");
}

// =====================================================================================
//  Pil (GPIO35 = ADC1_CH7). 16 okumanın ortancası alınır. Okuma olmazsa 0 döner, yüzde -1 gider.
// =====================================================================================
adc_oneshot_unit_handle_t adc1 = nullptr;
adc_cali_handle_t adcKal = nullptr;

void pilKur() {
  adc_oneshot_unit_init_cfg_t uc = {};
  uc.unit_id = ADC_UNIT_1; uc.ulp_mode = ADC_ULP_MODE_DISABLE;
  if (adc_oneshot_new_unit(&uc, &adc1) != ESP_OK) { adc1 = nullptr; return; }
  adc_oneshot_chan_cfg_t kc = {};
  kc.atten = ADC_ATTEN_DB_12; kc.bitwidth = ADC_BITWIDTH_12;
  adc_oneshot_config_channel(adc1, ADC_CHANNEL_7, &kc);
  adc_cali_line_fitting_config_t lc = {};
  lc.unit_id = ADC_UNIT_1; lc.atten = ADC_ATTEN_DB_12; lc.bitwidth = ADC_BITWIDTH_12;
  if (adc_cali_create_scheme_line_fitting(&lc, &adcKal) != ESP_OK) adcKal = nullptr;
}
int pilOku() {
  if (!adc1 || !adcKal) return 0;
  int mv[16], n = 0;
  for (int i = 0; i < 16; i++) {
    int ham = 0, v = 0;
    if (adc_oneshot_read(adc1, ADC_CHANNEL_7, &ham) == ESP_OK && adc_cali_raw_to_voltage(adcKal, ham, &v) == ESP_OK) mv[n++] = v;
  }
  return n < 12 ? 0 : pilMv(ortanca(mv, n), PIL_UST_K, PIL_ALT_K);
}
void durumGonder() {
  int mv = pilOku();
  gonder("PIL:" + String(mv) + "|" + String(pilYuzde(mv)) + "|" + SURUM);
}
// Gerçek kartta bellek hesabını doğrulamak için: iç RAM boş | en büyük DMA bloğu | açılıştan beri en az | PSRAM boş
void bellekGonder() {
  char s[80];
  snprintf(s, sizeof(s), "BELLEK:%u|%u|%u|%u", (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
           (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_DMA), (unsigned)heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
           (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));
  G("%s\n", s); gonder(s);
}

// =====================================================================================
//  Kamera: OV2640 yalnız fotoğraf anında beslenir (KAM_EN). Uyarı LED'i aynı 2.8 V hattında, yazılımdan bağımsız yanar.
// =====================================================================================
bool kameraAcik = false;
// Kamera sürücüsü her açılışta KESİNTİSİZ 32 KB iç RAM (DMA) ister. Bluetooth yığını iç RAM'i parçalayabileceği için bu yer
// açılışta ayrılır, yalnız kamera açılırken bırakılır, kapanınca yeniden alınır.
const size_t KAMERA_YEDEK = 32768 + 4096 + 2048;    // DMA tamponu + sürücünün görev yığını + tanımlayıcılar
void *kameraYeri = nullptr;
void kameraYeriAyir() { if (!kameraYeri) kameraYeri = heap_caps_malloc(KAMERA_YEDEK, MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL); }
void kameraYeriBirak() { heap_caps_free(kameraYeri); kameraYeri = nullptr; }

// Bütün kamera hatları giriş ve çekme direnci yok: beslemesi kapalı kamera pinlerden akım çekmesin.
void kameraHatlariBirak() {
  gpio_config_t g = {};
  for (int p : {CAM_XCLK, CAM_SIOD, CAM_SIOC, CAM_PCLK, CAM_VSYNC, CAM_HREF, CAM_Y2, CAM_Y3, CAM_Y4, CAM_Y5, CAM_Y6, CAM_Y7, CAM_Y8, CAM_Y9})
    g.pin_bit_mask |= 1ULL << p;
  g.mode = GPIO_MODE_INPUT; g.pull_up_en = GPIO_PULLUP_DISABLE; g.pull_down_en = GPIO_PULLDOWN_DISABLE; g.intr_type = GPIO_INTR_DISABLE;
  gpio_config(&g);
}
void kameraKapat() {
  if (kameraAcik) { esp_camera_deinit(); kameraAcik = false; }
  kameraHatlariBirak();                             // SIRA ÖNEMLİ: önce hatlar, sonra besleme
  digitalWrite(KAM_EN, LOW);
}

const char *kameraAc(framesize_t boyut) {
  camera_config_t c = {};
  c.pin_pwdn = -1; c.pin_reset = -1; c.pin_xclk = CAM_XCLK; c.pin_sccb_sda = CAM_SIOD; c.pin_sccb_scl = CAM_SIOC;
  c.pin_d7 = CAM_Y9; c.pin_d6 = CAM_Y8; c.pin_d5 = CAM_Y7; c.pin_d4 = CAM_Y6;
  c.pin_d3 = CAM_Y5; c.pin_d2 = CAM_Y4; c.pin_d1 = CAM_Y3; c.pin_d0 = CAM_Y2;
  c.pin_vsync = CAM_VSYNC; c.pin_href = CAM_HREF; c.pin_pclk = CAM_PCLK;
  c.xclk_freq_hz = 20000000; c.ledc_timer = LEDC_TIMER_0; c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_JPEG; c.frame_size = boyut; c.jpeg_quality = 12;
  c.fb_count = 1; c.fb_location = CAMERA_FB_IN_PSRAM; c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  c.sccb_i2c_port = 1;

  digitalWrite(KAM_EN, HIGH); delay(30);            // regülatörler ve kameranın kendi sıfırlaması otursun
  kameraYeriBirak();
  esp_err_t e = esp_camera_init(&c);
  if (e != ESP_OK) { G("kamera: init %s\n", esp_err_to_name(e)); kameraKapat(); return e == ESP_ERR_NO_MEM ? "BELLEK" : "KAMERA"; }
  kameraAcik = true;
  int mv = pilOku();                                // yük altındaki pil: çok düştüyse devam etme
  if (pilGecerli(mv) && mv < PIL_FOTO - PIL_KAMERA_PAYI) { G("kamera: yükte pil %d mV\n", mv); kameraKapat(); return "PIL"; }
  return nullptr;
}

// JPEG'i PSRAM'e kopyalar, kamerayı kapatır. Döner: hata nedeni ya da nullptr.
const char *fotoCek(FotoBoyut b, uint8_t *&jpeg, size_t &boy) {
  jpeg = nullptr; boy = 0;
  if (!psramFound()) return "BELLEK";
  if (!pilFotoOlur(pilOku())) return "PIL";          // ses bu noktada kapalı
  framesize_t fs = b == FOTO_QVGA ? FRAMESIZE_QVGA : b == FOTO_SVGA ? FRAMESIZE_SVGA : FRAMESIZE_VGA;
  setCpuFrequencyMhz(CPU_IS);                       // ESP32'de kamera verisini işlemci ayıklar: 80 MHz'te kare taşar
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
  kameraYeriAyir();
  return hata;                                      // işlemci hızını loop geri alır
}

// Kuyrukta bekleyen bir FOTO isteği var mı (telefon eksik/bozuk fotoğrafta yeniden FOTO yazar).
bool yeniFotoBekliyor() {
  FotoBoyut b;
  for (int i = satirOku; i != satirYaz; i = (i + 1) % 8) {
    String s(satirlar[i]); s.trim();
    if (fotoKomutuCoz(s.c_str(), b) != FOTO_DEGIL) return true;
  }
  return false;
}

// Parçalar 0005'ten notify ile gider; pencere dolunca kısa bekleyip yeniden dener.
// Telefon zaman aşımları (ANDROID_KAMERA.md): FOTO+ için 8 sn, parçalar arası 4 sn, toplam 45 sn.
const char *fotoGonder(const uint8_t *jpeg, size_t boy) {
  size_t vb = min(parcaVeriBoyu(mtuBoy), (size_t)242);
  static uint8_t parca[247];
  uint32_t crc = crc32(jpeg, boy);
  char satir[48]; snprintf(satir, sizeof(satir), "FOTO+ %u %08lx", (unsigned)boy, (unsigned long)crc);
  gonder(satir);
  G("foto: %u bayt, mtu %u, %u parça\n", (unsigned)boy, mtuBoy, (unsigned)parcaSayisi(boy, vb));
  uint32_t basla = millis();
  for (uint32_t s = 0;; s++) {
    size_t n = parcaHazirla(jpeg, boy, vb, s, parca);
    if (!n) break;
    uint32_t parcaBasla = millis();
    while (!bildir(A_FO, parca, n)) {
      if (!bagli) return "KOPTU";
      if (millis() - basla > FOTO_ZAMAN_MS || millis() - parcaBasla > PARCA_ZAMAN_MS) return "ZAMAN";
      delay(2);
    }
    if (yeniFotoBekliyor()) return "YENI";          // eskisini bırak, yeni istek loop'ta baştan gönderilir
  }
  G("foto: %lu ms\n", (unsigned long)(millis() - basla));
  gonder("FOTO.");
  return nullptr;
}

void fotoIsle(FotoBoyut b, bool dokunmayla) {
  if (!bagli) return;
  if (!fotoAbone) { gonder("FOTO! ABONE"); return; }
  if (aramadaMi()) { gonder("FOTO! ARAMA"); return; }   // arama sesi bozulmasın: ikisi aynı anda desteklenmez
  if (dokunmayla) gonder("FOTO:DOKUN");
  kayitBitir("FOTO");                               // gönderimde ses akışı durur
  calmaKes();
  muzikDuraklat(); cevapBekle = true;                // "ne görüyorsun" cevabı gelecek: müzik hemen başlamasın
  sesSec(K_YOK, 0);
  uint8_t *jpeg; size_t boy;
  const char *hata = fotoCek(b, jpeg, boy);
  if (!hata) hata = fotoGonder(jpeg, boy);
  free(jpeg);
  if (hata && strcmp(hata, "KOPTU") != 0 && strcmp(hata, "YENI") != 0) gonder(String("FOTO! ") + hata);
  if (hata) G("foto: hata %s\n", hata);
  sonEtkinlik = remiSon = millis();
}

// =====================================================================================
//  Dokunma: ESP32'nin dokunma birimi (V1). 10 ms'de bir esp_timer örnekler; loop meşgulken de hareket kaçmaz.
//  Çekirdeğin touchSleepWakeUpEnable() işlevi verilen eşiği ESP32'de kullanmıyor; bu yüzden IDF sürücüsü doğrudan kullanılır.
// =====================================================================================
touch_sensor_handle_t dokunB = nullptr;
touch_channel_handle_t pedK[4] = {};
Ped pedler[4];                                      // ön, orta, arka, takma
HareketAlgila hareket;
volatile int pedHam[4] = {};
esp_timer_handle_t pedZaman = nullptr;
QueueHandle_t hareketler = nullptr;                 // düşük bayt Hareket, üst bayt dokunuş sayısı
RTC_DATA_ATTR float rtcTaban[4] = {};               // derin uykuda korunur

touch_channel_config_t pedAyar(uint32_t esik) {
  touch_channel_config_t k = {};
  k.abs_active_thresh[0] = esik; k.charge_speed = TOUCH_CHARGE_SPEED_7; k.init_charge_volt = TOUCH_INIT_CHARGE_VOLT_DEFAULT;
  k.group = TOUCH_CHAN_TRIG_GROUP_BOTH;
  return k;
}

void pedOku(void *) {
  static bool d[4];
  uint32_t ms = millis();
  for (int i = 0; i < 4; i++) {
    uint32_t v = 0;
    if (touch_channel_read_data(pedK[i], TOUCH_CHAN_DATA_TYPE_SMOOTH, &v) != ESP_OK || v == 0) continue;
    pedHam[i] = (int)v;
    d[i] = pedler[i].guncelle((int)v, ms);
  }
  Hareket h = hareket.guncelle(d, ms);
  if (h != H_YOK) { int o = h | (hareket.sayi << 8); xQueueSend(hareketler, &o, 0); }
}

bool dokunmaKur(bool dokunarakUyandi) {
  hareketler = xQueueCreate(8, sizeof(int));
  touch_sensor_sample_config_t orn = TOUCH_SENSOR_V1_DEFAULT_SAMPLE_CONFIG(2.0, TOUCH_VOLT_LIM_L_0V5, TOUCH_VOLT_LIM_H_1V7);
  touch_sensor_config_t bc = TOUCH_SENSOR_DEFAULT_BASIC_CONFIG(1, &orn);   // 4 pad × ~2.3 ms ≈ 9 ms'de bir tur
  if (touch_sensor_new_controller(&bc, &dokunB) != ESP_OK) return false;
  touch_channel_config_t kc = pedAyar(0);           // çalışırken donanım eşiği kullanılmaz
  for (int i = 0; i < 4; i++) if (touch_sensor_new_channel(dokunB, PED_KANAL[i], &kc, &pedK[i]) != ESP_OK) return false;
  touch_sensor_filter_config_t fc = TOUCH_SENSOR_DEFAULT_FILTER_CONFIG();
  if (touch_sensor_config_filter(dokunB, &fc) != ESP_OK || touch_sensor_enable(dokunB) != ESP_OK
      || touch_sensor_start_continuous_scanning(dokunB) != ESP_OK) return false;
  delay(60);                                        // süzgeç dolsun
  for (int i = 0; i < 4; i++) pedler[i].taban = dokunarakUyandi ? rtcTaban[i] : 0;
  pedler[3].kalici = true; pedler[3].onayN = 100;   // takma: 1 sn kararlı olmalı
  if (!dokunarakUyandi) pedler[3].taban = tercih.getFloat("tkt", 0);   // takılıyken açılırsa da doğru anlaşılsın
  hareket.yoksay = dokunarakUyandi; hareket.sonTemas = millis();       // uyandıran dokunuş hareket sayılmaz
  esp_timer_create_args_t za = {};
  za.callback = pedOku; za.name = "ped";
  return esp_timer_create(&za, &pedZaman) == ESP_OK && esp_timer_start_periodic(pedZaman, 10000) == ESP_OK;
}

// Takma pad'inin boş (takılı değilken) tabanını kalıcı sakla; %3'ten az değiştiyse flaşa yazma.
void takTabanSakla() {
  if (pedler[3].dokun || pedler[3].taban <= 0) return;
  float eski = tercih.getFloat("tkt", 0);
  if (fabsf(eski - pedler[3].taban) > pedler[3].taban * 0.03f) tercih.putFloat("tkt", pedler[3].taban);
}

// ---------------- komutlar ----------------
int fotoIstek = -1;                                 // dokunuştan gelen fotoğraf isteği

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
  else if (s == "BELLEK") bellekGonder();
  else if (s == "PED") {                            // kasada eşik ayarı için: ham/taban (ön|orta|arka|takma)
    String p = "PED:";
    for (int i = 0; i < 4; i++) p += String(i ? "|" : "") + String(pedHam[i]) + "/" + String((int)pedler[i].taban);
    gonder(p);
  }
#if KLASIK_BT
  else if (s == "ESLES") { eslesmeBitis = millis() + ESLESME_MS; gorunur(true); bip(4); }
#endif
}

// ---------------- dokunma hareketlerinin anlamı ----------------
// KAYDIR satırı yalnız Remi sesi değişince gider: müzikte AVRCP, aramada HFP telefonun kendi göstergesini zaten oynatır.
void sesDegistir(int yon) {
  SesHedef hedef = sesHedefi(aramadaMi(), muzikAkiyor, kip != BOS);
#if KLASIK_BT
  if (hedef == SES_ARAMA) {
    aramaSes = constrain(aramaSes + yon, 0, 15);
    esp_hf_client_volume_update(ESP_HF_VOLUME_CONTROL_TARGET_SPK, aramaSes);
  } else if (hedef == SES_MUZIK) {
    medyaSes = constrain(medyaSes + yon * 8, 0, 127);
    if (sesBildirIste) {                            // telefondaki kaydırıcı da oynasın
      sesBildirIste = false;
      esp_avrc_rn_param_t r = {}; r.volume = (uint8_t)medyaSes;
      esp_avrc_tg_send_rn_rsp(ESP_AVRC_RN_VOLUME_CHANGE, ESP_AVRC_RN_RSP_CHANGED, &r);
    }
  }
#endif
  if (hedef != SES_REMI) return;
  if (remiSesAdim(sesSeviye, yon)) {
    tercih.putInt("ses", sesSeviye);
    gonder(String(yon > 0 ? "KAYDIR:ILERI|" : "KAYDIR:GERI|") + sesSeviye);
  }
  if (kip == BOS) bip(2);                           // seviyeyi duyur (sınırdayken de)
}

void dokunusIsle(int n) {
#if KLASIK_BT
  if (gelenArama) { if (n == 1) esp_hf_client_answer_call(); else esp_hf_client_reject_call(); return; }
  if (aramadaMi()) { if (n >= 2) esp_hf_client_reject_call(); return; }   // tek dokunuşla yanlışlıkla kapanmasın
#endif
  if (fotoDokun && n == fotoDokun && fotoAbone && bagli) fotoIstek = FOTO_VGA;
  else if (bagli) gonder("DOKUN:" + String(n));
  else if (a2dpBagli) {                             // Remi uygulaması yokken kulaklık gibi
    muzikDurdurduk = false;
    muzikTus(n == 1 ? (muzikAkiyor ? TUS_DUR : TUS_CAL) : n == 2 ? TUS_ILERI : TUS_GERI);
  }
}

void hareketIsle() {
  int o;
  while (xQueueReceive(hareketler, &o, 0) == pdTRUE) {
    sonEtkinlik = millis();
    switch ((Hareket)(o & 0xFF)) {
      case H_BASILI: kayitBaslat(); break;
      case H_BIRAKTI: kayitBitir("BIRAKTI"); break;
      case H_DOKUNUS: dokunusIsle(o >> 8); break;
      case H_ILERI: sesDegistir(1); break;
      case H_GERI: sesDegistir(-1); break;
      default: break;
    }
  }
  static bool takili = false;
  if (pedler[3].dokun != takili) {
    takili = !takili;
    gonder(takili ? "TAKILI:1" : "TAKILI:0");
    if (!takili) {
      if (muzikAkiyor) { muzikDurdurduk = false; muzikTus(TUS_DUR); }   // çıkarınca müzik durur, takınca kendiliğinden başlamaz
      takTabanSakla();
    }
  }
}

// =====================================================================================
//  Uyku: derin uyku, üç kaydırma pad'inden herhangi biri uyandırır (takma pad'i uyandırmaz).
// =====================================================================================
void uyu() {
  kayitBitir("UYKU"); calmaKes();
  sesSec(K_YOK, 0); amfi(false);                    // I2S ve amfi kapalı
  kameraKapat();
  bleKapaniyor = true;
  esp_bluedroid_disable(); esp_bluedroid_deinit(); btStop();
  uint32_t t = millis();                            // parmak hâlâ değiyorsa hemen uyanmasın
  while ((pedler[0].dokun || pedler[1].dokun || pedler[2].dokun) && millis() - t < 10000) delay(10);
  // Hâlâ dokunuk görünen pad (su, ter): bugünkü değeri taban olsun, yoksa uyur uyumaz yeniden uyandırır.
  for (int i = 0; i < 3; i++) if (pedler[i].dokun && pedHam[i] > 0) pedler[i].taban = (float)pedHam[i];
  takTabanSakla();
  esp_timer_stop(pedZaman);
  touch_sensor_stop_continuous_scanning(dokunB); touch_sensor_disable(dokunB);
  for (int i = 0; i < 4; i++) rtcTaban[i] = pedler[i].taban;
  for (int i = 0; i < 3; i++) {
    touch_channel_config_t k = pedAyar((uint32_t)(pedler[i].taban * (1 - DOKUN_AC)));
    touch_sensor_reconfig_channel(pedK[i], &k);
  }
  touch_sensor_del_channel(pedK[3]);
  touch_sleep_config_t uc = TOUCH_SENSOR_DEFAULT_DSLP_CONFIG();
  touch_sensor_config_sleep_wakeup(dokunB, &uc);
  touch_sensor_enable(dokunB); touch_sensor_start_continuous_scanning(dokunB);
  // Kamera beslemesi ve amfi uykuda da kapalı tutulur. IO0 ve IO12 açılış pinleridir: onlara tutma/çekme UYGULANMAZ.
  gpio_hold_en((gpio_num_t)KAM_EN); gpio_hold_en((gpio_num_t)AMFI_CTRL);
  G("uyku\n");
#if HATA_AYIKLA
  Serial.flush();
#endif
  esp_deep_sleep_start();
}

// ---------------- düşük pil ----------------
// Kapanma nedeni NVS'te durur: pil koruması gücü kesse ya da kart sıfırlansa bile unutulmaz.
void dusukPildeUyu() {
  tercih.putBool("pdus", true);
  bip(5); gonder("KAPANIYOR:PIL"); delay(300);
  uyu();
}
// Bluetooth ve kamera açılmadan önce. Pil yetmiyorsa kısa bir uyarı sesi verip hemen uyur.
void acilisPilDenetimi() {
  bool eskiden = tercih.getBool("pdus", false);
  int mv[3]; for (int &m : mv) { m = pilOku(); delay(20); }
  int o = ortanca(mv, 3);
  if (!pilAcilabilir(o, eskiden)) { G("pil düşük: %d mV\n", o); delay(100); dusukPildeUyu(); }
  if (eskiden && pilGecerli(o)) tercih.putBool("pdus", false);
}
// Ölçüm kamera ve ses kapalıyken alınır. Saatlerce müzik çalarken de denetlensin diye o zaman beklenen düşüş eklenir.
void pilNobetDongu() {
  static PilNobeti nobet; static uint32_t son = 0;
  if (kip != BOS || kameraAcik || millis() - son < PIL_NOBET_MS) return;
  son = millis();
  int mv = pilOku();
  if (pilGecerli(mv) && kaynak != K_YOK) mv += PIL_SES_PAYI;
  if (nobet.guncelle(mv)) { durumGonder(); dusukPildeUyu(); }
}

void setup() {
  // Önce güvenli durum: amfi ve kamera kapalı, kamera hatları serbest (IO5'in açılıştaki çekme direnci de kalksın).
  pinMode(AMFI_CTRL, OUTPUT); digitalWrite(AMFI_CTRL, LOW);
  kameraHatlariBirak();
  pinMode(KAM_EN, OUTPUT); digitalWrite(KAM_EN, LOW);
  gpio_hold_dis((gpio_num_t)KAM_EN); gpio_hold_dis((gpio_num_t)AMFI_CTRL);   // uykudan kalan tutmalar
  bool dokunarakUyandi = esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_TOUCHPAD;
#if HATA_AYIKLA
  Serial.begin(115200);
#endif
  setCpuFrequencyMhz(CPU_BOS);                      // Bluetooth başlamadan: sonrasında yalnız 80 ↔ 160

  // İç RAM kıt: 256 bayttan büyük sıradan malloc'lar (Bluedroid'in tabloları ve paketleri dahil) PSRAM'e gitsin.
  // DMA, görev yığını ve Bluetooth denetleyicisi iç RAM'i açıkça ister, bundan etkilenmez.
  heap_caps_malloc_extmem_enable(256);
  kameraYeriAyir();
  halka = (uint8_t(*)[244])ps_malloc(HALKA * 244);
#if KLASIK_BT
  muzikH.kur((int16_t *)ps_malloc(MUZIK_HALKA * 2), MUZIK_HALKA);
  aramaGelen.kur((int16_t *)ps_malloc(ARAMA_HALKA * 2), ARAMA_HALKA);
  aramaGiden.kur((int16_t *)ps_malloc(ARAMA_HALKA * 2), ARAMA_HALKA);
#endif
  pilKur();
  tercih.begin("remi", false);
  sesSeviye = tercih.getInt("ses", 80); mikKazanc = tercih.getInt("mik", 2); uykuAcik = tercih.getBool("uyku", true);
  fotoDokun = tercih.getInt("fdok", 0);             // telefon her bağlanışta FOTODOKUN:<n> gönderir

  if (!sesKur()) G("ses kurulamadı\n");
  xTaskCreatePinnedToCore(sesGorevi, "ses", 3072, nullptr, 10, &sesGoreviH, 1);
  if (!dokunmaKur(dokunarakUyandi)) G("dokunma kurulamadı\n");
  acilisPilDenetimi();
  if (!bluetoothBaslat()) G("bluetooth kurulamadı\n");
  G("Remi Gözlük %s, PSRAM %s, pil %d mV\n", SURUM, psramFound() ? "var" : "YOK", pilOku());
  bellekGonder();
  bip(4);
  klasikBaglan();
  sonEtkinlik = millis();
}

void loop() {
  static bool oncekiBagli = false, oncekiYogun = false; static uint32_t sonDurum = 0;
  hareketIsle();
  while (satirOku != satirYaz) { String s = String(satirlar[satirOku]); satirOku = (satirOku + 1) % 8; komutIsle(s); }
  if (fotoIstek >= 0) { FotoBoyut b = (FotoBoyut)fotoIstek; fotoIstek = -1; fotoIsle(b, true); }

  if (bagli && !oncekiBagli) {
    delay(400); durumGonder(); bip(2);
    gonder(pedler[3].dokun ? "TAKILI:1" : "TAKILI:0");
    klasikBaglan();                                 // telefon yakında: kulaklık bağlantısı da kopuksa dene
    oncekiYogun = false;                            // yeni bağlantı hızlı başlar
  }
  oncekiBagli = bagli;

  if (aramadaMi() && kip != BOS) { kayitBitir("ARAMA"); calmaKes(); }
  if (calDur) { calDur = false; if (gelenArama && !aramaHz) bip(4); }
  bool yogun = (muzikAkiyor || aramaHz) && kip == BOS;
  if (yogun != oncekiYogun) { oncekiYogun = yogun; if (bagli) bleHiz(!yogun); }
  uint32_t mhz = muzikAkiyor || aramaHz ? CPU_IS : CPU_BOS;   // SBC/mSBC çözme 80 MHz'e sığmayabilir
  if (getCpuFrequencyMhz() != mhz) setCpuFrequencyMhz(mhz);
  sesYonet();

  // Remi için duraklattığımız müziği sürdür: cevap çalındıysa 1 sn, cevap bekleniyorsa en çok 12 sn sonra
  if (kip != BOS || aramadaMi()) remiSon = millis();
  if (muzikDurdurduk && millis() - remiSon > (cevapBekle ? 12000UL : 1000UL)) { muzikDurdurduk = false; muzikTus(TUS_CAL); }
#if KLASIK_BT
  if (esleme && eslesmeBitis && (int32_t)(millis() - eslesmeBitis) > 0) { eslesmeBitis = 0; gorunur(esliSayi == 0); }
#endif

  if (kip == KAYIT) kayitDongu();
  else if (kip == CALMA) calmaDongu();
  else delay(10);
  pilNobetDongu();
  if (bagli && millis() - sonDurum > 60000) { sonDurum = millis(); durumGonder(); }
  if (kip != BOS || bagli || a2dpBagli || hfpBagli) sonEtkinlik = millis();
  if (uykuAcik && kip == BOS && millis() - sonEtkinlik > UYKU_MS) uyu();   // 10 dk bağlantısız: uyu
}
