"""Liquid splash for the ipad-tea shot (khadija). Deterministic per-frame (no state), so frames can render in parallel.
Particles fly ballistically (crown sheet, Worthington jet, splatter), are splatted as motion-blurred streaks into a density
field, then blurred + thresholded (metaballs) and shaded as translucent amber tea with specular + warm rim light.
Also: cavity, shaded ripples, level rise / wave on the surface h(x), drips on the outer wall, bubbles."""
import math, numpy as np, cv2

G = 2800.0
rng = np.random.default_rng(17)

def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


class Splash:
    def __init__(self, ix, iy, coin_w=150):
        self.ix, self.iy = ix, iy
        P = []
        # crown sheet: dense particles from the cavity rim (form a connected sheet after blur+threshold)
        NT, NB = 72, 9                                   # regular grid (angle x emission time) = continuous sheet
        upth = rng.uniform(0.75, 1.25, NT)               # uneven crown height around the ring
        for a in range(NT):
            th = 2 * np.pi * (a + rng.uniform(-0.3, 0.3)) / NT
            for b in range(NB):
                tb = 0.16 * b / (NB - 1)
                rc = coin_w * 0.9 + 70 * smooth(0, 0.12, tb)
                up = 720 * upth[a] * (1 - tb / 0.24) + rng.uniform(-40, 40)
                P.append((tb, ix + rc * math.cos(th), iy + rc * 0.26 * math.sin(th), math.cos(th) * (140 + 60 * b / NB), -up, rng.uniform(7, 10), 0))
        # crown tips: faster small droplets that break off the rim of the sheet
        for _ in range(40):
            tb = rng.uniform(0.03, 0.16); th = rng.uniform(0, 2 * np.pi); rc = coin_w * 0.9 + 60
            P.append((tb, ix + rc * math.cos(th), iy + rc * 0.26 * math.sin(th), math.cos(th) * rng.uniform(150, 360),
                      -rng.uniform(760, 1050), rng.uniform(3, 6), 1))
        # Worthington jet: column fired from the centre after the cavity closes (earlier = faster = higher -> pinches into drops)
        for k in range(46):
            tb = 0.29 + 0.2 * k / 45
            P.append((tb, ix + rng.uniform(-4, 4), iy + 4, rng.uniform(-14, 14), -(1020 - 620 * k / 45), 13 - 5 * k / 45 + rng.uniform(-1, 1), 2))
        # splatter
        for _ in range(28):
            side = rng.choice([-1, 1])
            P.append((rng.uniform(0, 0.05), ix + side * rng.uniform(90, 150), iy, side * rng.uniform(120, 420), -rng.uniform(600, 1150), rng.uniform(2.5, 6), 1))
        self.P = np.array(P, np.float32)
        self.bub = [dict(t0=rng.uniform(0.08, 2.8), x=rng.uniform(-120, 120), y=rng.uniform(-110, 130), v=rng.uniform(160, 330),
                         r=rng.uniform(3, 9), ph=rng.uniform(0, 6)) for _ in range(70)]
        self.drip_list = [dict(t0=rng.uniform(0.5, 0.9), x=ix + s * rng.uniform(160, 300), r=rng.uniform(5, 8), sp=rng.uniform(70, 130))
                      for s in (-1, -1, 1, 1, 1)]

    # surface height (src px, + = up) at x for time tau after impact
    def h(self, x, tau):
        if tau <= 0: return np.zeros_like(x, dtype=np.float32)
        d = np.abs(x - self.ix)
        rise = 7 * smooth(0, 0.5, tau)
        wave = 10 * math.exp(-tau / 1.0) * np.sin(2 * np.pi * (d / 160 - tau / 0.42)) * np.clip(d / 60, 0, 1) * (tau > d / 380)
        runup = 1 + 0.7 * smooth(240, 320, d)
        return (rise + wave * runup).astype(np.float32)

    def particles(self, tau, surf_y):
        """alive particles at tau: x, y, vx, vy, r, kind"""
        P = self.P; a = tau - P[:, 0]
        ok = a > 0
        x = P[:, 1] + P[:, 3] * a; y = P[:, 2] + P[:, 4] * a + 0.5 * G * a * a
        vx = P[:, 3]; vy = P[:, 4] + G * a
        back = (vy > 0) & (y > surf_y(x) + 2)          # fell back into the tea
        ok &= ~back
        return np.stack([x, y, vx, vy, P[:, 5], P[:, 6]], 1)[ok]

    def liquid_layer(self, tau, to_out, k, H, W, surf_y):
        """premultiplied RGBA of the splash liquid (metaballs), or None"""
        ps = self.particles(tau, surf_y)
        if len(ps) == 0: return None
        pts = np.array([to_out(x, y) for x, y in ps[:, :2]], np.float32)
        x0, y0 = np.floor(pts.min(0) - 60).astype(int); x1, y1 = np.ceil(pts.max(0) + 60).astype(int)
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0: return None
        D = np.zeros((y1 - y0, x1 - x0), np.float32)
        for (px, py), (_, _, vx, vy, r, kind) in zip(pts, ps):
            rr = max(1.5, r * k); ex, ey = vx * k / 45, vy * k / 45                     # 1/45 s streak = motion blur
            p = (int((px - x0) * 16), int((py - y0) * 16)); q = (int((px - ex - x0) * 16), int((py - ey - y0) * 16))
            cv2.line(D, p, q, 1.0, max(1, int(rr * 2)), cv2.LINE_AA, 4)
        D = cv2.GaussianBlur(D, (0, 0), 4.5)
        A = smooth(0.22, 0.48, D)
        if A.max() < 0.02: return None
        Hh = cv2.GaussianBlur(D, (0, 0), 4.0)
        gx = cv2.Sobel(Hh, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Hh, cv2.CV_32F, 0, 1, ksize=3)
        n = np.dstack([-gx * 6, -gy * 6, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        L = np.float32([-0.45, -0.75, 0.5]); L /= np.linalg.norm(L)
        Hv = L + np.float32([0, 0, 1]); Hv /= np.linalg.norm(Hv)
        diff = np.clip(n @ L, 0, 1); spec = np.clip(n @ Hv, 0, 1) ** 60; rim = np.clip(1 - n[..., 2], 0, 1) ** 1.5
        thick = np.clip(D, 0, 1.4)
        col = (np.float32([0.30, 0.11, 0.03])[None, None] * (0.45 + 0.7 * diff[..., None]) * (0.7 + 0.4 * thick[..., None])
               + np.float32([1.0, 0.55, 0.2]) * rim[..., None] * 0.45
               + np.float32([1.0, 0.97, 0.9]) * spec[..., None] * 1.5)
        alpha = A * np.clip(0.55 + 0.3 * rim + 0.45 * spec, 0, 1)
        out = np.zeros((H, W, 4), np.float32)
        out[y0:y1, x0:x1, :3] = col * alpha[..., None]; out[y0:y1, x0:x1, 3] = alpha
        return out

    def under_layer(self, tau, to_out, k, H, W, surf_band):
        """cavity + shaded ripples (drawn UNDER the coin, on the tea surface)"""
        out = np.zeros((H, W, 4), np.float32)
        if tau <= 0: return out
        cx, cy = to_out(self.ix, self.iy + 3)
        if tau < 0.34:   # cavity opens and closes
            rx = (150 + 70 * smooth(0, 0.1, tau)) * math.sin(math.pi * min(tau / 0.34, 1)) ** 0.5 * k
            if rx > 2:
                cav = np.zeros((H, W), np.float32)
                cv2.ellipse(cav, (int(cx * 16), int(cy * 16)), (int(rx * 16), int(rx * 0.26 * 16)), -3.2, 0, 360, 1.0, -1, cv2.LINE_AA, 4)
                cav = cv2.GaussianBlur(cav, (0, 0), 3)
                a = cav * 0.85
                out[..., :3] += np.float32([0.05, 0.015, 0.0]) * a[..., None]; out[..., 3] = np.maximum(out[..., 3], a)
                ring = np.zeros((H, W, 4), np.float32)
                cv2.ellipse(ring, (int(cx * 16), int(cy * 16)), (int(rx * 16), int(rx * 0.26 * 16)), -3.2, 180, 360, (0.9, 0.55, 0.25, 0.8), max(2, int(4 * k)), cv2.LINE_AA, 4)
                out = ring + out * (1 - ring[..., 3:4])
        rip = np.zeros((H, W, 4), np.float32)
        for j in range(6):
            tk = tau - 0.06 - j * 0.12
            if tk <= 0 or tk > 2.4: continue
            r = (170 + 330 * tk ** 0.7) * k; a = 0.75 * (1 - tk / 2.4) ** 1.6
            for dr, col in ((0, (1.0 * a, 0.72 * a, 0.45 * a, a)), (-7 * k, (0.0, 0.0, 0.0, a * 0.55))):   # crest highlight + trough shadow
                cv2.ellipse(rip, (int(cx * 16), int(cy * 16)), (int((r + dr) * 16), int((r + dr) * 0.25 * 16)), -3.2, 0, 360,
                            col, max(2, int(3.5 * k)), cv2.LINE_AA, 4)
        rip = cv2.GaussianBlur(rip, (0, 0), 1.2) * surf_band[..., None]
        return rip + out * (1 - rip[..., 3:4])

    def bubbles(self, tau, to_out, k, H, W, coin_xy, surf_y):
        out = np.zeros((H, W, 4), np.float32)
        if tau <= 0 or coin_xy is None: return out
        for b in self.bub:
            tb = tau - b["t0"]
            if tb <= 0: continue
            y = coin_xy[1] + b["y"] - b["v"] * tb; x = coin_xy[0] + b["x"] + 7 * math.sin(tb * 9 + b["ph"])
            if y < surf_y(np.float32([x]))[0] + 5: continue
            px, py = to_out(x, y); rr = max(1.5, b["r"] * k); a = 0.85 * min(1, tb / 0.12)
            c = (int(px * 16), int(py * 16))
            cv2.circle(out, c, int(rr * 16), (0.95 * a * 0.8, 0.7 * a * 0.8, 0.45 * a * 0.8, a * 0.8), max(1, int(rr * 0.3)), cv2.LINE_AA, 4)
            cv2.circle(out, (int((px - rr * 0.35) * 16), int((py - rr * 0.35) * 16)), max(16, int(rr * 0.33 * 16)), (a, a, a * 0.95, a), -1, cv2.LINE_AA, 4)
        return out

    def drips(self, tau, to_out, k, H, W, rim_front_y):
        """drops sliding down the OUTSIDE of the front wall (drawn on top of everything)"""
        out = np.zeros((H, W, 4), np.float32)
        for d in self.drip_list:
            td = tau - d["t0"]
            if td <= 0: continue
            y0 = rim_front_y(d["x"]); dy = d["sp"] * td ** 0.8
            a = 0.8 * min(1, td / 0.1) * max(0, 1 - td / 3.0)
            p0 = to_out(d["x"], y0); p1 = to_out(d["x"] + 2 * math.sin(td * 3), y0 + dy); rr = d["r"] * k
            cv2.line(out, (int(p0[0] * 16), int(p0[1] * 16)), (int(p1[0] * 16), int(p1[1] * 16)), (0.55 * a * 0.35, 0.3 * a * 0.35, 0.15 * a * 0.35, a * 0.35),
                     max(1, int(rr * 0.8)), cv2.LINE_AA, 4)                                  # wet trail
            cv2.ellipse(out, (int(p1[0] * 16), int(p1[1] * 16)), (int(rr * 0.8 * 16), int(rr * 16)), 0, 0, 360, (0.5 * a, 0.22 * a, 0.06 * a, a), -1, cv2.LINE_AA, 4)
            cv2.circle(out, (int((p1[0] - rr * 0.3) * 16), int((p1[1] - rr * 0.35) * 16)), max(16, int(rr * 0.3 * 16)), (a, a * 0.96, a * 0.9, a), -1, cv2.LINE_AA, 4)
        return out
