"""BOM.csv ve BOM.md üretir. Fiyat/stok: LCSC'ye 22.12.2026'da bakıldı (USD, KDV ve kargo hariç)."""
import csv, os
from devre import PARCALAR
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# LCSC no: (parça no, birim $, stok, Türkiye notu)
F = {"C82942": ("ME6211C33M5G-N", "0,0542", "176.400", ""), "C53099": ("ME6211C28M5G-N", "0,0655", "25.190", ""),
     "C236672": ("ME6211C12M5G-N", "0,0631", "21.810", ""), "C424093": ("MCP73831T-2ACI/OT", "0,7656", "15.640", "Motorobit ₺21, Direnç.net ₺57,60"),
     "C910588": ("NS4168", "0,7097", "9.076", ""), "C53244632": ("XY-FPC-0.5-FB-24P", "0,1154", "950", ""),
     "C283540": ("TYPE-C-31-M-17", "0,1998", "22.715", "Motorobit'te 6 pin USB-C ₺5,25; ayak izi aynı mı, almadan ölç"),
     "C5656610": ("ICS-43434", "4,2921", "4.461", "bulamadım. ÜRETİMİ BİTMİŞ: DigiKey'de 42.285 adet kaldı, 3,92 $; yedekli al"), "C96446": ("10 uF 0603", "0,0246", "145.960", "her elektronikçide"),
     "C1592": ("1 uF 0603", "0,0057", "5,9 milyon", "her elektronikçide"), "C14663": ("100 nF 0603", "0,0045", "671.000", "her elektronikçide"),
     "C2286": ("kırmızı LED 0603", "0,0077", "6,7 milyon", "her elektronikçide"), "C25804": ("10k 0603", "0,0017", "bol", "her elektronikçide"),
     "C23186": ("5,1k 0603", "0,0015", "bol", "her elektronikçide"), "C25803": ("100k 0603", "0,0020", "bol", "her elektronikçide"),
     "C23162": ("4,7k 0603", "0,0016", "bol", "her elektronikçide"), "C22962": ("220 ohm 0603", "0,0016", "bol", "her elektronikçide")}
g = {}
for r, p in PARCALAR.items():
    if r[:2] in ("DP", "BT", "LS", "TP"): continue
    g.setdefault((p["lcsc"], p["deger"], p["fp"].split(":")[1]), []).append((r, p["aciklama"]))
S = []
for (l, d, fp), rs in g.items():
    ac = rs[0][1] if len(rs) == 1 else "; ".join(f"{r}: {a}" for r, a in rs)
    if l: n = F[l]; S.append([len(rs), " ".join(r for r, _ in rs), n[0], fp, ac, l, f"https://www.lcsc.com/product-detail/{l}.html", n[1], n[2], n[3] or "bulamadım"])
    else: S.append([len(rs), rs[0][0], d, fp, ac, "", "https://lilygo.cc", "6,54", "sipariş öncesi bak", "bulamadım. Gelince ÖLÇ: yükseklik 2,6 mm tahmin"])
b = ["Adet", "Yer", "Parça", "Ayak izi", "Görevi", "LCSC no", "Bağlantı", "Birim USD", "Stok", "Türkiye"]
with open(os.path.join(KOK, "uretim/BOM.csv"), "w", newline="", encoding="utf-8-sig") as f: csv.writer(f, delimiter=";").writerows([b] + S)
with open(os.path.join(KOK, "uretim/BOM.md"), "w") as f:
    f.write("# Parça listesi (1 kart)\n\nFiyat ve stoklara 22 Aralık 2026'da bakıldı. LCSC fiyatları KDV, gümrük ve kargo hariç; küçük parçalarda en az alım adedi vardır.\n\"Bulamadım\" = baktığım Türk mağazalarında çıkmadı demektir, hiç yok demek değildir.\n\n")
    f.write("| Adet | Yer | Parça | Görevi | LCSC | $ | Stok | Türkiye |\n|---|---|---|---|---|---|---|---|\n")
    for s in S: f.write(f"| {s[0]} | {s[1]} | {s[2]} | {s[4]} | [{s[5] or 'LilyGO'}]({s[6]}) | {s[7]} | {s[8]} | {s[9]} |\n")
    t = sum(s[0] * float(s[7].replace(",", ".")) for s in S)
    f.write(f"\nKart üstü parçalar toplamı yaklaşık **{t:.2f} $** (kart basımı, kargo ve vergi hariç).\n\n## Kart dışı\n\n| Parça | Not |\n|---|---|\n"
      "| Kamera | OV2640, 24 pin 0,5 mm uçlu. Motorobit'te Deneyap OV2640 ₺276; kablo boyu satıcıdan sorulmalı. 75 mm kablolu olanı Türkiye'de bulamadım |\n"
      "| Pil | Koruma devreli (PCM) tek hücre LiPo, ~250 mAh. Kart 100 mA ile şarj eder: pilin şarj akımı en az 100 mA olmalı |\n| Hoparlör | 8 ohm, yaklaşık 15 x 11 x 3,5 mm |\n| Kablo | Pil hattı için çok telli, silikon kılıflı ince kablo |\n")
