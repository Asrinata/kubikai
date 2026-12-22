#!/usr/bin/env python3
"""devre.py listesinden KiCad şemasını (gozluk_kart.kicad_sch), sembol kütüphanesini ve kütüphane tablolarını üretir."""
import os, uuid
from devre import PARCALAR

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AD = "gozluk_kart"
NS = uuid.UUID("6f1c2f0e-0c1b-4c58-9a7e-5d3f0a4b7c11")
uid = lambda s: str(uuid.uuid5(NS, s))
KOKID = uid("kok")
YAZI = "(effects (font (size 1.27 1.27)))"
G = 2.54

# bölüm başlığı, sayfadaki yeri, parçaları
BOLUM = [
    ("BEYİN: T-Micro32 Plus", 40, 30, ["U1"]),
    ("Açılış ve besleme süzgeci", 40, 175, ["R4", "C7", "C6"]),
    ("USB-C ve şarj (100 mA)", 150, 30, ["J2", "R1", "R2", "C1", "U2", "R3", "C2"]),
    ("Pil, pil ölçümü", 150, 215, ["BT1", "BT2", "BT3", "BT4", "R10", "R11", "C14"]),
    ("Regülatörler (kamera beslemesi KAM_EN ile)", 245, 30, ["U3", "C3", "C4", "U4", "C9", "U5", "C10", "C8", "R6"]),
    ("Uyarı LED'i: kamera beslemesine donanımla bağlı", 245, 265, ["R12", "D1"]),
    ("Kamera soketi (OV2640, 24 pin 0,5 mm)", 345, 30, ["J1", "R7", "R8"]),
    ("Ses", 345, 180, ["U6", "MK1", "C13", "R13", "LS1", "LS2"]),
    ("Dokunma ve takınca algılama", 445, 30, ["DP1", "DP2", "DP3", "DP4"]),
    ("Programlama pedleri", 445, 125, ["TP1", "TP2", "TP3", "TP4", "TP5", "TP6"]),
]

CIKIS = {("U2", "3"), ("U3", "5"), ("U4", "5"), ("U5", "5")}
GIRIS = {("U3", "3"), ("U4", "3"), ("U5", "3"), ("U6", "1"), ("U6", "2"), ("U6", "3"), ("U6", "4"), ("MK1", "1"), ("MK1", "2"),
         ("MK1", "4"), ("U1", "3"), ("U1", "4"), ("U1", "5"), ("U1", "6"), ("U1", "7")}


def tip(ref, no, net):
    if net is None and (ref, no) != ("U1", "32"): return "no_connect" if ref != "U2" else "output"
    if (ref, no) in CIKIS: return "power_out"
    if (ref, no) in GIRIS: return "input"
    if (ref, no) == ("MK1", "6"): return "tri_state"
    if ref[0] == "U" or ref == "MK1":
        if net in ("GND", "3V3", "VBAT", "5V"): return "power_in"
        if ref == "U1" and net: return "bidirectional"
        if ref == "U6": return "output"
    return "passive"


def sema_adi(ref, p):
    if ref[0] in "RC" and ref[1:].isdigit(): return {"R": "Direnc", "C": "Kondansator"}[ref[0]]
    if ref[:2] in ("DP", "BT", "LS", "TP"): return "Ped"
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in p["deger"]) + ("" if ref[0] != "D" else "")


def duzen(ref, p):
    """Pinleri kutunun soluna ve sağına dağıtır: no -> (x, y, yön)."""
    nolar = list(p["pinler"])
    if len(nolar) == 1: return {nolar[0]: (-5.08, 0, 0)}, (2.54, 1.27)
    if ref == "J1": sol, sag = [], nolar
    elif ref == "U1": sol, sag = nolar[:15] + nolar[15:21], nolar[21:]
    else: k = (len(nolar) + 1) // 2; sol, sag = nolar[:k], nolar[k:]
    n = max(len(sol), len(sag)); w = 3.81 if len(nolar) == 2 else 10.16 if ref != "U1" else 15.24
    ust = round((n - 1) / 2) * G; y = {}
    for i, a in enumerate(sol): y[a] = (-(w + G), ust - i * G, 0)
    for i, a in enumerate(sag): y[a] = (w + G, ust - i * G, 180)
    return y, (w, ust + G if n > 1 else 1.27)


def sembol(ref, p):
    ad = sema_adi(ref, p); yer, (w, h) = duzen(ref, p); n = len(p["pinler"])
    alt = h if n == 1 or n == 2 else max(h, h)
    ymin = min(v[1] for v in yer.values()) - (1.27 if n <= 2 else G)
    s = f'(symbol "gozluk:{ad}" (pin_names (offset 0.5){" hide" if n <= 2 else ""}){" (pin_numbers hide)" if n == 1 else ""} (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    for k, v, gor in (("Reference", "TP" if ad == "Ped" else ref.rstrip("0123456789"), 0), ("Value", ad, 0), ("Footprint", "", 1), ("Datasheet", "", 1), ("Description", "", 1)):
        s += f'  (property "{k}" "{v}" (at 0 0 0) (effects (font (size 1.27 1.27)){" (hide yes)" if gor else ""}))\n'
    s += f'  (symbol "{ad}_0_1" (rectangle (start {-w} {alt}) (end {w} {ymin}) (stroke (width 0.2) (type default)) (fill (type background))))\n'
    s += f'  (symbol "{ad}_1_1"\n'
    for no, (x, y, a) in yer.items():
        pad, net = p["pinler"][no]
        boy = 2.54
        s += f'    (pin {tip(ref, no, net)} line (at {x} {y} {a}) (length {boy}) (name "{pad}" {YAZI}) (number "{no}" {YAZI}))\n'
    return ad, s + "  )\n)", yer, h, ymin


