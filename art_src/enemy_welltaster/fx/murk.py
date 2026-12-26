"""The water of the village well (Task 20.183): black, thick with moss and what was lowered into it. It is thrown in strings that stretch, neck and break into drops, lies flat on the stones, and only its skin burns: a pale
green fire that creeps along the edge (`Burn`). In cells of the hero's pixel (4.96 pt), x right, y down from the floor (y = 0); seconds. `Ink` and `Fling` are Bloodmail's (`gore.py`), in water."""
import math

import numpy as np
from scipy.ndimage import binary_opening, gaussian_filter

PIT, DEEP, BODY, WET, THIN, GLINT = (6, 9, 14), (11, 18, 26), (20, 34, 44), (40, 66, 76), (88, 126, 130), (204, 234, 220)
FIRE = ((22, 74, 44), (58, 134, 66), (134, 204, 104), (222, 248, 184))
GRAV = 640.0


class Ink:
    """Capsules melt into one another (a smooth union); what is under the skin is shaded."""
    def __init__(self, w, h, x0, y0):
        self.w, self.h, self.x0, self.y0 = w, h, x0, y0; y, x = np.mgrid[0:h, 0:w]; self.X, self.Y = x + .5 - x0, y + .5 - y0; g = gaussian_filter(np.random.default_rng(6).random((h, w)), 1.0, mode="wrap"); self.n = (g - g.min()) / (g.max() - g.min()); g2 = gaussian_filter(np.random.default_rng(9).random((h, w)), 1.7, mode="wrap"); self.n2 = g2.ravel().argsort().argsort().reshape(h, w) / g2.size; self.clear()

    def clear(self): self.S = np.zeros((self.h, self.w))

    def cap(self, p, q, r0, r1, flat=1.0, k=.75):
        if max(r0, r1) < .3: return
        R = max(r0, r1) + 4; a0, a1 = int(max(0, min(p[0], q[0]) - R + self.x0)), int(min(self.w, max(p[0], q[0]) + R + self.x0 + 1)); b0, b1 = int(max(0, min(p[1], q[1]) - R + self.y0)), int(min(self.h, max(p[1], q[1]) + R + self.y0 + 1))
        if a0 >= a1 or b0 >= b1: return
        X, Y = self.X[b0:b1, a0:a1] - p[0], (self.Y[b0:b1, a0:a1] - p[1]) / flat; dx, dy = q[0] - p[0], (q[1] - p[1]) / flat; L = dx * dx + dy * dy; u = np.clip((X * dx + Y * dy) / L, 0, 1) if L > 1e-6 else 0.0
        d = np.hypot(X - dx * u, Y - dy * u) - (r0 + (r1 - r0) * u); self.S[b0:b1, a0:a1] += np.exp(np.clip(-d * min(1, flat * 1.2) / k, -20, 20))

    def dot(self, p, r, flat=1.0): self.cap(p, p, r, r, flat)

    def paint(self, a, k=.75, cold=0.0):
        self.m = np.zeros((self.h, self.w), bool); s = -k * np.log(np.maximum(self.S, 1e-12)); m = s < 0
        self.m = m
        if not m.any(): return
        gy, gx = np.gradient(gaussian_filter(np.minimum(s, 3), .6)); n = np.hypot(gx, gy) + 1e-6; lam = (gx * -.5 + gy * -.86) / n; t = -s; core = gaussian_filter(np.where(m, t, 0), 1.2); firm = np.clip(n * 2.2, 0, 1); lam = lam * firm
        c = np.zeros((self.h, self.w, 3), np.uint8); c[:] = BODY; c[(t > 1.5) & (lam < .35)] = DEEP; c[(t > 2.8) & (self.n > .42)] = PIT; c[(lam < -.3) & (t < 1.6)] = PIT; c[(lam < -.3) & (t >= 1.6)] = DEEP; up = (lam > .35) & (t < 1.9); c[up] = WET; c[(lam > .62) & (t < 1.0)] = THIN
        c[(core < .55) & (t < 1.0) & (lam > -.2)] = WET; gl = (lam > .7) & (t > .7) & (t < 1.8) & (core > .9) & (self.n2 > .56); c[gl] = GLINT
        if cold > 0: c[(c == THIN).all(-1) | (c == GLINT).all(-1)] = WET
        a[m, :3] = c[m]; a[m, 3] = 255


