"""Remi Gözlük v3 kartının devre tanımı. Şema, kart ve BOM bu tek listeden üretilir.

Kaynak: gozluk/KAMERA_PLAN.md (v3, bölüm 1-4).  Ölçü birimi mm.
ref -> deger, fp, pinler {pad: (ad, net)}, aciklama, lcsc, h (yükseklik)
net None = bağlanmaz.
"""
R = "gozluk:R_0603_Elle"
C = "gozluk:C_0603_Elle"
SOT = "gozluk:SOT-23-5_Elle"


def r(deger, a, b, ac, lcsc):
    return dict(deger=deger, fp=R, pinler={"1": ("~", a), "2": ("~", b)}, aciklama=ac, lcsc=lcsc, h=0.55)


def c(deger, a, ac):
    kod = {"10u": "C96446", "1u": "C1592", "100n": "C14663"}[deger]
    return dict(deger=deger, fp=C, pinler={"1": ("~", a), "2": ("~", "GND")}, aciklama=ac, lcsc=kod, h=0.95)


def ldo(deger, vin, ce, vout, ac, lcsc):
    return dict(deger=deger, fp=SOT, pinler={
        "1": ("VIN", vin), "2": ("GND", "GND"), "3": ("CE", ce), "4": ("NC", None), "5": ("VOUT", vout)},
        aciklama=ac, lcsc=lcsc, h=1.45)


def ped(deger, fp, net, ac):
    return dict(deger=deger, fp=f"gozluk:{fp}", pinler={"1": ("P", net)}, aciklama=ac, lcsc=None, h=0)


# OV2640 24 pin standart sırası (pin 1 = kart önü)
FPC = {1: ("NC", None), 2: ("AGND", "GND"), 3: ("SIOD", "SIOD"), 4: ("AVDD", "CAM_2V8"), 5: ("SIOC", "SIOC"),
       6: ("RESET", "CAM_2V8"), 7: ("VSYNC", "VSYNC"), 8: ("PWDN", "GND"), 9: ("HREF", "HREF"),
       10: ("DVDD", "CAM_1V2"), 11: ("DOVDD", "CAM_2V8"), 12: ("Y9", "Y9"), 13: ("XCLK", "XCLK"),
       14: ("Y8", "Y8"), 15: ("DGND", "GND"), 16: ("Y7", "Y7"), 17: ("PCLK", "PCLK"), 18: ("Y6", "Y6"),
       19: ("Y2", "Y2"), 20: ("Y5", "Y5"), 21: ("Y3", "Y3"), 22: ("Y4", "Y4"), 23: ("Y1", None), 24: ("Y0", None)}

