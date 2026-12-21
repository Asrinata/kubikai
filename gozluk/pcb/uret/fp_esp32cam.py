#!/usr/bin/env python3
"""ESP32-CAM (AI-Thinker) için kart yönünde footprint üretir: gozluk.pretty/ESP32-CAM_AIThinker_Duz.kicad_mod

Koordinatlar (footprint orijini = 3V3 pini):
  +X  = kartın arkası (anten ucu), -X = ön (5V/3V3 ucu, kamera FPC tarafı)
  3V3 sırası Y=0 ; 5V sırası Y=22.86  (üstten bakış, bileşen/kamera yüzü yukarı)
Kaynak: AZ-Delivery ESP32-Cam veri sayfası pinout çizimi + KiCad kütüphanesi MR !2289
(Ai-Thinker_ESP32-CAM: pin 2.54, sıralar arası 22.86 mm, ilk pin kısa kenardan 4.58 mm).
"""
import os

P = 2.54
ROW = 22.86
L_ISIM = ["5V", "GND", "IO12", "IO13", "IO15", "IO14", "IO2", "IO4"]       # ped 1..8, Y=22.86
R_ISIM = ["3V3", "IO16", "IO0", "GND", "VCC", "U0R", "U0T", "GND"]         # ped 9..16, Y=0
X0, X1 = -4.58, 35.92        # kısa kenarlar (40.5 mm)
Y0, Y1 = -2.07, ROW + 2.07   # uzun kenarlar (27 mm)
PAD, DRILL = 1.7, 1.0


def pad(num, x, y, shape="circle"):
    return (f'\t(pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {PAD} {PAD}) (drill {DRILL})'
            f' (layers "*.Cu" "*.Mask") (remove_unused_layers no))\n')


def line(x1, y1, x2, y2, layer, w=0.12):
    return (f'\t(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid))'
            f' (layer "{layer}"))\n')


def rect(x1, y1, x2, y2, layer, w=0.12):
    return (f'\t(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid))'
            f' (fill no) (layer "{layer}"))\n')


def text(kind, s, x, y, layer, size=1.0, hide=False):
    h = " (hide yes)" if hide else ""
    if kind == "user":
        return (f'\t(fp_text user "{s}" (at {x:.3f} {y:.3f}) (layer "{layer}")'
                f' (effects (font (size {size} {size}) (thickness {size*0.15:.3f}))))\n')
    return (f'\t(property "{kind}" "{s}" (at {x:.3f} {y:.3f} 0) (layer "{layer}"){h}'
            f' (effects (font (size {size} {size}) (thickness {size*0.15:.3f}))))\n')


def main(out_dir):
    s = '(footprint "ESP32-CAM_AIThinker_Duz"\n\t(version 20241229)\n\t(generator "gozluk_uret")\n\t(layer "F.Cu")\n'
    s += '\t(descr "AI-Thinker ESP32-CAM, 2x8 pin, karta pinleriyle duz lehim (disi header yok). 27x40.5 mm. On = 5V/3V3 ucu (kamera FPC)")\n'
    s += '\t(tags "ESP32-CAM OV2640 AI-Thinker")\n'
    s += text("Reference", "REF**", 15.0, 11.43, "F.SilkS", 1.0, hide=True)
    s += text("Value", "ESP32-CAM", 15.0, 13.0, "F.Fab", 1.0)
    s += text("Footprint", "", 0, 0, "F.Fab", 1.0, hide=True)
    s += text("Datasheet", "", 0, 0, "F.Fab", 1.0, hide=True)
    s += text("Description", "", 0, 0, "F.Fab", 1.0, hide=True)
    s += '\t(attr through_hole)\n\t(duplicate_pad_numbers_are_jumpers yes)\n'
    # dış hat
    s += rect(X0, Y0, X1, Y1, "F.Fab", 0.1)
    s += rect(X0 - 0.25, Y0 - 0.25, X1 + 0.25, Y1 + 0.25, "F.CrtYd", 0.05)
    # serigrafi: kart köşeleri (pedlerin üstüne çizmeden)
    for (x, y, dx, dy) in [(X0, Y0, 1, 1), (X0, Y1, 1, -1), (X1, Y0, -1, 1), (X1, Y1, -1, -1)]:
        s += line(x, y, x + 3 * dx, y, "F.SilkS")
        s += line(x, y, x, y + 3 * dy, "F.SilkS")
    # anten bölgesi ve FPC konnektörü (Fab katmanı, yalnız bilgi)
    s += rect(29.0, Y0 + 0.3, X1 - 0.3, Y1 - 0.3, "F.Fab", 0.1)
    s += text("user", "ANTEN", 32.4, 11.43, "F.Fab", 1.0)
    s += rect(19.05, 3.18, 23.50, 19.69, "F.Fab", 0.1)
    s += text("user", "FPC", 21.3, 11.43, "F.Fab", 0.8)
    s += f'\t(fp_circle (center 6.95 11.43) (end 10.76 11.43) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    s += text("user", "KAMERA", 6.95, 11.43, "F.Fab", 0.8)
    s += f'\t(fp_circle (center 24.6 0) (end 25.85 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    # pin 1 işareti (5V)
    s += line(-1.6, ROW + 1.1, -1.6, ROW - 1.1, "F.SilkS", 0.2)
    for i, _ in enumerate(L_ISIM):
        s += pad(i + 1, i * P, ROW, "rect" if i == 0 else "circle")
    for i, ad in enumerate(R_ISIM):
        s += pad("2" if ad == "GND" else i + 9, i * P, 0.0)
    s += ('\t(model "${KIPRJMOD}/3d/esp32cam.wrl"\n\t\t(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n')
    s += ")\n"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "ESP32-CAM_AIThinker_Duz.kicad_mod"), "w") as f:
        f.write(s)


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(__file__), "..", "gozluk.pretty"))
