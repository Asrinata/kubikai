"""gozluk_kart.kicad_pcb dosyasını üretir: yerleşim, izler, bakır dolgu. Kullanım: python3 kart.py [--yerlesim]"""
import os, subprocess, sys
import pcbnew
import sema
from devre import PARCALAR, GUC
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSYA = os.path.join(KOK, "gozluk_kart.kicad_pcb")
OX, OY = 100.0, 100.0          # kartın sol üst köşesi (x=0 menteşe/ön, y=0 üst kenar)
UZ, EN = 46.0, 14.5
IZ, ARA, KENAR = 0.20, 0.20, 0.25
VIA, DELIK, DOLGU = 0.70, 0.35, 0.25
ANTEN_X = 43.3                 # buradan arkası bakırsız
mm = pcbnew.FromMM

# ref: (x, y, açı, yüz)  F = şakak tarafı (modül), B = dış taraf (dokunma)
YER = {
    "U1": (35.6, 7.25, 270, "F"), "J1": (10.3, 5.8, 180, "F"), "J2": (7.5, 11.5, 0, "F"),
    "U6": (22.35, 10.8, 180, "F"), "MK1": (15.0, 11.8, 270, "F"), "D1": (1.1, 10.0, 90, "F"), "DP4": (23.2, 1.55, 0, "F"),
    "C13": (15.62, 8.4, 0, "B"), 
    "DP1": (5.2, 1.65, 0, "B"), "DP2": (13.4, 1.65, 0, "B"), "DP3": (21.6, 1.65, 0, "B"),
    "BT1": (1.4, 13.2, 0, "B"), "BT2": (1.4, 11.2, 0, "B"), "R12": (1.4, 8.6, 90, "B"),
    "U2": (23.71, 11.55, 0, "B"), "R3": (27.35, 10.82, 90, "B"), "R1": (9.1, 8.2, 180, "B"),
    "C1": (23.85, 8.95, 0, "B"), "C2": (20.6, 10.6, 270, "B"), "R2": (13.05, 8.85, 90, "B"),
    "U4": (5.75, 11.75, 90, "B"), "U5": (9.2, 11.75, 90, "B"),
    "C8": (13.2, 12.4, 90, "B"), "C9": (5.6, 8.2, 180, "B"), "C10": (11.4, 6.3, 0, "B"),
    "U3": (34.6, 4.4, 0, "B"), "C3": (35.0, 7.1, 0, "B"), "C4": (38.6, 3.3, 0, "B"),
    "C6": (38.6, 4.9, 0, "B"), "R4": (38.6, 6.5, 0, "B"), "C7": (38.6, 8.1, 0, "B"),
    "R10": (35.0, 8.65, 0, "B"), "R11": (35.0, 10.2, 0, "B"), "C14": (31.65, 10.0, 0, "B"), 
    "R6": (31.65, 11.6, 0, "B"), "R7": (4.6, 6.3, 0, "B"), "R8": (8.0, 6.3, 0, "B"),
    "R13": (28.4, 8.4, 0, "B"),
    "BT3": (42.0, 1.5, 0, "B"), "BT4": (42.0, 3.6, 0, "B"), "LS1": (18.65, 12.6, 0, "B"), "LS2": (18.4, 8.85, 0, "B"),
    "TP1": (38.0, 13.2, 0, "B"), "TP2": (31.7, 13.2, 0, "B"), "TP3": (33.8, 13.2, 0, "B"), "TP4": (35.9, 13.2, 0, "B"),
    "TP5": (29.8, 13.2, 0, "B"), "TP6": (40.1, 13.2, 0, "B"),
}


