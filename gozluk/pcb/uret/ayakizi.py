"""gozluk.pretty içindeki ayak izlerini üretir (elle lehim için uzatılmış pad'ler)."""
import os, re, shutil
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETTY = os.path.join(KOK, "gozluk.pretty")
KI = "/usr/share/kicad/footprints"


def bas(ad, acik, icerik, ozellik="smd"):
    t = f'''(footprint "{ad}" (version 20241229) (generator "gozluk") (layer "F.Cu")
  (descr "{acik}") (attr {ozellik})
  (property "Reference" "REF**" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (property "Value" "{ad}" (at 0 1.2 0) (layer "F.Fab") hide (effects (font (size 0.8 0.8) (thickness 0.12))))
{icerik})
'''
    open(os.path.join(PRETTY, ad + ".kicad_mod"), "w").write(t)


def pad(n, x, y, w, h, sekil="roundrect", kat='"F.Cu" "F.Mask" "F.Paste"'):
    rr = " (roundrect_rratio 0.2)" if sekil == "roundrect" else ""
    return f'  (pad "{n}" smd {sekil} (at {x:.3f} {y:.3f}) (size {w} {h}) (layers {kat}){rr})\n'


def kutu(x0, y0, x1, y1, kat, w=0.1):
    return (f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill no) (layer "{kat}"))\n')


def model(yol, xyz=(0, 0, 0), rot=(0, 0, 0)):
    f = lambda t: " ".join(map(str, t))
    return f'  (model "{yol}" (offset (xyz {f(xyz)})) (scale (xyz 1 1 1)) (rotate (xyz {f(rot)})))\n'


def modul():
    """T-Micro32 Plus: anten yukarıda (-y). Aralık/oran LilyGO ürün fotoğrafından, genişlik 13 x 19 satıcı listesinden."""
    s = ""
    for i in range(15):
        y = -7 + i
        s += pad(1 + i, -6.35, y, 1.3, 0.6)
        s += pad(38 - i, 6.35, y, 1.3, 0.6)
    for i in range(8):
        if i in (3, 4): continue   # 19 ve 20 modülde bağlantısız: pad yok, altından iz geçiyor
        s += pad(16 + i, -3.5 + i, 8.55, 0.6, 1.4)
    # y: ilk pin merkezi üst kenardan 3,37; boy 18,8
    s += kutu(-6.5, -10.37, 6.5, 8.43, "F.Fab") + kutu(-7.05, -10.4, 7.05, 9.3, "F.CrtYd", 0.05)
    s += kutu(-5.0, -5.6, 5.1, 7.4, "F.Fab") + kutu(0.2, -10.1, 5.6, -8.0, "F.Fab")
    s += '  (fp_text user "ANTEN" (at 2.9 -9 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    s += model("${KIPRJMOD}/3d/t_micro32.step", (0, 0.97, 0))
    bas("T-Micro32_Plus", "LilyGO T-Micro32 Plus, kenar delikli, 1.0 mm aralik", s)


def fpc():
    """XY-FPC-0.5-FB-24P (XYECONN çizimi F-RD-18A): C=11.5 D=14.6 A=15.5. Kablo girişi +y tarafında.
    Bacak pad'i dışa 0,4 mm uzatıldı."""
    s = "".join(pad(25 - (i + 1), -5.75 + 0.5 * i, -0.2, 0.3, 1.6, "rect") for i in range(24))
    s += pad("MP1", 7.3, 3.25, 2.0, 1.8) + pad("MP2", -7.3, 3.25, 2.0, 1.8)
    s += kutu(-7.75, 0.2, 7.75, 5.1, "F.Fab") + kutu(-8.4, -1.1, 8.4, 5.2, "F.CrtYd", 0.05)
    s += model("${KIPRJMOD}/3d/fpc24.step")
    bas("FPC_24P_0.5_XY-FB", "24P 0.5 mm FPC, H2.0, arka kapakli, cift temas", s)


def pedler():
    ic = '"F.Cu" "F.Mask"'
    bas("Ped_Delikli_1.4", "delikli kablo pedi",
        '  (pad "1" thru_hole circle (at 0 0) (size 1.35 1.35) (drill 0.7) (layers "*.Cu" "*.Mask"))\n'
        + kutu(-.8, -.8, .8, .8, "F.CrtYd", 0.05), "through_hole exclude_from_pos_files")
    for ad, w, h in (("Dokunma_8.0x2.6", 8.0, 2.6), ("Dokunma_5.4x2.4", 5.4, 2.4), ("Ped_1.6", 1.6, 1.6)):
        k = '"F.Cu"' if ad == "Dokunma_8.0x2.6" else ic
        # dokunma pad'i maskeli kalır, altın kaplama gerekmez; ortasında folyo lehimlemek için küçük açıklık
        s = pad(1, 0, 0, w, h, "roundrect", k)
        if ad.startswith("Dokunma_8"):
            s += pad(1, 0, 0, 1.5, 1.5, "roundrect", '"F.Mask"').replace('(pad "1"', '(pad ""')
        bas(ad, "ped", s + kutu(-w / 2, -h / 2, w / 2, h / 2, "F.CrtYd", 0.05), "smd exclude_from_pos_files")
    bas("Test_1.5", "test pedi", pad(1, 0, 0, 1.5, 1.5, "circle", ic) + kutu(-.8, -.8, .8, .8, "F.CrtYd", 0.05),
        "smd exclude_from_pos_files")


def kopya(lib, ad, yeni, degis=()):
    t = open(f"{KI}/{lib}.pretty/{ad}.kicad_mod").read().replace(f'(footprint "{ad}"', f'(footprint "{yeni}"', 1)
    for a, b in degis:
        t, n = re.subn(a, b, t)
        assert n, (ad, a)
    # serigrafi kart çok sıkışık olduğu için kart dosyasında ayrıca yazılıyor
    t = re.sub(r'\t\(fp_(line|arc|poly|circle|rect)\n(?:\t\t.*\n)*?\t\t\(layer "F\.SilkS"\)\n(?:\t\t.*\n)*?\t\)\n', '', t)
    t = t.replace('(layer "F.SilkS")', '(layer "F.Fab")')
    open(os.path.join(PRETTY, yeni + ".kicad_mod"), "w").write(t)


if __name__ == "__main__":
    shutil.rmtree(PRETTY, ignore_errors=True); os.makedirs(PRETTY)
    modul(); fpc(); pedler()
    kopya("Resistor_SMD", "R_0603_1608Metric_Pad0.98x0.95mm_HandSolder", "R_0603_Elle")
    kopya("Capacitor_SMD", "C_0603_1608Metric_Pad1.08x0.95mm_HandSolder", "C_0603_Elle")
    kopya("LED_SMD", "LED_0603_1608Metric", "LED_0603_Elle")
    kopya("Package_TO_SOT_SMD", "SOT-23-5", "SOT-23-5_Elle")
    kopya("Package_SO", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm", "ESOP-8_Elle", [("EP2.41x3.3mm.step", "EP2.41x3.81mm.step")])
    kopya("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-17", "USB_C_6P_TYPE-C-31-M-17", [("USB_C_Receptacle_HRO_TYPE-C-31-M-17.step", "USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.step")])
    kopya("Sensor_Audio", "InvenSense_ICS-43434-6_3.5x2.65mm", "ICS-43434")
