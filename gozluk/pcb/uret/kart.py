#!/usr/bin/env python3
"""Taşıyıcı kartı (gozluk_kart.kicad_pcb) üretir: dış hat, yerleşim, netler, kurallar.

Kullanım:  python3 kart.py yerlesim   -> yalnız yerleşim (yönlendirme yok)
           python3 kart.py            -> yerleşim + izler (izler.py) + GND dolgusu
Koordinatlar mm; X = sapın boyu (0 = ön/menteşe), Y = sapın yüksekliği (0 = üst kenar).
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(__file__))
from devre import PARCALAR  # noqa: E402

BURA = os.path.dirname(os.path.abspath(__file__))
PROJE = os.path.abspath(os.path.join(BURA, ".."))
KART = os.path.join(PROJE, "gozluk_kart.kicad_pcb")
SIS = "/usr/share/kicad/footprints"

OX, OY = 100.0, 80.0          # sayfadaki konum
UZ, EN = 66.5, 28.5           # dış hat (değişirse KAMERA_PLAN.md tablosunu güncelle)
KOSE = 1.5                    # köşe yarıçapı

# ref: (x, y, açı)  — x,y = 1 numaralı pinin yeri (ESP32-CAM için 9 = 3V3)
YER = {
    "U2": (4.58, 2.35, 0),       # ESP32-CAM: 5V/3V3 ucu (kamera FPC) önde
    "J2": (43.5, 2.35, 0),       # PROG
    "J3": (43.5, 17.25, 0),      # SENSOR
    "J7": (47.8, 10.9, 180),     # PIL (+ üstte)
    "J1": (54.0, 10.9, 180),     # GÜÇ SEÇ 2x3
    "U1": (57.2, 8.4, 0),        # HT7333, gövde kenara yatık
    "C1": (64.6, 10.8, 180),     # 10u HT7333 çıkışı
    "R1": (46.8, 15.2, 0),
    "C3": (54.2, 15.2, 270),
    "J5": (55.6, 20.7, 90),      # PAM8302 A+/A-
    "J6": (47.6, 20.6, 90),      # HOPARLÖR
    "C2": (46.8, 26.6, 270),     # 100u 3V3, alt kenar boyunca yatık (1. ped = +)
    "J4": (64.4, 24.6, 0),       # SENS_GUC
}
DELIKLER = []   # montaj delikleri: [(x, y)] Ø2.2 (NPTH)


def mm(v):
    return pcbnew.FromMM(v)


def nokta(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def fp_yukle(fpid):
    lib, isim = fpid.split(":")
    yol = os.path.join(PROJE, "gozluk.pretty") if lib == "gozluk" else os.path.join(SIS, lib + ".pretty")
    fp = pcbnew.FootprintLoad(yol, isim)
    if fp is None:
        raise SystemExit(f"footprint yok: {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, isim))
    return fp


def dis_hat(b):
    w = mm(0.1)
    x0, y0, x1, y1, r = 0, 0, UZ, EN, KOSE

    def cizgi(a, c):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(nokta(*a)); s.SetEnd(nokta(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w)
        b.Add(s)

    def yay(merkez, bas, aci):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
        s.SetCenter(nokta(*merkez)); s.SetStart(nokta(*bas)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(aci, pcbnew.DEGREES_T))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(w)
        b.Add(s)

    cizgi((x0 + r, y0), (x1 - r, y0)); cizgi((x1, y0 + r), (x1, y1 - r))
    cizgi((x1 - r, y1), (x0 + r, y1)); cizgi((x0, y1 - r), (x0, y0 + r))
    yay((x1 - r, y0 + r), (x1 - r, y0), 90)
    yay((x1 - r, y1 - r), (x1, y1 - r), 90)
    yay((x0 + r, y1 - r), (x0 + r, y1), 90)
    yay((x0 + r, y0 + r), (x0, y0 + r), 90)


def kurallar(b):
    ds = b.GetDesignSettings()
    ds.m_MinClearance = mm(0.4)
    ds.m_TrackMinWidth = mm(0.5)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleClearance = mm(0.4)
    ds.m_HoleToHoleMin = mm(0.5)
    ds.m_MinThroughDrill = mm(0.6)
    ds.m_ViasMinSize = mm(1.6)
    ds.m_ViasMinAnnularWidth = mm(0.3)
    ds.m_MinConn = mm(0.5)
    ds.m_SilkClearance = mm(0.0)
    ds.SetBoardThickness(mm(0.8))
    ds.SetCopperLayerCount(2)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.4))
    nc.SetTrackWidth(mm(0.5))
    nc.SetViaDiameter(mm(1.6))
    nc.SetViaDrill(mm(0.8))


def yerlestir(b):
    netler = {}

    def net(ad):
        if ad not in netler:
            n = pcbnew.NETINFO_ITEM(b, ad)
            b.Add(n)
            netler[ad] = n
        return netler[ad]

    for ref, p in PARCALAR.items():
        fp = fp_yukle(p["fp"])
        fp.SetReference(ref)
        fp.SetValue(p["deger"])
        b.Add(fp)
        x, y, a = YER[ref]
        fp.SetOrientationDegrees(a)
        # 1. pini (U2'de 9. pini) hedefe getir
        cap = "9" if ref == "U2" else "1"
        pd = [q for q in fp.Pads() if q.GetNumber() == cap][0]
        hedef = nokta(x, y)
        fp.Move(hedef - pd.GetPosition())
        for q in fp.Pads():
            ad = p["pinler"].get(q.GetNumber(), (None, None))[1]
            if ad:
                q.SetNet(net(ad))
    for i, (x, y) in enumerate(DELIKLER):
        fp = fp_yukle("MountingHole:MountingHole_2.2mm_M2")
        fp.SetReference(f"H{i+1}")
        fp.SetPosition(nokta(x, y))
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        b.Add(fp)
    return netler


# ---------------------------------------------------------------- izler
# ESP32-CAM pinlerinden çıkan şeritler elle (iç içe, kesişmesiz): öndeki pin içteki şeridi alır.
# Şerit aralığı 0.95 mm (0.5 iz + 0.45 boşluk), pinden ilk şerit 1.55 mm.
YR, YL = 2.35, 25.21                    # 3V3 ve 5V pin sıraları
def px(i):                              # i. pinin X'i (0 = öndeki)
    return 4.58 + 2.54 * i

def ic_R(k):                            # 3V3 sırasının içe doğru k. şeridi (k=1 pine en yakın)
    return YR + 1.55 + 0.95 * (k - 1)

def ic_L(k):                            # 5V sırasının içe doğru k. şeridi
    return YL - 1.55 - 0.95 * (k - 1)

ON_IZLER = [
    # 3V3: dış şerit (kenar) -> J1 pin6, ön şerit -> karşı kenar -> C2+
    ("3V3", [(px(0), YR), (px(0), 0.75), (51.46, 0.75), (51.46, 5.82)]),
    ("3V3", [(px(0), YR), (1.9, YR), (1.9, 27.71), (46.8, 27.71), (46.8, 26.6)]),
    # GND: 3V3 sırasının arka pini düz geriye -> J2.1 -> J7.2 ; 5V sırasının 2. pini dışa -> C2-
    ("GND", [(px(7), YR), (47.8, YR), (47.8, 8.36)]),
    ("GND", [(px(1), YL), (px(1), 26.76), (45.1, 26.76), (45.1, 24.6), (46.8, 24.6)]),
    # 3V3 sırası, içe şeritler -> J2 (PROG)
    ("TXD", [(px(6), YR), (px(6), ic_R(1)), (27.0, ic_R(1)), (27.0, 4.89), (43.5, 4.89)]),
    ("RXD_PAM_SD", [(px(5), YR), (px(5), ic_R(2)), (26.0, ic_R(2)), (26.0, 7.43), (43.5, 7.43)]),
    ("IO0", [(px(2), YR), (px(2), ic_R(3)), (25.0, ic_R(3)), (25.0, 9.97), (43.5, 9.97)]),
    # 5V sırası, içe şeritler
    ("CAM_5V", [(px(0), YL), (px(0), ic_L(6)), (25.0, ic_L(6)), (25.0, 12.51), (43.5, 12.51)]),
    ("SES_PWM", [(px(2), YL), (px(2), ic_L(5)), (26.0, ic_L(5)), (26.0, 15.2), (46.8, 15.2)]),
    ("MIC_SD", [(px(3), YL), (px(3), ic_L(4)), (27.0, ic_L(4)), (27.0, 17.25), (43.5, 17.25)]),
    ("MIC_WS", [(px(4), YL), (px(4), ic_L(3)), (28.0, ic_L(3)), (28.0, 19.79), (43.5, 19.79)]),
    ("MIC_SCK", [(px(5), YL), (px(5), ic_L(2)), (29.0, ic_L(2)), (29.0, 22.33), (43.5, 22.33)]),
    ("DOKUNMA", [(px(6), YL), (px(6), ic_L(1)), (30.0, ic_L(1)), (30.0, 24.87), (43.5, 24.87)]),
]
# yönlendiriciye kalan netler (sıra önemli)
SIRA = ["CAM_5V", "VBAT", "LDO_GIRIS", "LDO_CIKIS", "SES", "3V3", "GND"]


def iz_ekle(b, netler, net, pts, w=0.5):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(nokta(x1, y1)); t.SetEnd(nokta(x2, y2))
        t.SetWidth(mm(w)); t.SetLayer(pcbnew.B_Cu); t.SetNet(netler[net])
        b.Add(t)


def izgara_kur(b):
    from yonlendir import Izgara
    iz = Izgara(UZ, EN, KOSE)
    for fp in b.GetFootprints():
        for q in fp.Pads():
            n = q.GetNetname() or f"__bos_{fp.GetReference()}_{q.GetNumber()}"
            p = q.GetPosition()
            x, y = pcbnew.ToMM(p.x) - OX, pcbnew.ToMM(p.y) - OY
            sx, sy = pcbnew.ToMM(q.GetSize(pcbnew.B_Cu).x), pcbnew.ToMM(q.GetSize(pcbnew.B_Cu).y)
            if q.GetShape(pcbnew.B_Cu) == pcbnew.PAD_SHAPE_CIRCLE:
                iz.ekle(n, ("daire", x, y, sx / 2))
            else:
                a = fp.GetOrientationDegrees() % 180
                if a == 90:
                    sx, sy = sy, sx
                iz.ekle(n, ("dik", x, y, sx, sy))
            if q.GetDrillSize().x > 0:   # delik de engel (delik boşluğu)
                iz.ekle(n, ("daire", x, y, pcbnew.ToMM(q.GetDrillSize().x) / 2))
    for t in b.GetTracks():
        s, e = t.GetStart(), t.GetEnd()
        iz.ekle(t.GetNetname(), ("iz", pcbnew.ToMM(s.x) - OX, pcbnew.ToMM(s.y) - OY,
                                 pcbnew.ToMM(e.x) - OX, pcbnew.ToMM(e.y) - OY, pcbnew.ToMM(t.GetWidth())))
    return iz


def main():
    yalniz_yer = len(sys.argv) > 1 and sys.argv[1] == "yerlesim"
    b = pcbnew.BOARD()
    kurallar(b)
    dis_hat(b)
    netler = yerlestir(b)
    if not yalniz_yer:
        for net, pts in ON_IZLER:
            iz_ekle(b, netler, net, pts)
        iz = izgara_kur(b)
        for net in SIRA:
            yeni = iz.yonlendir(net, ceza_donus=0.8, yakin_ceza=0.3)
            if yeni is None:
                print("YONLENDIRILEMEDI:", net)
                continue
            for (x1, y1, x2, y2) in yeni:
                iz_ekle(b, netler, net, [(x1, y1), (x2, y2)])
            print(f"{net}: {len(yeni)} parça")
    pcbnew.SaveBoard(KART, b)
    print("kaydedildi:", KART)


if __name__ == "__main__":
    main()
