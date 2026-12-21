"""Tek katman (B.Cu) için basit ızgara yönlendirici (Dijkstra, 8 yön, dönüş cezası).

Freerouting yerine: kurallar sabit (iz 0.5 mm, boşluk 0.4 mm, kenar 0.5 mm). Her net için
var olan bakırından (ped + iz) başlayıp aynı netin bağlanmamış parçalarına en ucuz yolu bulur.
Sonuç her zaman KiCad DRC ile ayrıca doğrulanır.
"""
import heapq
import math

import numpy as np

G = 0.1            # ızgara (mm)
IZ = 0.5           # iz genişliği
BOS = 0.4          # boşluk
KENAR = 0.5        # bakır-kenar boşluğu
PAY = 0.08         # ızgara yuvarlama payı
YONLER = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


class Izgara:
    def __init__(self, uz, en, kose):
        self.uz, self.en = uz, en
        self.nx, self.ny = int(round(uz / G)) + 1, int(round(en / G)) + 1
        xs = np.arange(self.nx) * G
        ys = np.arange(self.ny) * G
        self.X, self.Y = np.meshgrid(xs, ys, indexing="ij")
        # kenara uzaklık (yuvarlak köşeler dahil)
        dx = np.minimum(self.X, uz - self.X)
        dy = np.minimum(self.Y, en - self.Y)
        d = np.minimum(dx, dy)
        cx = np.where(self.X < kose, kose, np.where(self.X > uz - kose, uz - kose, self.X))
        cy = np.where(self.Y < kose, kose, np.where(self.Y > en - kose, en - kose, self.Y))
        kosede = ((self.X < kose) | (self.X > uz - kose)) & ((self.Y < kose) | (self.Y > en - kose))
        dk = kose - np.hypot(self.X - cx, self.Y - cy)
        d = np.where(kosede, dk, d)
        self.kenar_yasak = d < KENAR + IZ / 2 + PAY
        self.ogeler = {}   # net -> [şekil]

    # şekiller: ("daire", x, y, r) / ("dik", x, y, w, h) / ("iz", x1, y1, x2, y2, w)
    def ekle(self, net, sekil):
        self.ogeler.setdefault(net, []).append(sekil)

    def uzaklik(self, s):
        """Izgara noktalarının şeklin bakır kenarına uzaklığı (içeride negatif)."""
        X, Y = self.X, self.Y
        if s[0] == "daire":
            _, x, y, r = s
            return np.hypot(X - x, Y - y) - r
        if s[0] == "dik":
            _, x, y, w, h = s
            qx = np.abs(X - x) - w / 2
            qy = np.abs(Y - y) - h / 2
            dis = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
            ic = np.minimum(np.maximum(qx, qy), 0)
            return dis + ic
        _, x1, y1, x2, y2, w = s
        vx, vy = x2 - x1, y2 - y1
        L2 = vx * vx + vy * vy
        if L2 == 0:
            t = np.zeros_like(X)
        else:
            t = np.clip(((X - x1) * vx + (Y - y1) * vy) / L2, 0, 1)
        return np.hypot(X - (x1 + t * vx), Y - (y1 + t * vy)) - w / 2

    def maske(self, net, esik):
        m = np.zeros((self.nx, self.ny), bool)
        for s in self.ogeler.get(net, []):
            m |= self.uzaklik(s) < esik
        return m

    def yonlendir(self, net, ceza_donus=0.6, yakin_ceza=None):
        """net'in bağlanmamış parçalarını birleştirir. Dönüş: yeni iz listesi [(x1,y1,x2,y2)] ya da None."""
        yasak = self.kenar_yasak.copy()
        for n in self.ogeler:
            if n != net:
                yasak |= self.maske(n, BOS + IZ / 2 + PAY)
        # yakınlık cezası: diğer bakıra yakın geçmeyi pahalılaştır (sonraki netlere yer kalsın)
        ek = np.zeros((self.nx, self.ny))
        if yakin_ceza:
            for n in self.ogeler:
                if n != net:
                    ek += (self.maske(n, BOS + IZ / 2 + PAY + 0.5) & ~yasak) * yakin_ceza
        parcalar = self._parcalar(net)
        yeni = []
        while len(parcalar) > 1:
            kaynak = parcalar[0]
            hedefler = np.zeros((self.nx, self.ny), bool)
            for p in parcalar[1:]:
                hedefler |= p
            yol = self._dijkstra(kaynak & ~yasak | kaynak, hedefler, yasak, ceza_donus, ek)
            if yol is None:
                return None
            segs = self._yol_iz(yol)
            yeni += segs
            for sg in segs:
                self.ekle(net, ("iz", *sg, IZ))
            parcalar = self._parcalar(net)
        return yeni

    def _parcalar(self, net):
        """Netin birbirine değmeyen bakır parçaları (şekil grupları) -> içerdikleri ızgara maskeleri."""
        sek = self.ogeler.get(net, [])
        n = len(sek)
        ana = list(range(n))

        def bul(i):
            while ana[i] != i:
                ana[i] = ana[ana[i]]
                i = ana[i]
            return i
        maskeler = [self.uzaklik(s) < 0 for s in sek]
        for i in range(n):
            for j in range(i + 1, n):
                if bul(i) != bul(j) and self._degiyor(sek[i], sek[j]):
                    ana[bul(i)] = bul(j)
        gruplar = {}
        for i in range(n):
            gruplar.setdefault(bul(i), np.zeros((self.nx, self.ny), bool))
            gruplar[bul(i)] |= maskeler[i]
        return list(gruplar.values())

    def _degiyor(self, a, b):
        # iki şekil temas ediyor mu (KiCad bağlantısına yakın: bir izin ucu diğerinin içinde)
        def uclar(s):
            if s[0] == "iz":
                return [(s[1], s[2]), (s[3], s[4])]
            return [(s[1], s[2])]

        def icinde(p, s):
            x, y = p
            if s[0] == "daire":
                return math.hypot(x - s[1], y - s[2]) <= s[3] + 1e-6
            if s[0] == "dik":
                return abs(x - s[1]) <= s[3] / 2 + 1e-6 and abs(y - s[2]) <= s[4] / 2 + 1e-6
            x1, y1, x2, y2, w = s[1:]
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            t = 0 if L2 == 0 else max(0, min(1, ((x - x1) * vx + (y - y1) * vy) / L2))
            return math.hypot(x - (x1 + t * vx), y - (y1 + t * vy)) <= w / 2 + 1e-6
        return any(icinde(p, b) for p in uclar(a)) or any(icinde(p, a) for p in uclar(b))

    def _dijkstra(self, kaynak, hedef, yasak, ceza_donus, ek):
        nx, ny = self.nx, self.ny
        INF = float("inf")
        dist = {}
        onceki = {}
        h = []
        ks = np.argwhere(kaynak)
        for (i, j) in ks:
            for d in range(8):
                st = (int(i), int(j), d)
                dist[st] = 0.0
                heapq.heappush(h, (0.0, st))
        hedef_l = hedef
        while h:
            c, st = heapq.heappop(h)
            if c > dist.get(st, INF):
                continue
            i, j, d = st
            if hedef_l[i, j]:
                # yolu geri izle
                yol = [(i, j)]
                while st in onceki:
                    st = onceki[st]
                    yol.append((st[0], st[1]))
                return yol[::-1]
            for nd, (di, dj) in enumerate(YONLER):
                a, b = i + di, j + dj
                if a < 0 or b < 0 or a >= nx or b >= ny:
                    continue
                if yasak[a, b] and not hedef_l[a, b]:
                    continue
                if yasak[a, b] and hedef_l[a, b] and not kaynak[i, j] and yasak[i, j]:
                    continue
                adim = 1.4142 if di and dj else 1.0
                yc = c + adim + (ceza_donus if nd != d else 0) + ek[a, b]
                ns = (a, b, nd)
                if yc < dist.get(ns, INF):
                    dist[ns] = yc
                    onceki[ns] = st
                    heapq.heappush(h, (yc, ns))
        return None

    def _yol_iz(self, yol):
        pts = [(i * G, j * G) for (i, j) in yol]
        # aynı doğrultudakileri birleştir
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            ax, ay = out[-1]
            bx, by = pts[k]
            cx, cy = pts[k + 1]
            if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
                out.append(pts[k])
        out.append(pts[-1])
        return [(out[k][0], out[k][1], out[k + 1][0], out[k + 1][1]) for k in range(len(out) - 1)
                if (out[k] != out[k + 1])]