def main():
    semboller, govde = {}, []
    def alan(ad, v, x, y, gizli=False, just=""):
        return f'  (property "{ad}" "{v}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)){just}{" (hide yes)" if gizli else ""}))\n'
    kalan = set(PARCALAR)
    def etiket(net, x, y, sola, k):
        a, j = (180, "right") if sola else (0, "left")
        govde.append(f'(global_label "{net}" (shape passive) (at {x:.2f} {y:.2f} {a}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{uid("l" + k)}")\n'
                     f'  (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))))')
    r = lambda v: round(v / 1.27) * 1.27
    for bas, bx, by, liste in BOLUM:
        govde.append(f'(text "{bas}" (exclude_from_sim no) (at {bx - 18:.2f} {by - 8:.2f} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)) (uuid "{uid("t" + bas)}"))')
        y0 = by
        for ref in liste:
            kalan.discard(ref); p = PARCALAR[ref]; ad, s, yer, h, ymin = sembol(ref, p)
            if ad in semboller and semboller[ad] != s: raise SystemExit(f"sembol çakıştı: {ref} {ad}")
            semboller[ad] = s
            X, Y = r(bx + 5), r(y0 + h + 1.5); y0 = Y - ymin + 5.5
            u = uid("s" + ref)
            t = (f'(symbol (lib_id "gozluk:{ad}") (at {X:.2f} {Y:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if ref[:2] in ("DP", "BT", "LS", "TP") else "yes"}) (on_board yes) (dnp no) (uuid "{u}")\n'
                 + alan("Reference", ref, X, Y - h - 1.4) + alan("Value", p["deger"], X, Y - ymin + 1.6) + alan("Footprint", p["fp"], X, Y, True)
                 + alan("Datasheet", "", X, Y, True) + alan("Description", p["aciklama"], X, Y, True) + alan("LCSC", p["lcsc"] or "", X, Y, True))
            for no in yer: t += f'  (pin "{no}" (uuid "{uid("p" + ref + no)}"))\n'
            t += f'  (instances (project "{AD}" (path "/{KOKID}" (reference "{ref}") (unit 1))))\n)'
            govde.append(t)
            for no, (px, py, a) in yer.items():
                net = p["pinler"][no][1]; x, y = X + px, Y - py
                if net: etiket(net, x, y, a == 0, ref + no)
                else: govde.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid("n" + ref + no)}"))')
    assert not kalan, kalan
    # ERC için güç kaynağı işaretleri
    semboller["PWR_FLAG"] = ('(symbol "gozluk:PWR_FLAG" (power) (pin_numbers hide) (pin_names (offset 0) hide) (exclude_from_sim no) (in_bom no) (on_board yes)\n'
        '  (property "Reference" "#FLG" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n  (property "Value" "PWR_FLAG" (at 0 3 0) (effects (font (size 1.27 1.27))))\n'
        '  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n  (property "Description" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '  (symbol "PWR_FLAG_0_0" (pin power_out line (at 0 0 90) (length 0) (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27))))))\n'
        '  (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))))')
    govde.append(f'(text "Güç kaynağı işaretleri (ERC)" (exclude_from_sim no) (at 427 222 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)) (uuid "{uid("tf")}"))')
    for i, net in enumerate(("5V", "GND")):
        X, Y = r(440 + 25 * i), r(235)
        govde.append(f'(symbol (lib_id "gozluk:PWR_FLAG") (at {X:.2f} {Y:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board yes) (dnp no) (uuid "{uid("f" + net)}")\n'
                     + alan("Reference", f"#FLG0{i+1}", X, Y, True) + alan("Value", "PWR_FLAG", X, Y - 4) + alan("Footprint", "", X, Y, True) + alan("Datasheet", "", X, Y, True) + alan("Description", "", X, Y, True)
                     + f'  (pin "1" (uuid "{uid("fp" + net)}"))\n  (instances (project "{AD}" (path "/{KOKID}" (reference "#FLG0{i+1}") (unit 1))))\n)')
        etiket(net, X, Y, False, "f" + net)
    bas = '(version 20250114) (generator "eeschema") (generator_version "9.0")'
    sch = (f'(kicad_sch {bas} (uuid "{KOKID}") (paper "A2")\n(title_block (title "Remi Gözlük v3 kartı") (date "2026-12-22") (rev "1") (comment 1 "uret/sema.py ile devre.py listesinden üretildi"))\n(lib_symbols\n'
           + "\n".join(semboller.values()) + "\n)\n" + "\n".join(govde) + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n')
    yaz = lambda n, t: open(os.path.join(KOK, n), "w").write(t)
    yaz(AD + ".kicad_sch", sch)
    yaz("gozluk.kicad_sym", '(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n' + "\n".join(v.replace('(symbol "gozluk:', '(symbol "', 1) for v in semboller.values()) + "\n)\n")
    yaz("sym-lib-table", '(sym_lib_table\n  (version 7)\n  (lib (name "gozluk")(type "KiCad")(uri "${KIPRJMOD}/gozluk.kicad_sym")(options "")(descr "Gözlük sembolleri"))\n)\n')
    yaz("fp-lib-table", '(fp_lib_table\n  (version 7)\n  (lib (name "gozluk")(type "KiCad")(uri "${KIPRJMOD}/gozluk.pretty")(options "")(descr "Gözlük ayak izleri"))\n)\n')


if __name__ == "__main__": main()
