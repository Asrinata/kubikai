"""Yönlendiricinin seçtiği modül pinlerini (yol.txt içindeki A satırları) devre.py'ye işler."""
import re
import kart, devre
adlar = sorted({n for p in devre.PARCALAR.values() for _, n in p["pinler"].values() if n})
at = {}
for l in open("yol.txt"):
    if l[0] == "A": _, n, p = l.split(); at[list(kart.HAVUZ)[int(p) - 1]] = adlar[int(n) - 1]
d = open("devre.py").read(); i = d.index('"U1": dict'); j = d.index('"U2": dict'); u = d[i:j]
for p in kart.HAVUZ:
    v = f'"{at[p]}"' if p in at else "None"
    u, k = re.subn(rf'("{p}": \("[^"]*", )("[^"]*"|None)', lambda m: m[1] + v, u); assert k == 1
open("devre.py", "w").write(d[:i] + u + d[j:]); print({kart.HAVUZ[p]: n for p, n in at.items()})