def V(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def cizgi(b, a, c, kat=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetLayer(kat); s.SetWidth(mm(w)); s.SetStart(V(*a)); s.SetEnd(V(*c)); b.Add(s)


def dis_hat(b, r=1.0):
    cizgi(b, (r, 0), (UZ - r, 0)); cizgi(b, (UZ, r), (UZ, EN - r)); cizgi(b, (UZ - r, EN), (r, EN)); cizgi(b, (0, EN - r), (0, r))
    k = r * 0.70710678
    for m, a, c in (((r, r), (0, r), (r, 0)), ((UZ - r, r), (UZ - r, 0), (UZ, r)),
                    ((UZ - r, EN - r), (UZ, EN - r), (UZ - r, EN)), ((r, EN - r), (r, EN), (0, EN - r))):
        o = (m[0] + (-k if m[0] < UZ / 2 else k), m[1] + (-k if m[1] < EN / 2 else k))
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); s.SetArcGeometry(V(*a), V(*o), V(*c)); b.Add(s)


def kurallar(b):
    d = b.GetDesignSettings()
    d.SetBoardThickness(mm(0.8)); d.SetCopperLayerCount(2)
    d.m_MinClearance = mm(ARA); d.m_TrackMinWidth = mm(IZ); d.m_ViasMinSize = mm(VIA); d.m_MinThroughDrill = mm(DELIK)
    d.m_CopperEdgeClearance = mm(KENAR); d.m_HoleClearance = mm(0.20); d.m_HoleToHoleMin = mm(0.50); d.m_ViasMinAnnularWidth = mm(0.15)
    d.m_MinResolvedSpokes = 1                      # toprak pedleri izle de bağlı
    d.m_SolderMaskMinWidth = 0; d.m_SolderMaskExpansion = mm(0.04)
    n = d.m_NetSettings.GetDefaultNetclass()
    n.SetClearance(mm(ARA)); n.SetTrackWidth(mm(IZ)); n.SetViaDiameter(mm(VIA)); n.SetViaDrill(mm(DELIK))


def yerlestir(b):
    nets = {}
    for p in PARCALAR.values():
        for _, n in p["pinler"].values():
            if n and n not in nets:
                nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
    for ref, p in PARCALAR.items():
        lib, ad = p["fp"].split(":")
        f = pcbnew.FootprintLoad(os.path.join(KOK, "gozluk.pretty"), ad)
        f.SetFPID(pcbnew.LIB_ID(lib, ad)); f.SetReference(ref); f.SetValue(p["deger"])
        b.Add(f); x, y, a, yuz = YER[ref]
        f.SetPosition(V(x, y))
        if yuz == "B": f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetOrientationDegrees(a)
        for q in f.Pads():
            if q.GetNumber() in p["pinler"]:
                n = p["pinler"][q.GetNumber()][1]
                if n: q.SetNet(nets[n])
        f.Value().SetVisible(False)
        f.SetPath(pcbnew.KIID_PATH(f"/{sema.KOKID}/{sema.uid('s' + ref)}"))          # şemadaki sembolle eşle
        if ref[:2] in ("DP", "BT", "LS", "TP"): f.SetAttributes(f.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)
    return nets


def alan(b, x0, y0, x1, y1, katlar, **k):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for l in katlar: ls.AddLayer(l)
    z.SetLayerSet(ls); z.SetDoNotAllowTracks(k.get("iz", True)); z.SetDoNotAllowVias(k.get("via", True))
    z.SetDoNotAllowCopperPour(k.get("dolgu", True)); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): o.Append(V(*p))
    z.SetZoneName(k.get("ad", "")); b.Add(z)