class Fling:
    """Fingers of water: each a string of beads thrown from one place, the first the fastest, so it draws out, necks and breaks."""
    def __init__(self, rng, n, x, y, ang, fan, v, t0=0.0, r=(1.6, 3.4), beads=9, spread=.05, home=None, spin=0.0, drag=1.6):
        self.drag = drag; self.f = []; self.home = home; self.rng = rng
        for i in range(n):
            u = (i + rng.uniform(.0, 1.0)) / n * 2 - 1; g = ang + u * fan + rng.normal(0, .05); big = rng.random() < .45; sp = rng.uniform(*v) * (1 - .3 * abs(u)) * (1 if big else 1.12); b = max(3, int(beads * rng.uniform(.7, 1.5))); R = rng.uniform(*r) * (1.0 if big else .55); q = np.linspace(0, 1, b)
            s0 = sp * (1 - .52 * q ** .8); wav = rng.uniform(.03, .09) * np.sin(q * rng.uniform(4, 9) + rng.uniform(0, 6)) + spin * q; rr = R * (.30 + .9 * rng.random(b) ** 3) * (1 - .45 * q); rr[0] = R * rng.uniform(.8, 1.15); rr = np.maximum(rr, .5)
            self.f.append(dict(p=np.stack([x + rng.uniform(-2, 2) + rng.normal(0, .5, b), y + rng.uniform(-3, 3) + rng.normal(0, .5, b)], 1), v=np.stack([np.cos(g + wav) * s0, np.sin(g + wav) * s0], 1), t=t0 + spread * q + rng.uniform(0, .02), r=rr, down=np.full(b, np.nan), cut=np.zeros(b, bool), snap=rng.uniform(2.6, 7.5, b), when=t0 + rng.uniform(.10, .26, b)))

    def step(self, t, dt):
        for f in self.f:
            on = (f["t"] <= t) & np.isnan(f["down"]); f["v"][on, 1] += GRAV * dt; f["v"][on] *= math.exp(-self.drag * dt); d = np.diff(f["p"], axis=0); L = np.hypot(*d.T) + 1e-6; pull = np.where((on[1:] & on[:-1] & ~f["cut"][1:])[:, None], d / L[:, None] * np.clip(L - 1.5, 0, 9)[:, None] * 16 * dt, 0); f["v"][:-1] += pull; f["v"][1:] -= pull
            f["cut"][1:] |= (L > f.get("snap", np.full(len(f["r"]), 7.0))[1:]) | (t > f.get("when", np.full(len(f["r"]), 1e9))[1:]); f["p"][on] += f["v"][on] * dt; hit = on & (f["p"][:, 1] >= -.6); f["down"][hit] = t; f["p"][hit, 1] = -.4

    def draw(self, ink, t, dry=.5, life=1.0, gather=False):   # gather: what has come apart draws together, a few round drops instead of a row of crumbs
        for f in self.f:
            P, r = f["p"], f["r"]; air = (f["t"] <= t) & np.isnan(f["down"]); d = np.hypot(*np.diff(P, axis=0).T); keep = 1 - np.clip((t - f["t"][0] - life) / .25, 0, 1)
            for i in range(len(P)):
                if gather and f["cut"][i] and (i + 1 >= len(P) or f["cut"][i + 1]):
                    if i % 3: continue
                    r = r.copy(); r[i] = max(1.0, r[i] * 1.35)
                if air[i]:
                    z = float(np.hypot(*f["v"][i])); e = f["v"][i] / max(z, 1) * min(2.2, z * .007); ink.cap(P[i] - e, P[i] + e * .3, r[i] * .5 * keep, r[i] * keep)
                    if i and air[i - 1] and not f["cut"][i]: m = (P[i - 1] + P[i]) / 2; k = min(1.0, 1.7 / max(1.7, d[i - 1])); w = max(.46, min(1.7, .5 * (r[i] + r[i - 1])) * k) * keep; ink.cap(P[i - 1], m, max(w, r[i - 1] * .7 * k), w); ink.cap(m, P[i], w, max(w, r[i] * .7 * k))
                elif not math.isnan(f["down"][i]):
                    s = t - f["down"][i]; x = P[i][0]; wide = r[i] * (.9 + .7 * min(1, s / .1)); crawl = max(0.0, s - dry)
                    if self.home is not None and crawl > 0: h = 150 * crawl * crawl * (.7 + .6 * ((i * 37) % 10) / 10); way = math.copysign(min(abs(self.home - x), h), self.home - x); x += way; wide = r[i] * (1.6 - min(1.0, crawl * 3)); wide *= 0 if abs(self.home - x) < 1.5 else 1; ink.cap((x - math.copysign(min(9, h * .5), way), -.4), (x, -.7 - .5 * math.sin(crawl * 30 + i)), .5, wide * .75, .55)
                    elif self.home is None and crawl > 0: wide *= max(0, 1 - crawl / .3); ink.dot((x, -.2), wide, .38) if wide > .5 else None
                    else: ink.dot((x, -.2), wide, .38)


