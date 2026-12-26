"""Gözlük kartının güç devresi, ngspice ile. Kullanım: python3 guc.py   (ngspice, numpy, matplotlib ister)
Kart dosyalarına dokunmaz. Varsayımlar aşağıda tek yerde; gerçek ölçüm gelince değiştir, yeniden çalıştır."""
import os, subprocess, tempfile, concurrent.futures as cf
import numpy as np
B = os.path.dirname(os.path.abspath(__file__))

# --- varsayımlar -----------------------------------------------------------
V = dict(
    rpil=0.33,            # hücre + koruma devresi + lehimler, ohm (TAHMİN)
    rkablo=0.17,          # AWG30, 2 x 25 cm (0,34 ohm/m)
    lkablo=0.4e-6,        # kablo çiftinin endüktansı (TAHMİN)
    c10=6e-6,             # 10 uF 0603'ün 3-4 V altında kalan değeri (TAHMİN)
    c1=0.8e-6, esr=5e-3,
    rds=1.3, vset=3.305, rout=0.2, ilim=0.6,   # ME6211C33: 0,12 V@100 mA, 0,26 V@200 mA; yük eğrisi 3,305->3,20 V@540 mA
    tau=1e-6,             # regülatörün tepki süresi (belgede YOK, TAHMİN)
    ek33=0, ekbat=0,      # denenecek ek kondansatörler
    taban=0.06, tepe=0.37, kam=0.10, ses=0.0,  # A: işlemci, radyo tepesi (toplam), kamera, hoparlör
    sure=3e-3)            # radyo tepesinin süresi
# iz dirençleri kartın gerçek çiziminden (35 um bakır): BT1->C2 34m, C2->C3 24m, BT1->U4 8m, U3->C4 10m, C4->U1 22m

LDO = """
.subckt ldo in out en gnd vset=3.3 rout=0.2 rds=1.3 ilim=0.6 tau=1u
Bt t 0 V={v(en,gnd)>0.5 ? min(max((vset-v(out,gnd))/rout,0),ilim) : 0}
Rt t x 1k
Ct x 0 {tau/1k}
Bo in out I={max(0,min(v(x),v(in,out)/rds))}
Bq in gnd I={v(en,gnd)>0.5 ? 55u : 0}
.ends
"""


def devre(ocv, p):
    ek = ""
    if p["ek33"]: ek += f"Rx1 u1 xa 30m\nCx1 xa 0 {p['ek33']}\n"
    if p["ekbat"]: ek += f"Rx2 c2 xb 30m\nCx2 xb 0 {p['ekbat']}\n"
    d = p["sure"]
    return f"""guc
{LDO}
Vocv ocv 0 {ocv}
Rpil ocv p1 {p['rpil']}
Rkab p1 p2 {p['rkablo']}
Lkab p2 bt {p['lkablo']}
Rdmp p2 bt 50
Riz1 bt c2 34m
Riz2 c2 c3 24m
Riz3 bt u4 8m
C2 c2 a2 {p['c10']}
R2 a2 0 {p['esr']}
C3 c3 a3 {p['c10']}
R3 a3 0 {p['esr']}
C8 u4 a8 {p['c1']}
R8 a8 0 {p['esr']}
X3 c3 o3 c3 0 ldo vset={p['vset']} rout={p['rout']} rds={p['rds']} ilim={p['ilim']} tau={p['tau']}
Riz4 o3 c4 10m
Riz5 c4 u1 22m
C4 c4 a4 {p['c10']}
R4 a4 0 {p['esr']}
C6 u1 0 0.2u
{ek}
* kamera regulatorleri 1 ms'de acilir (KAM_EN); kamera modulunde ~1 uF kondansator varsayildi
Ven en 0 pwl(0 0 1m 0 1.001m 3)
X4 u4 c28 en 0 ldo vset=2.8 rout=0.2 rds=1.3 ilim=0.6 tau=1u
C9 c28 0 {p['c1']+1e-6}
Rc28 c28 0 1meg
X5 u4 c12 en 0 ldo vset=1.2 rout=0.2 rds=2.5 ilim=0.6 tau=1u
C10 c12 0 {p['c1']+1e-6}
Rc12 c12 0 1meg
Bk1 c28 0 I={{v(c28)>2 ? {p['kam']*0.4} : 0}}
Bk2 c12 0 I={{v(c12)>0.8 ? {p['kam']*0.6} : 0}}
* cip: taban akim, 3 ms'de radyo tepesi (2 us kenar), 0,5 ms ara, ikinci tepe
Iu u1 0 pwl(0 {p['taban']} 3m {p['taban']} 3.002m {p['tepe']} {3e-3+d} {p['tepe']} {3.002e-3+d} {p['taban']} {3.5e-3+d} {p['taban']} {3.502e-3+d} {p['tepe']} {3.5e-3+2*d} {p['tepe']} {3.502e-3+2*d} {p['taban']})
Is c2 0 pwl(0 0 2m 0 2.05m {p['ses']})
.options reltol=1e-4 method=gear gmin=1e-10
.nodeset {' '.join(f'v({n})={min(3.29, ocv - 0.15):.3f}' for n in ('o3', 'c4', 'u1', 'a4') + (('xa',) if p['ek33'] else ()))} v(x3.x)=0.06 {' '.join(f'v({n})={ocv - 0.03:.3f}' for n in ('p1', 'p2', 'bt', 'c2', 'c3', 'u4'))}
.tran 1u {4e-3+2*d} 0 1u
.control
run
wrdata CIKTI v(u1) v(c2) v(c28) i(vocv)
.endc
.end
"""


