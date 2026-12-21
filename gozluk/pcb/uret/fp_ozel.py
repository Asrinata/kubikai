#!/usr/bin/env python3
"""Yatırılarak lehimlenen delikli parçalar için footprint'ler (gozluk.pretty).

Gözlük sapı ince (~9 mm) olduğu için elektrolitikler, TO-92 regülatör ve 22 nF kondansatör
bacakları 90° bükülüp karta yatırılır. Footprint'lerin courtyard'ı yatık gövdeyi kapsar,
böylece DRC gövdelerin çakışmadığını denetler. Gövde her zaman -Y yönüne yatar
(footprint döndürülerek yön seçilir).
"""
import os

KIS = "${KICAD9_3DMODEL_DIR}"


def pad(num, x, y, size, drill, shape="circle"):
    return (f'\t(pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size} {size}) (drill {drill})'
            f' (layers "*.Cu" "*.Mask") (remove_unused_layers no))\n')


def rect(x1, y1, x2, y2, layer, w=0.12):
    return (f'\t(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid))'
            f' (fill no) (layer "{layer}"))\n')


def line(x1, y1, x2, y2, layer, w=0.12):
    return (f'\t(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid))'
            f' (layer "{layer}"))\n')


def prop(k, v, x, y, layer, hide=False, size=0.8):
    h = " (hide yes)" if hide else ""
    return (f'\t(property "{k}" "{v}" (at {x:.3f} {y:.3f} 0) (layer "{layer}"){h}'
            f' (effects (font (size {size} {size}) (thickness {size*0.15:.3f}))))\n')


def footprint(name, descr, pads, body, model=None, ref_xy=(0, 1.8), plus=None):
    """pads: [(num, x, y, size, drill, shape)], body: (x1,y1,x2,y2) yatık gövde."""
    bx1, by1, bx2, by2 = body
    s = f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "gozluk_uret")\n\t(layer "F.Cu")\n'
    s += f'\t(descr "{descr}")\n'
    s += prop("Reference", "REF**", ref_xy[0], ref_xy[1], "F.SilkS")
    s += prop("Value", name, (bx1 + bx2) / 2, (by1 + by2) / 2, "F.Fab")
    s += prop("Footprint", "", 0, 0, "F.Fab", hide=True)
    s += prop("Datasheet", "", 0, 0, "F.Fab", hide=True)
    s += prop("Description", "", 0, 0, "F.Fab", hide=True)
    s += '\t(attr through_hole)\n'
    s += rect(bx1, by1, bx2, by2, "F.Fab", 0.1)
    # serigrafi: gövdenin pedlerden uzak kısmı
    s += rect(bx1, by1, bx2, by2 + 0.0, "F.SilkS", 0.12) if by2 < min(p[2] for p in pads) - 1.2 else ""
    if plus:
        s += line(plus[0] - 0.5, plus[1], plus[0] + 0.5, plus[1], "F.SilkS")
        s += line(plus[0], plus[1] - 0.5, plus[0], plus[1] + 0.5, "F.SilkS")
    xs = [p[1] for p in pads] + [bx1, bx2]
    ys = [p[2] for p in pads] + [by1, by2]
    r = max(p[3] for p in pads) / 2
    cx1, cx2 = min(min(xs), min(p[1] for p in pads) - r), max(max(xs), max(p[1] for p in pads) + r)
    cy1, cy2 = min(ys), max(max(ys), max(p[2] for p in pads) + r)
    s += rect(cx1 - 0.25, cy1 - 0.25, cx2 + 0.25, cy2 + 0.25, "F.CrtYd", 0.05)
    s += '\t(fp_text user "${REFERENCE}" (at %.3f %.3f) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.09))))\n' % (
        (bx1 + bx2) / 2, (by1 + by2) / 2 + 0.8)
    for p in pads:
        s += pad(*p)
    if model:
        path, off, rot = model
        s += (f'\t(model "{path}"\n\t\t(offset (xyz {off[0]} {off[1]} {off[2]})) (scale (xyz 1 1 1))'
              f' (rotate (xyz {rot[0]} {rot[1]} {rot[2]})))\n')
    s += ")\n"
    return s