PARCALAR = {
    "U1": dict(deger="T-Micro32 Plus", fp="gozluk:T-Micro32_Plus", aciklama="ESP32-PICO-V3-02 modülü, 8 MB flash + 2 MB PSRAM",
               lcsc=None, h=2.6, pinler={
        "1": ("GND", "GND"), "2": ("3V3", "3V3"), "3": ("EN", "EN"), "4": ("IO36", "Y9"), "5": ("IO39", "Y4"),
        "6": ("IO34", "Y8"), "7": ("IO35", "PIL_OLC"), "8": ("IO32", "Y3"), "9": ("IO33", "DOKUN3"),
        "10": ("IO25", "SIOD"), "11": ("IO26", "XCLK"), "12": ("IO27", "DOKUN1"), "13": ("IO14", "TAKINCA"),
        "14": ("IO12", "DOKUN2"), "15": ("GND", "GND"),
        "16": ("IO13", "VSYNC"), "17": ("IO37", "HREF"), "18": ("IO38", "Y6"),
        "21": ("IO7", "MIK_SD"), "22": ("IO8", "I2S_BCK"), "23": ("IO15", "I2S_WS"),
        "24": ("IO2", "KAM_EN"), "25": ("IO0", "IO0"), "26": ("IO4", "AMFI_AC"), "27": ("NC", None),
        "28": ("IO20", "Y2"), "29": ("IO5", "PCLK"), "30": ("NC", None), "31": ("IO19", "Y5"),
        "32": ("VDD_SDIO", None), "33": ("IO21", "SIOC"), "34": ("IO3_RX", "RX"), "35": ("IO1_TX", "TX"),
        "36": ("IO22", "Y7"), "37": ("NC", None), "38": ("GND", "GND")}),
    "U2": dict(deger="MCP73831T-2ACI/OT", fp=SOT, aciklama="LiPo şarj, 100 mA", lcsc="C424093", h=1.45, pinler={
        "1": ("STAT", None), "2": ("VSS", "GND"), "3": ("VBAT", "VBAT"), "4": ("VDD", "5V"), "5": ("PROG", "PROG")}),
    "U3": ldo("ME6211C33M5G-N", "VBAT", "VBAT", "3V3", "Ana 3,3 V", "C82942"),
    "U4": ldo("ME6211C28M5G-N", "VBAT", "KAM_EN", "CAM_2V8", "Kamera 2,8 V (KAM_EN ile açılır)", "C53099"),
    "U5": ldo("ME6211C12M5G-N", "VBAT", "KAM_EN", "CAM_1V2", "Kamera 1,2 V (KAM_EN ile açılır)", "C236672"),
    "U6": dict(deger="NS4168", fp="gozluk:ESOP-8_Elle", aciklama="I2S D sınıfı amfi", lcsc="C910588", h=1.75, pinler={
        "1": ("CTRL", "AMFI_AC"), "2": ("LRCLK", "I2S_WS"), "3": ("BCLK", "I2S_BCK"), "4": ("SDATA", "IO0"),
        "5": ("VON", "HOP_N"), "6": ("VDD", "VBAT"), "7": ("GND", "GND"), "8": ("VOP", "HOP_P"), "9": ("EP", "GND")}),
    "MK1": dict(deger="ICS-43434", fp="gozluk:ICS-43434", aciklama="I2S mikrofon, alttan delikli (dizgiyi fabrika yapar)",
                lcsc="C5656610", h=0.98, pinler={
        "1": ("WS", "I2S_WS"), "2": ("LR", "GND"), "3": ("GND", "GND"), "4": ("SCK", "I2S_BCK"),
        "5": ("VDD", "3V3"), "6": ("SD", "MIK_SD")}),
    "J1": dict(deger="FPC 24P 0.5 cift temas", fp="gozluk:FPC_24P_0.5_XY-FB", aciklama="Kamera soketi XY-FPC-0.5-FB-24P",
               lcsc="C53244632", h=2.0, pinler={**{str(k): v for k, v in FPC.items()}, "MP1": ("MP", None), "MP2": ("MP", None)}),
    "J2": dict(deger="USB-C 6P", fp="gozluk:USB_C_6P_TYPE-C-31-M-17", aciklama="Yalnız şarj", lcsc="C283540", h=3.16, pinler={
        "A5": ("CC1", "CC1"), "B5": ("CC2", "CC2"), "A9": ("VBUS", "5V"), "B9": ("VBUS", "5V"),
        "A12": ("GND", "GND"), "B12": ("GND", "GND"), "S1": ("KASA", "GND")}),
    "D1": dict(deger="LED kirmizi", fp="gozluk:LED_0603_Elle", aciklama="Kamera açık uyarısı; kameranın 2,8 V hattına bağlı",
               lcsc="C2286", h=0.7, pinler={"1": ("K", "GND"), "2": ("A", "LED_A")}),
    "R1": r("5.1k", "CC1", "GND", "USB-C CC1", "C23186"),
    "R2": r("5.1k", "CC2", "GND", "USB-C CC2", "C23186"),
    "R3": r("10k", "PROG", "GND", "Şarj akımı 100 mA", "C25804"),
    "R4": r("10k", "3V3", "EN", "EN yukarı çekme", "C25804"),
    "R6": r("100k", "KAM_EN", "GND", "Uykuda ve açılışta kamera kapalı", "C25803"),
    "R7": r("4.7k", "CAM_2V8", "SIOD", "SCCB yukarı çekme", "C23162"),
    "R8": r("4.7k", "CAM_2V8", "SIOC", "SCCB yukarı çekme", "C23162"),
    "R10": r("100k", "VBAT", "PIL_OLC", "Pil ölçümü üst", "C25803"),
    "R11": r("100k", "PIL_OLC", "GND", "Pil ölçümü alt", "C25803"),
    "R13": r("100k", "MIK_SD", "GND", "Mikrofon veri hattı aşağı çekme (ICS-43434 belgesi)", "C25803"),
    "R12": r("220", "CAM_2V8", "LED_A", "LED akımı ~4 mA", "C22962"),
    "C1": c("10u", "5V", "Şarj girişi"),
    "C2": c("10u", "VBAT", "Şarj çıkışı ve amfi beslemesi"),
    "C3": c("10u", "VBAT", "U3 girişi"),
    "C4": c("10u", "3V3", "U3 çıkışı ve modül beslemesi"),
    "C6": c("100n", "3V3", "Modül beslemesi"),
    "C7": c("1u", "EN", "EN gecikmesi"),
    "C8": c("1u", "VBAT", "U4/U5 girişi"),
    "C9": c("1u", "CAM_2V8", "U4 çıkışı"),
    "C10": c("1u", "CAM_1V2", "U5 çıkışı"),
    "C13": c("100n", "3V3", "Mikrofon beslemesi"),
    "C14": c("100n", "PIL_OLC", "Pil ölçümü süzgeci"),
    "DP1": ped("DOKUN1", "Dokunma_8.0x2.6", "DOKUN1", "Kaydırmalı dokunma, ön"),
    "DP2": ped("DOKUN2", "Dokunma_8.0x2.6", "DOKUN2", "Kaydırmalı dokunma, orta"),
    "DP3": ped("DOKUN3", "Dokunma_8.0x2.6", "DOKUN3", "Kaydırmalı dokunma, arka"),
    "DP4": ped("TAKINCA", "Dokunma_5.4x2.4", "TAKINCA", "Takınca algılama (şakak tarafı)"),
    "BT1": ped("BAT+", "Ped_1.6", "VBAT", "Pil + (ön uç)"),
    "BT2": ped("BAT-", "Ped_1.6", "GND", "Pil - (ön uç)"),
    "BT3": ped("BAT+", "Ped_1.6", "VBAT", "Pil + (arka uç)"),
    "BT4": ped("BAT-", "Ped_1.6", "GND", "Pil - (arka uç)"),
    "LS1": ped("HOP+", "Ped_Delikli_1.4", "HOP_P", "Hoparlör +"),
    "LS2": ped("HOP-", "Ped_Delikli_1.4", "HOP_N", "Hoparlör -"),
    "TP1": ped("3V3", "Test_1.5", "3V3", "Programlama"),
    "TP2": ped("GND", "Test_1.5", "GND", "Programlama"),
    "TP3": ped("TX", "Test_1.5", "TX", "Programlama (GPIO1)"),
    "TP4": ped("RX", "Test_1.5", "RX", "Programlama (GPIO3)"),
    "TP5": ped("IO0", "Test_1.5", "IO0", "Programlama: açılışta GND"),
    "TP6": ped("EN", "Test_1.5", "EN", "Reset: GND'ye değdir"),
}

# kalın izli hatlar (0,30 mm); geri kalan 0,20 mm
GUC = {"5V", "VBAT", "3V3", "HOP_P", "HOP_N"}