def yonlendir(b, nets, tur=150, via=14, tohum=1, serbest=False):
    adlar = sorted(nets); no = {n: i + 1 for i, n in enumerate(adlar)}
    g = 0.1; L = [f"{round(UZ/g)+1} {round(EN/g)+1} {g} {ARA} {KENAR} {VIA/2} {len(adlar)}"]
    L += [f"{n} {0.3 if n in GUC else 0.2}" for n in adlar]
    pl = []
    for f in b.GetFootprints():
        for q in f.Pads():
            fk, bk = q.IsOnLayer(pcbnew.F_Cu), q.IsOnLayer(pcbnew.B_Cu)
            npth = q.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
            if not (fk or bk or npth): continue
            ps = pcbnew.SHAPE_POLY_SET(); q.TransformShapeToPolygon(ps, pcbnew.F_Cu if fk or npth else pcbnew.B_Cu, 0, mm(0.01), pcbnew.ERROR_OUTSIDE)
            o = ps.Outline(0)
            t = [(pcbnew.ToMM(o.CPoint(i).x) - OX, pcbnew.ToMM(o.CPoint(i).y) - OY) for i in range(o.PointCount())]
            nn_ = no.get(q.GetNetname(), 0)
            if serbest and f.GetReference() == "U1" and q.GetNumber() in HAVUZ: nn_ = -1 - list(HAVUZ).index(q.GetNumber())
            pl.append(f"{nn_} {2 if (fk and bk) or npth else 0 if fk else 1} {len(t)} " + " ".join(f"{x:.4f} {y:.4f}" for x, y in t))
    L.append(str(len(pl))); L += pl
    iz = []
    if serbest:
        hv = list(HAVUZ)
        for n in adlar:
            u = izinli(n)
            if u: iz.append(f"{no[n]} {len(u)} " + " ".join(str(hv.index(p) + 1) for p in u))
    ek = [str(len(iz))] + iz
    ya = [(2, 3, ANTEN_X, -1, UZ + 1, EN + 1)] + EK_YASAK
    L.append(str(len(ya))); L += ek
    for kat, tur_, x0, y0, x1, y1 in ya: L.append(f"{kat} {tur_} 4 {x0} {y0} {x1} {y0} {x1} {y1} {x0} {y1}")
    if "--girdi" in sys.argv:
        open(sys.argv[-1], "w").write("\n".join(L)); sys.exit()
    cikti = open(os.path.join(KOK, "uret/yol.txt")).read()      # yönlendiricinin kayıtlı sonucu
    if "C " in cikti: print("UYARI: kayıtlı yolda çakışma var")
    for s in cikti.splitlines():
        a = s.split()
        if a[0] == "A": ATAMA[adlar[int(a[1]) - 1]] = list(HAVUZ)[int(a[2]) - 1]; continue
        if a[0] == "C": CAK.append((int(a[1]), float(a[2]), float(a[3]), adlar[int(a[4]) - 1])); continue
        n = adlar[int(a[1]) - 1]
        if a[0] == "T":
            t = pcbnew.PCB_TRACK(b); t.SetLayer(pcbnew.B_Cu if a[2] == "1" else pcbnew.F_Cu)
            t.SetStart(V(float(a[3]), float(a[4]))); t.SetEnd(V(float(a[5]), float(a[6]))); t.SetWidth(mm(0.3 if n in GUC else 0.2))
        else:
            t = pcbnew.PCB_VIA(b); t.SetPosition(V(float(a[2]), float(a[3]))); t.SetWidth(mm(VIA)); t.SetDrill(mm(DELIK))
        t.SetNet(nets[n]); b.Add(t)
    for f in b.GetFootprints():                                 # seçilen modül pinleri
        if ATAMA and f.GetReference() == "U1":
            for q in f.Pads():
                if q.GetNumber() in HAVUZ: q.SetNet(nets.get(next((n for n, p in ATAMA.items() if p == q.GetNumber()), ""), b.FindNet(0)))
    return 1 if CAK else 0


EK_YASAK = [(2, 3, 43.0, -1, UZ, EN + 1)]     # antenin hemen önünden iz dolaşmasın
# Yönlendiricinin serbestçe dağıtabildiği modül pinleri: pad no -> GPIO
HAVUZ = {"4": 36, "5": 39, "6": 34, "7": 35, "8": 32, "9": 33, "10": 25, "11": 26, "12": 27, "13": 14, "14": 12,
         "16": 13, "17": 37, "18": 38, "28": 20, "29": 5, "31": 19, "26": 4, "33": 21, "36": 22}


