"""KiCad kütüphanesinde olmayan iki parçanın basit 3B modeli (cadquery ister). Modül yüksekliği 2,6 mm TAHMİNDİR."""
import os, cadquery as cq
K = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "3d")
def kutu(x0, y0, z0, x1, y1, z1): return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
R = cq.Color
# modül: 13,0 x 18,8; anten +y ucunda (son ~5 mm kutusuz)
a = cq.Assembly(name="T-Micro32_Plus")
a.add(kutu(-6.5, -9.4, 0, 6.5, 9.4, 0.8), color=R(0.08, 0.1, 0.12), name="kart")
a.add(kutu(-5.9, -8.8, 0.8, 5.9, 5.0, 2.6), color=R(0.75, 0.76, 0.78), name="kapak")
a.add(kutu(1.0, 6.2, 0.8, 5.0, 7.8, 1.6), color=R(0.85, 0.85, 0.8), name="anten")
a.save(os.path.join(K, "t_micro32.step"))
b = cq.Assembly(name="FPC24")
b.add(kutu(-7.75, -3.9, 0, 7.75, -0.2, 2.0), color=R(0.9, 0.88, 0.8), name="govde")
b.add(kutu(-7.4, -5.1, 0.6, 7.4, -3.9, 1.7), color=R(0.12, 0.12, 0.12), name="kapak")
for i in range(24): b.add(kutu(-5.85 + 0.5 * i, -0.2, 0, -5.65 + 0.5 * i, 0.7, 0.15), color=R(0.8, 0.7, 0.35), name=f"b{i}")
b.save(os.path.join(K, "fpc24.step"))