def kos(metin, sut):
    with tempfile.TemporaryDirectory() as t:
        open(t + "/a.cir", "w").write(metin.replace("CIKTI", "o.data"))
        r = subprocess.run(["ngspice", "-b", "a.cir"], cwd=t, capture_output=True, text=True)
        assert os.path.exists(t + "/o.data"), r.stdout[-1500:] + r.stderr[-1500:]
        a = np.loadtxt(t + "/o.data")
        return a[:, 0], [a[:, 2 * i + 1] for i in range(sut)]


def gecici(ocv, **k):
    p = {**V, **k}
    for dn in range(6):                       # başlangıç noktası yakınsamazsa pili 0,1 mV oynat
        try: t, (u, c, k28, i) = kos(devre(ocv + dn * 1e-4, p), 4); break
        except AssertionError:
            if dn == 5: raise
    m = t > 0.9e-3
    return dict(t=t, v33=u, vbat=c, k28=k28, i=-i, en33=u[m].min(), enbat=c[m].min(), kam_acilis=u[(t > .99e-3) & (t < 1.9e-3)].min(),
                kam_i=(-i)[(t > .99e-3) & (t < 1.9e-3)].max(), ekler=p)


SENARYO = {"BLE + kamera": dict(tepe=0.13), "BLE + kamera + yüksek ses": dict(tepe=0.13, ses=0.32),
           "WiFi + kamera": dict(tepe=0.37), "WiFi + kamera + yüksek ses": dict(tepe=0.37, ses=0.32)}
SECENEK = {"bugünkü kart": {}, "3V3'e +22 uF": dict(ek33=15e-6), "3V3'e +100 uF": dict(ek33=80e-6), "3V3'e +470 uF": dict(ek33=400e-6),
           "pil hattına +100 uF": dict(ekbat=80e-6), "kablo AWG26": dict(rkablo=0.067),
           "AP2112K (0,42 ohm tipik)": dict(rds=0.42), "AP2112K en kötü (0,67 ohm)": dict(rds=0.67), "AP2112K en kötü + AWG26": dict(rds=0.67, rkablo=0.067)}


def esik(sinir, **k):
    """3V3 tepe anında 'sinir' altına inmeden gidilebilen en düşük boştaki pil gerilimi"""
    a, b = 2.9, 4.3
    if gecici(b, **k)["en33"] < sinir: return float("nan")
    if gecici(a, **k)["en33"] >= sinir: return a
    for _ in range(8):
        m = (a + b) / 2
        if gecici(m, **k)["en33"] >= sinir: b = m
        else: a = m
    return b