def izinli(net):
    """Bir hattın bağlanabileceği modül pad'leri (veri sayfası kısıtları)."""
    if net.startswith("DOKUN") or net == "TAKINCA": g = (12, 14, 27, 33, 32)          # T5 T6 T7 T8 T9
    elif net == "PIL_OLC": g = (36, 39, 34, 35, 32, 33)                               # ADC1
    elif net in ("XCLK", "SIOC", "SIOD"): g = (32, 33, 25, 26, 27, 14, 13, 20, 19, 21, 22)  # çıkış; açılış pini değil
    elif net in ("VSYNC", "HREF", "PCLK", *[f"Y{i}" for i in range(2, 10)]):
        g = [v for v in HAVUZ.values() if v != 12]                                    # 12: açılışta düşük kalmalı
    elif net == "KAM_EN": g = (4, 13, 32, 33, 25, 26, 27, 20, 21, 22, 19)                # açılışta düşük/boşta
    else: return []
    return [k for k, v in HAVUZ.items() if v in g]

ATAMA = {}
CAK = []      # çözülemeyen çakışmalar (hata ayıklama)


def dik(b, gnd):
    """İki kattaki toprak adalarını, her adayı ana toprağa bağlayacak kadar via ile birbirine diker."""
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    zs = {z.GetLayer(): z for z in b.Zones() if not z.GetIsRuleArea()}
    ada = {}
    for l, z in zs.items():
        ps = z.GetFilledPolysList(l)
        ada[l] = [pcbnew.SHAPE_POLY_SET(ps.Outline(i)) for i in range(ps.OutlineCount())]
        for i, a in enumerate(ada[l]):
            for h in range(ps.HoleCount(i)): a.AddHole(ps.Hole(i, h))
    ana = {(l, i): (l, i) for l in ada for i in range(len(ada[l]))}
    def bul(a):
        while ana[a] != a: a = ana[a]
        return a
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    def icinde(l, p):
        for i, a in enumerate(ada[l]):
            if a.Collide(p, 0): return (l, i)
    engel = [(q, l) for f in b.GetFootprints() for q in f.Pads() for l in (F, B)
             if (q.IsOnLayer(l) or q.GetDrillSize().x) and (q.GetNetCode() != gnd.GetNetCode() or q.GetDrillSize().x)]
    gpad = [(q, l) for f in b.GetFootprints() for q in f.Pads() for l in (F, B)
            if q.IsOnLayer(l) and q.GetNetCode() == gnd.GetNetCode()]
    izler = [t for t in b.GetTracks() if t.GetNetCode() != gnd.GetNetCode() or t.Type() == pcbnew.PCB_VIA_T]
    # delikli pedler ve aynı ped üzerinden bağlı adalar
    aday = []
    for iy in range(8, int(EN * 10) - 7):
        for ix in range(8, int(ANTEN_X * 10) - 5):
            p = V(ix / 10, iy / 10)
            f, k = icinde(F, p), icinde(B, p)
            if f and k: aday.append((ix / 10, iy / 10, p, f, k))
    def uygun(p):
        c = pcbnew.SHAPE_CIRCLE(p, mm(VIA / 2)); a = mm(ARA + 0.01)
        for q, l in engel:
            if q.GetEffectiveShape(l).Collide(c, a): return False
            if q.GetDrillSize().x and (q.GetPosition() - p).EuclideanNorm() < mm(0.25 + DELIK / 2) + q.GetDrillSize().x / 2: return False
        for q, l in gpad:                                           # ped içine via koyma: lehim kaçar
            if q.GetEffectiveShape(l).Collide(c, mm(0.05)): return False
        for t in izler:
            for l in (F, B):
                if t.IsOnLayer(l) and t.GetEffectiveShape(l).Collide(c, a): return False
        return True
    n = 0
    for tur in (0, 1):                                              # 0: adaları birleştir, 1: boşluklara seyrek ek via
        for x, y, p, f, k in aday:
            if tur == 0 and bul(f) == bul(k): continue
            if tur == 1 and any(t.Type() == pcbnew.PCB_VIA_T and t.GetNetCode() == gnd.GetNetCode() and (t.GetPosition() - p).EuclideanNorm() < mm(4) for t in b.GetTracks()): continue
            if not uygun(p): continue
            t = pcbnew.PCB_VIA(b); t.SetPosition(p); t.SetWidth(mm(VIA)); t.SetDrill(mm(DELIK)); t.SetNet(gnd); b.Add(t); izler.append(t)
            ana[bul(f)] = bul(k); n += 1
    print("toprak diken via:", n, "ada:", {b.GetLayerName(l): len(v) for l, v in ada.items()})