def main(out):
    os.makedirs(out, exist_ok=True)
    fps = {}
    # 100 µF elektrolitik 5x11 mm, bacak aralığı 2 mm, yatık
    fps["CP_Yatik_D5.0mm_L11mm_P2.00mm"] = footprint(
        "CP_Yatik_D5.0mm_L11mm_P2.00mm",
        "Elektrolitik 5x11 mm, P2.0, bacaklar bukulup karta yatirilir (govde -Y)",
        [("1", 0, 0, 1.55, 0.8, "rect"), ("2", 2.0, 0, 1.55, 0.8, "circle")],
        (-1.5, -12.6, 3.5, -1.4),
        (f"{KIS}/Capacitor_THT.3dshapes/CP_Radial_D5.0mm_P2.00mm.wrl", (0, 1.3, 2.5), (90, 0, 0)),
        ref_xy=(1.0, 1.9), plus=(-1.0, 1.6))
    # aynısı, + ucu sağda (yerleşimde kutup yönü için)
    fps["CP_Yatik_D5.0mm_L11mm_P2.00mm_Ters"] = footprint(
        "CP_Yatik_D5.0mm_L11mm_P2.00mm_Ters",
        "Elektrolitik 5x11 mm, P2.0, yatik (govde -Y), + bacak sagda",
        [("1", 2.0, 0, 1.55, 0.8, "rect"), ("2", 0, 0, 1.55, 0.8, "circle")],
        (-1.5, -12.6, 3.5, -1.4),
        (f"{KIS}/Capacitor_THT.3dshapes/CP_Radial_D5.0mm_P2.00mm.wrl", (2.0, 1.3, 2.5), (90, 0, 180)),
        ref_xy=(1.0, 1.9), plus=(3.0, 1.6))
    # 10 µF elektrolitik 4x7 mm, yatık
    fps["CP_Yatik_D4.0mm_L7mm_P2.00mm"] = footprint(
        "CP_Yatik_D4.0mm_L7mm_P2.00mm",
        "Elektrolitik 4x7 mm (ya da 5x11 sigarsa), P2.0, yatik (govde -Y)",
        [("1", 0, 0, 1.55, 0.8, "rect"), ("2", 2.0, 0, 1.55, 0.8, "circle")],
        (-1.0, -8.6, 3.0, -1.4),
        (f"{KIS}/Capacitor_THT.3dshapes/CP_Radial_D4.0mm_P2.00mm.wrl", (0, 1.3, 2.0), (90, 0, 0)),
        ref_xy=(1.0, 1.9), plus=(-1.0, 1.6))
    # TO-92 (HT7333) düz yüzü yukarı yatık, bacak 2.54
    fps["TO-92_Yatik_P2.54mm"] = footprint(
        "TO-92_Yatik_P2.54mm",
        "TO-92, bacaklar 2.54 aralikla acilip govde karta yatirilir (duz yuz yukari, govde -Y)",
        [("1", 0, 0, 1.8, 0.8, "rect"), ("2", 2.54, 0, 1.8, 0.8, "circle"), ("3", 5.08, 0, 1.8, 0.8, "circle")],
        (0.14, -6.4, 4.94, -1.4),
        (f"{KIS}/Package_TO_SOT_THT.3dshapes/TO-92_Inline_Wide.wrl", (0, 1.4, 1.0), (-90, 0, 0)),
        ref_xy=(2.54, 1.9))
    # 22 nF seramik mercimek, yatık
    fps["C_Disc_Yatik_P2.50mm"] = footprint(
        "C_Disc_Yatik_P2.50mm",
        "Seramik mercimek kondansator (22 nF, 223) 4x2.5 mm, P2.5, yatik (govde -Y)",
        [("1", 0, 0, 1.8, 0.8, "circle"), ("2", 2.5, 0, 1.8, 0.8, "circle")],
        (-0.75, -5.4, 3.25, -1.4),
        (f"{KIS}/Capacitor_THT.3dshapes/C_Disc_D3.8mm_W2.6mm_P2.50mm.wrl", (0, 1.4, 1.3), (90, 0, 0)),
        ref_xy=(1.25, 1.9))
    # Kablo pedleri ve tel köprü (jumper) pedleri: delikli, Ø1.7 / 1.0 mm, sıkı courtyard
    def ped_dizisi(isim, aciklama, konumlar):
        pads = [(str(i + 1), x, y, 1.7, 1.0, "rect" if i == 0 else "circle") for i, (x, y) in enumerate(konumlar)]
        xs = [p[1] for p in pads]; ys = [p[2] for p in pads]
        s = f'(footprint "{isim}"\n\t(version 20241229)\n\t(generator "gozluk_uret")\n\t(layer "F.Cu")\n'
        s += f'\t(descr "{aciklama}")\n'
        s += prop("Reference", "REF**", min(xs), min(ys) - 1.6, "F.SilkS", hide=True)
        s += prop("Value", isim, min(xs), max(ys) + 1.6, "F.Fab", hide=True)
        s += prop("Footprint", "", 0, 0, "F.Fab", hide=True)
        s += prop("Datasheet", "", 0, 0, "F.Fab", hide=True)
        s += prop("Description", "", 0, 0, "F.Fab", hide=True)
        s += '\t(attr through_hole)\n'
        s += rect(min(xs) - 1.1, min(ys) - 1.1, max(xs) + 1.1, max(ys) + 1.1, "F.CrtYd", 0.05)
        s += rect(min(xs) - 0.9, min(ys) - 0.9, max(xs) + 0.9, max(ys) + 0.9, "F.Fab", 0.1)
        for p in pads:
            s += pad(*p)
        return s + ")\n"
    P = 2.54
    fps["Ped_1x01"] = ped_dizisi("Ped_1x01", "Kablo lehim pedi, tek", [(0, 0)])
    fps["Ped_1x02_P2.54mm"] = ped_dizisi("Ped_1x02_P2.54mm", "Kablo lehim pedleri 1x2, 2.54 mm", [(0, 0), (0, P)])
    fps["Ped_1x04_P2.54mm"] = ped_dizisi("Ped_1x04_P2.54mm", "Kablo lehim pedleri 1x4, 2.54 mm", [(0, i * P) for i in range(4)])
    fps["Kopru_2x03_P2.54mm"] = ped_dizisi(
        "Kopru_2x03_P2.54mm", "Tel kopru / jumper pedleri 2x3 (1-2, 3-4, 5-6 cift), 2.54 mm",
        [(0, 0), (P, 0), (0, P), (P, P), (0, 2 * P), (P, 2 * P)])
    for n, s in fps.items():
        with open(os.path.join(out, n + ".kicad_mod"), "w") as f:
            f.write(s)


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(__file__), "..", "gozluk.pretty"))