STONE = [(20, 24, 25), (46, 52, 51), (84, 92, 88), (132, 140, 130)]


class Rubble:
    """What a blow breaks out of the floor: slabs and grit that jump, turn over and fall back, and the dust of it, eaten away from the thin places."""
    def __init__(self, rng, n, x, reach, v, dust=14):
        self.c = [(x + rng.uniform(-1, 1) * reach, rng.uniform(-1, 1), rng.uniform(*v), rng.uniform(.9, 4.0) * (1.6 if rng.random() < .15 else 1), rng.uniform(-14, 14), rng.uniform(0, 6.28), rng.uniform(.6, 1.0), int(rng.integers(3, 6))) for _ in range(n)]
        self.d = [(x + rng.uniform(-1, 1) * reach * 1.15, rng.uniform(-60, 60), rng.uniform(10, 46), rng.uniform(4, 9), rng.uniform(0, .06), rng.uniform(.35, .7)) for _ in range(dust)]; g = gaussian_filter(rng.random((256, 256)), 1.7, mode="wrap"); self.f = g.ravel().argsort().argsort().reshape(256, 256) / 65536

    def draw(self, a, ink, t):
        X, Y = ink.X, ink.Y; n = self.f[(Y.astype(int) + int(t * 26)) % 256, X.astype(int) % 256]
        for x, vx, vy, r, late, life in self.d:
            q = (t - late) / life
            if not 0 < q < 1: continue
            e = 1 - math.exp(-5 * q); R = r * (.5 + 1.1 * e); d = np.hypot((X - x - vx * e * .5) / 1.5, Y + R * .5 + vy * e * .4) / R; m = (d < 1) & (n * 1.0 + .35 * (1 - d) > .28 + .85 * q) & (Y < 1); a[m] = (*STONE[1], 255); a[m & (n > .66)] = (*STONE[2], 255)
        for x, sx, v, r, w, p, life, k in self.c:
            if not 0 <= t < life: continue
            vx = sx * v * .55; px, py = x + vx * t, -v * t + .5 * 620 * t * t
            if py > -.5: tt = 2 * v / 620; px, py, an = x + vx * tt, -r * .3, p + w * tt; r = r * max(0, 1 - (t - tt) / .35)
            else: an = p + w * t
            if r < .4: continue
            u, h = X - px, Y - py; c, s_ = math.cos(an), math.sin(an); U, V = u * c + h * s_, (-u * s_ + h * c) * 1.5; m = (np.abs(U) + np.abs(V) * .8 < r * 1.15) & (np.maximum(np.abs(U), np.abs(V)) < r) & (Y < 1); a[m] = (*STONE[1], 255); a[m & (h < -r * .15)] = (*STONE[2], 255); a[m & (h < -r * .5)] = (*STONE[3], 255); a[m & (h > r * .4)] = (*STONE[0], 255)


def flash(a, ink, x, y, ang, L, k, w=1.6):
    """The cut itself: a white line for three frames."""
    if k > 2: return
    c, s = math.cos(ang), math.sin(ang); u = (ink.X - x) * c + (ink.Y - y) * s; v = np.abs(-(ink.X - x) * s + (ink.Y - y) * c); L = L * (.85, 1, .85)[k]; a[(np.abs(u) < L) & (v < w * (1, .8, .45)[k] * np.clip(1 - np.abs(u) / L, 0, 1) ** .6)] = (255, 236, 222, 255)