if __name__ == "__main__":
    P = cf.ThreadPoolExecutor(4)
    # model sınaması: belge değerleri çıkıyor mu
    for i, bek in ((0.1, .12), (0.2, .26)):
        n = f"sinama\n{LDO}\nVin in 0 {3.305*.98+bek}\nX in out in 0 ldo vset=3.305\nCo out 0 1u\nIl out 0 {i}\n.tran 1u 2m\n.control\nrun\nwrdata CIKTI v(out)\n.endc\n.end\n"
        t, (o,) = kos(n, 1); print(f"sınama {i*1000:.0f} mA, Vin={3.305*.98+bek:.3f}: Vout={o[-1]:.3f} (belge {3.305*.98:.3f})")
    O = [4.2, 4.0, 3.8, 3.7, 3.6, 3.5, 3.4]
    print("\nTepe anında en düşük 3V3 (V) [parantez: karttaki pil gerilimi]\npil  " + " | ".join(f"{o:.1f}" for o in O))
    for s, k in SENARYO.items():
        r = list(P.map(lambda o: gecici(o, **k), O)); print(s + ": " + " | ".join(f"{x['en33']:.2f} ({x['enbat']:.2f})" for x in r))
    r = list(P.map(lambda o: gecici(o, tepe=0.06), O)); print("kamera açılış anı, en düşük 3V3: " + " | ".join(f"{x['kam_acilis']:.3f}" for x in r) + f"  pil akımı tepe {max(x['kam_i'] for x in r):.2f} A")
    print("\nBoştaki pil gerilimi en az kaç olmalı: 3V3>=3,0 V | >=2,43 V")
    for s, k in SENARYO.items(): print(f"{s}: " + " | ".join(f"{x:.2f}" for x in P.map(lambda e: esik(e, **k), (3.0, 2.43))))
    print("\nSeçenekler, WiFi + kamera: pil 3,6 V'ta en düşük 3V3 | 3,0 V için en az pil")
    for s, k in SECENEK.items():
        for d in (3e-3, 0.3e-3):
            f = P.submit(gecici, 3.6, sure=d, **k); g = P.submit(esik, 3.0, sure=d, **k); print(f"{s}, tepe {d*1e3:.1f} ms: {f.result()['en33']:.2f} | {g.result():.2f}")
    print("\nVarsayım duyarlılığı, pil 3,6 V (WiFi+kamera | BLE+kamera)")
    for s, k in {"nominal": {}, "eski/soğuk pil (0,6 ohm)": dict(rpil=.6), "iyi pil (0,2 ohm)": dict(rpil=.2), "kondansatör 4 uF": dict(c10=4e-6), "kondansatör 10 uF": dict(c10=1e-5),
                 "regülatör 5 us": dict(tau=5e-6), "regülatör 10 us": dict(tau=1e-5), "düşme %30 kötü": dict(rds=1.69)}.items():
        a, c = P.map(lambda e: gecici(3.6, tepe=e, **k), (0.37, 0.13)); print(f"{s}: {a['en33']:.2f} | {c['en33']:.2f}")
    a, c = [P.submit(gecici, 4.2, tepe=0.37, tau=x) for x in (1e-6, 1e-5)]; print(f"dolu pil, yalnız geçiş çukuru: 1 us {a.result()['en33']:.2f}, 10 us {c.result()['en33']:.2f}")
    # şarj ve boşalma: 250 mAh = 900 C, hücre 1 V = %100 doluluk olan 900 F'lik kondansatörle temsil edilir
    EGRI = "0,3.27,.05,3.61,.1,3.69,.15,3.71,.2,3.73,.3,3.77,.4,3.79,.5,3.82,.6,3.87,.7,3.95,.8,4.02,.9,4.10,1,4.20"
    def pilkos(bas, kaynak, sn):
        n = f"pil\nCq q 0 900 ic={bas}\nBocv o 0 V=pwl(v(q),{EGRI})\nRs o b 0.5\nBi q 0 I={{-i(Vm)}}\nVm b2 b 0\n{kaynak}\n.tran 5 {sn} 0 5 uic\n.control\nrun\nwrdata CIKTI v(q) v(o) v(b) i(vm)\n.endc\n.end\n"
        return kos(n, 4)
    print("\nŞarj, %0'dan (akım, kesme eşiğine kadar süre)")
    for ad, i, son in (("MCP73831, 10k (karttaki)", .100, .0075), ("TP4056, 10k (mesajdaki)", .120, .012)):
        t, (q, o, b, i_) = pilkos(0, f"Bc 0 b2 I={{max(0,min({i},(4.2-v(b2))/0.05))}}", 20000)
        k = np.argmax((i_ < son) & (t > 600)); print(f"{ad}: {t[k]/3600:.1f} saat, C oranı {i/.25:.2f}")
    print("\nBoşalma, %100'den, sabit akım: 4,2 V'tan belirtilen boştaki gerilime kadar geçen süre")
    for i in (.05, .11):
        t, (q, o, b, i_) = pilkos(1, f"Id b2 0 {i}", int(900 / i * .99))
        print(f"{i*1000:.0f} mA: " + ", ".join(f"{e:.2f} V'a {t[np.argmax(o<e)]/3600:.1f} sa (kalan %{100*q[np.argmax(o<e)]:.0f})" for e in (3.75, 3.60, 3.50, 3.40)))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, ax = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True); R = {4.2: "#1b9e77", 3.7: "#d95f02", 3.4: "#7570b3"}
    for a, (ad, k) in zip(ax, (("BLE + kamera (bugünkü kart)", dict(tepe=.13)), ("WiFi + kamera (bugünkü kart)", {}), ("WiFi + kamera, AP2112K tipik + AWG26", dict(rds=.42, rkablo=.067)))):
        for o, c in R.items(): x = gecici(o, **k); a.plot(x["t"] * 1e3, x["v33"], color=c, label=f"pil {o:.1f} V".replace(".", ","))
        a.axhline(3.0, color="k", ls="--", lw=1); a.axhline(2.43, color="r", ls="--", lw=1); a.set_title(ad); a.set_xlabel("ms"); a.grid(alpha=.3)
        a.text(.05, 3.005, "3,0 V: çip belgesinin alt sınırı", fontsize=8); a.text(.05, 2.435, "2,43 V: varsayılan brown-out", color="r", fontsize=8)
    ax[0].set_ylabel("Modüldeki 3V3 hattı (V)"); ax[0].set_ylim(2.35, 3.4); ax[0].legend(loc="center left"); f.tight_layout(); f.savefig(B + "/guc.png", dpi=130)
