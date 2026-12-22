"""dis_hat.svg: 1:1 ölçekli, iki yüzlü ölçülü çizim (kasa için). İki yüz de dış yüzden değil KENDİ önünden bakılarak çizilir."""
import os, pcbnew
from devre import PARCALAR
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(os.path.join(KOK, "gozluk_kart.kicad_pcb")); mm = pcbnew.ToMM
UZ, EN = 46.0, 14.5
AD = {"U1": "modül h2,6 (tahmin)", "J1": "kamera soketi h2,0", "J2": "USB-C h3,16", "U6": "amfi h1,75", "MK1": "mik.", "D1": "LED", "DP4": "takınca",
      "DP1": "dokunma ön", "DP2": "dokunma orta", "DP3": "dokunma arka", "BT1": "+", "BT2": "-", "BT3": "+", "BT4": "-", "LS1": "H+", "LS2": "H-"}
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="92mm" height="74mm" viewBox="-14 -12 92 74" font-family="sans-serif" font-size="1.5">',
     '<rect x="-14" y="-12" width="92" height="74" fill="#fff"/>']
def yazi(x, y, t, s=1.5, a="middle", r=0): o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" text-anchor="{a}"' + (f' transform="rotate({r} {x:.2f} {y:.2f})"' if r else "") + f'>{t}</text>')
def olcu(x0, y0, x1, y1, t):
    o.append(f'<path d="M{x0} {y0}L{x1} {y1}" stroke="#06c" stroke-width=".12"/>')
    for x, y in ((x0, y0), (x1, y1)): o.append(f'<path d="M{x-.4} {y+.4}L{x+.4} {y-.4}" stroke="#06c" stroke-width=".2"/>')
    if y0 == y1: yazi((x0 + x1) / 2, y0 + 1.8 if y0 > EN and y0 != 27.5 else y0 - .4, t)
    else: yazi(x0 - .5, (y0 + y1) / 2, t, r=-90)
for yuz, y0, bas in (("F", 0, "ŞAKAK YÜZÜ (modül tarafı), önünden bakış"), ("B", 30, "DIŞ YÜZ (dokunma tarafı), önünden bakış; menteşe sağda")):
    X = (lambda x: x) if yuz == "F" else (lambda x: UZ - x)
    yazi(-12, y0 - 7, bas, 2, "start")
    o.append(f'<rect id="kart_{yuz}" x="0" y="{y0}" width="{UZ}" height="{EN}" rx="1" fill="none" stroke="#000" stroke-width=".15"/>')
    for f in b.GetFootprints():
        r = f.GetReference(); arka = f.IsFlipped()
        if arka != (yuz == "B") and r[:2] != "LS": continue
        L = pcbnew.B_Fab if arka else pcbnew.F_Fab
        k = [g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() == L and g.GetClass() != "PCB_TEXT" and "TEXT" not in g.GetClass()] if r[:2] not in ("DP", "BT", "LS", "TP") else [p.GetBoundingBox() for p in f.Pads()]
        if not k: k = [p.GetBoundingBox() for p in f.Pads()]
        ax, bx = min(mm(q.GetLeft()) for q in k) - 100, max(mm(q.GetRight()) for q in k) - 100
        ay, by = min(mm(q.GetTop()) for q in k) - 100, max(mm(q.GetBottom()) for q in k) - 100
        x = min(X(ax), X(bx)); w = bx - ax
        o.append(f'<rect id="{r}" x="{x:.2f}" y="{y0+ay:.2f}" width="{w:.2f}" height="{by-ay:.2f}" fill="{"#fe9" if r[:2] in ("DP","BT","LS","TP") else "#ddd"}" fill-opacity=".6" stroke="#333" stroke-width=".08"/>')
        t = AD.get(r)
        if t: yazi(x + w / 2, y0 + (ay + by) / 2 + .4, t, 1.2 if w > 5 else .9)
    # mikrofon deliği ve anten
    mk = [p for f in b.GetFootprints() if f.GetReference() == "MK1" for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
    for p in mk: o.append(f'<circle cx="{X(mm(p.GetPosition().x)-100):.2f}" cy="{y0+mm(p.GetPosition().y)-100:.2f}" r="{mm(p.GetDrillSize().x)/2:.2f}" fill="#c00"/>'); print("mik deliği", mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 100, mm(p.GetDrillSize().x))
    a = min(X(43.3), X(46)); o.append(f'<rect x="{a}" y="{y0}" width="2.7" height="{EN}" fill="#0a0" fill-opacity=".15"/>')
    yazi(a + 1.5, y0 + EN / 2, "anten: bakır yok", 1, r=-90)
    olcu(0, y0 - 2.5, UZ, y0 - 2.5, "46,0"); olcu(-3, y0, -3, y0 + EN, "14,5")
olcu(0, 17.5, 7.5, 17.5, "USB merkezi 7,5"); olcu(20.4, 47.5, 44.8, 47.5, "dokunma 24,4"); yazi(-12, 52, "Kart kalınlığı 0,8. Soket kapağı açıkken 3,0. Köşe R1. Ölçek 1:1 mm. Kırmızı: mikrofon deliği (dış yüze).", 1.6, "start")
yazi(-12, 54.8, "Kamera kablosu şakak yüzünde ÜST kenardan çıkar, 1-1,5 mm taşıp kıvrılır. USB alt kenardan 0,4 taşar.", 1.6, "start")
yazi(-12, 57.6, "Dış yüzde en yüksek parça SOT-23-5: tipik 1,15, en çok 1,45. x menteşeden arkaya, y üst kenardan aşağı.", 1.6, "start")
o.append("</svg>"); open(os.path.join(KOK, "dis_hat.svg"), "w").write("\n".join(o))