def bos_hatlar(b):
    """Bağlantısız pad'lere KiCad'in şemadan verdiği adı yazar (şema-kart karşılaştırması temiz çıksın)."""
    for f in b.GetFootprints():
        p = PARCALAR[f.GetReference()]
        for q in f.Pads():
            no = q.GetNumber()
            if no in p["pinler"] and p["pinler"][no][1] is None:
                n = pcbnew.NETINFO_ITEM(b, f"unconnected-({f.GetReference()}-{p['pinler'][no][0]}-Pad{no})"); b.Add(n); q.SetNet(n)


YAZILAR = [  # yazı, x, y, yüz, açı
    ("+", 2.75, 13.95, "B", 0), ("-", 2.65, 10.6, "B", 0), ("+", 40.6, 1.2, "B", 0), ("-", 40.6, 3.9, "B", 0),
    ("TX", 33.8, 11.85, "B", 0), ("RX", 35.9, 11.85, "B", 0), ("3V3", 38.2, 11.85, "B", 0), ("EN", 40.3, 11.85, "B", 0),
    ("IO0", 28.35, 13.1, "B", 90), ("H+", 17.1, 12.9, "B", 90), ("H-", 19.75, 8.3, "B", 90),
    ("REMI v3", 34.6, 1.2, "B", 0), ("1", 3.75, 6.35, "F", 0), ("24", 17.2, 6.35, "F", 0),
]


def yazilar(b):
    for t, x, y, yuz, aci in YAZILAR:
        k = pcbnew.PCB_TEXT(b); k.SetText(t); k.SetPosition(V(x, y)); k.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); k.SetTextThickness(mm(0.13))
        k.SetLayer(pcbnew.B_SilkS if yuz == "B" else pcbnew.F_SilkS); k.SetMirrored(yuz == "B"); k.SetTextAngleDegrees(aci); b.Add(k)


def dolgu(b, nets):
    for kat in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(kat); z.SetNet(nets["GND"]); z.SetLocalClearance(mm(DOLGU)); z.SetMinThickness(mm(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
        o = z.Outline(); o.NewOutline()
        for p in ((0.25, 0.25), (ANTEN_X - 0.05, 0.25), (ANTEN_X - 0.05, EN - 0.25), (0.25, EN - 0.25)): o.Append(V(*p))
        b.Add(z)
    dik(b, nets["GND"])
    for z in b.Zones():
        if not z.GetIsRuleArea(): z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


def main():
    b = pcbnew.CreateEmptyBoard() if hasattr(pcbnew, "CreateEmptyBoard") else pcbnew.BOARD()
    kurallar(b); dis_hat(b); nets = yerlestir(b)
    alan(b, ANTEN_X, -0.5, UZ + 0.5, EN + 0.5, (pcbnew.F_Cu, pcbnew.B_Cu), ad="ANTEN")
    k = 0
    if "--yerlesim" not in sys.argv:
        t = [int(x) for x in sys.argv[1:] if x.isdigit()] or [1]
        k = yonlendir(b, nets, serbest="--serbest" in sys.argv, tohum=t[0], tur=t[1] if len(t) > 1 else 60)
        if not k:
            bos_hatlar(b); yazilar(b)
            pcbnew.SaveBoard(DOSYA, b); b = pcbnew.LoadBoard(DOSYA)      # dolgu yalnız yüklenmiş kartta çalışıyor
            dolgu(b, {"GND": b.FindNet("GND")})
    pcbnew.SaveBoard(DOSYA, b)
    if CAK:
        import collections
        for l in (0, 1, 2):
            print("FBV"[l]); h = collections.Counter((int(y), int(x)) for q, x, y, _ in CAK if q == l)
            for y in range(15): print("".join(f"{h[(y, x)]:3d}" if h[(y, x)] else "  ." for x in range(46)))
    return k


if __name__ == "__main__":
    sys.exit(main())