def stream(rng, src, t0, t1, lanes, rate, r, vel, push=(0, 0), spread=(3.0, 3.0), jit=14.0, home=None) -> Fling:
    """Water that leaves a moving place: src(t) -> (x, y). `lanes` strings side by side, each fed all the time from t0 to t1, so together they are a sheet that tears lengthwise. vel: the share of the place's own speed it keeps."""
    F = Fling(rng, 0, 0, 0, 0, 0, (1, 1), home=home)
    for i in range(lanes):
        a = t0 + (t1 - t0) * rng.uniform(0, .25); b = t1 - (t1 - t0) * rng.uniform(0, .3); T = np.linspace(a, b, max(3, int(rate * (b - a)))); c = 2 * (i + .5) / lanes - 1; off = (c * spread[0], c * spread[1]) if isinstance(spread, tuple) else 0; kp = rng.uniform(*vel); Q = np.array([src(t) for t in T]); V = (Q - np.array([src(t - .012) for t in T])) / .012; m = len(T)
        off = np.array(off) if isinstance(spread, tuple) else None; D = V / (np.hypot(*V.T)[:, None] + 1e-6); off = off if off is not None else np.stack([D[:, 1], -D[:, 0]], 1) * (c * spread * np.linspace(.35, 1, m))[:, None]; w = rng.uniform(*r) * (.8 + .3 * np.sin(np.linspace(0, rng.uniform(5, 11), m) + rng.uniform(0, 6))); F.f.append(dict(p=Q + off + rng.normal(0, .6, (m, 2)), v=V * kp + push + rng.normal(0, jit, (1, 2)) + rng.normal(0, jit * .12, (m, 2)), t=T, r=np.maximum(w, .5), down=np.full(m, np.nan), cut=np.zeros(m, bool), snap=rng.uniform(3.5, 8, m), when=T + rng.uniform(.20, .46, m)))
    return F


_N = gaussian_filter(np.random.default_rng(14).random((256, 256)), 2.2, mode="wrap"); _N = _N.ravel().argsort().argsort().reshape(256, 256) / 65535.0


class Burn:
    """The pale green fire that lives on the water's skin and nowhere else: it creeps along the edge, licks up a few cells and goes out. much 0..1: how much of the skin burns."""
    def __init__(self, h, w): self.H = np.zeros((h, w)); self.h, self.w = h, w; self.y, self.x = np.mgrid[0:h, 0:w]

    def draw(self, a, m, t, much=.4, tall=1.0):
        if much <= 0 and not self.H.any(): return
        x, y = self.x, self.y; n = _N[(y + int(t * 70)) % 256, (x * 2 + int(t * 24)) % 256]; sway = np.round((_N[(y * 4 + int(t * 170)) % 256, x % 256] - .5) * 2.6).astype(int); H = self.H; up = H[np.minimum(y + 1, self.h - 1), np.clip(x + sway, 0, self.w - 1)]; H = np.maximum(0, up * .98 - (.07 + .17 * _N[(y * 3 + int(t * 200)) % 256, (x * 5) % 256]) / tall)
        m = binary_opening(m, np.ones((5, 5), bool)); skin = m.copy(); skin[1:] &= ~m[:-1]; two = np.zeros_like(m); two[1:] = skin[:-1]; q = n > 1 - max(0.0, much); H = np.maximum(H, np.where((skin | two & m) & q, .75 + .35 * n, 0)); self.H = H
        for v, c in zip((.12, .36, .66, 1.0), FIRE): a[(H > v) & (much > 0 or H < 9)] = (*c, 255)


def film(o, name, n, w, h, x0, y0, step, draw, sub=4, fps=60, pivot=None) -> None:
    """n frames of a sheet whose point (x0, y0) stands at the row's anchor: step(t, dt), draw(a, ink, t, k)"""
    import json
    from pathlib import Path
    from PIL import Image
    ink = Ink(w, h, x0, y0); cols = max(1, min(n, 4096 // w)); rows = -(-n // cols); A = np.zeros((rows * h, cols * w, 4), np.uint8); fr = []; edge = False
    for k in range(n):
        t = k / fps; a = np.zeros((h, w, 4), np.uint8); draw(a, ink, t, k); X, Y = k % cols * w, k // cols * h; A[Y:Y + h, X:X + w] = a; fr.append({"filename": f"{name} {k}", "frame": {"x": X, "y": Y, "w": w, "h": h}, "duration": round(1000 / fps)}); edge |= bool(a[0, :, 3].any() or a[:, 0, 3].any() or a[:, -1, 3].any())
        for i in range(sub): step(t + (i + 1) / fps / sub, 1 / fps / sub)
    d = Path(o) / name; d.mkdir(parents=True, exist_ok=True); Image.fromarray(A).save(d / "sheet.png"); (d / "sheet.json").write_text(json.dumps({"frames": fr, "meta": {"image": "sheet.png", "size": {"w": A.shape[1], "h": A.shape[0]}, "loop": False, "pivot": list(pivot or (x0, y0))}})); print(name, n, (w, h), "CUT AT THE EDGE" if edge else "")
