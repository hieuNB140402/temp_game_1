"""Scarlet Wave: the ash of the Pit. She kicks up what lies on the stones and it goes at him as a wave: a small fluid run (stable solver, mirrored in the floor, whirls kept alive) carries the ash and
its heat; her stroke then parts it along the line of the sword. The ash is thousands of flecks adrift in that air, so it is torn, grainy and thin at its edges and he is
seen through it; dull grey, lit from above, an ember here and there. x is counted from him, y up from the floor."""
import math

import numpy as np

W, H, CX, FLOOR = 222, 152, 124, 140
FOOT, CUT = -56.0, 0.43                       # where her boot is; when the stroke comes (s of the sheet's own clock)
A, B = (-50.0, 104.0), (20.0, 2.0)            # the stroke
EMBER = ((255, 196, 64), (255, 56, 44), (160, 20, 36))


def him(z): return float(np.interp(z, (CUT - 0.005, CUT + 0.04, CUT + 0.12, CUT + 0.24), (4, 14, 26, 29)))


def run(frames=66, seed=2751, sub=5):
    """[(x, y, tone, life, near)] of the flecks for each picture."""
    rng = np.random.default_rng(seed); N = 2 * FLOOR; I, J = np.meshgrid(np.arange(W), np.arange(N)); X = I - CX + 0.0; up = FLOOR - J - 0.5; h = np.abs(up); sg = np.sign(up); U = np.zeros((N, W)); V = U.copy(); D = U.copy(); dt = 1 / (60 * sub); out = []
    KX, KY = np.meshgrid(np.fft.fftfreq(W) * 2 * np.pi, np.fft.fftfreq(N) * 2 * np.pi); K2 = KX ** 2 + KY ** 2; K2[0, 0] = 1
    def noise(s): n = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, U.shape)) * np.exp(-K2 * s * s / 2))); return n / n.std()
    def take(F, x, y):
        x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, N - 1.001); a, b = x.astype(int), y.astype(int); p, q = x - a, y - b; return (F[b, a] * (1 - p) + F[b, a + 1] * p) * (1 - q) + (F[b + 1, a] * (1 - p) + F[b + 1, a + 1] * p) * q
    mirror = lambda F, s: 0.5 * (F + s * F[::-1]); r1, r2, psi, psi2, psi3 = noise(5.0), noise(2.2), noise(5.5), noise(3.0), noise(7.0); curl = lambda P: ((np.roll(P, -1, 0) - np.roll(P, 1, 0)) / 2, -(np.roll(P, -1, 1) - np.roll(P, 1, 1)) / 2); (cu, cv), (du, dv), (eu, ev) = curl(psi), curl(psi2), curl(psi3)
    dx, dy = B[0] - A[0], B[1] - A[1]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; side = (X - A[0]) * -dy + (h - A[1]) * dx; along = (X - A[0]) * dx + (h - A[1]) * dy; on = np.clip((along + 10) / 12, 0, 1) * np.clip((n + 14 - along) / 12, 0, 1); P = np.zeros((0, 6))   # x, y, tone, life, near, weight
    for i in range(frames):
        for k in range(sub):
            z = i / 60 + k * dt; S = np.zeros_like(U)
            if z < 0.16:   # her boot goes through it, and the front it raises runs along the stones to him
                x0 = FOOT + 6 + 700 * z * (1 - 1.5 * z); s = np.exp(-((X - x0) / (6 + 60 * z)) ** 2) * np.clip((9 + 5 * r1 - h) / 5, 0, 1); a = np.clip(1.3 * s, 0, 1); rush = 1 - 0.45 * z / 0.16
                U = U * (1 - a) + 560 * rush * (1 + 0.45 * r1 + 0.3 * r2) * a; V = V * (1 - a) - sg * (620 + 3000 * z) * (0.7 + 0.5 * r1 + 0.4 * r2) * a; D = np.maximum(D, np.clip(s, 0, 1)); S = 430 * np.clip(s, 0, 1)
                m = 250; P = np.vstack([P, np.stack([x0 + rng.normal(0, 4 + 40 * z, m), np.abs(rng.normal(0, 6, m)), rng.random(m), rng.uniform(0.55, 1.1, m), rng.random(m), rng.uniform(0.5, 1.3, m)], 1)])
            if CUT <= z < CUT + 0.05: f = np.sign(side) * np.exp(-(side / 19) ** 2) * on * 260000 * dt; U += f * -dy + 60000 * dt * dx * np.exp(-(side / 12) ** 2) * on; V -= sg * f * dx
            wob = 1900 * dt * (1 if z > 0.05 else 0); U += wob * (cu * 2.4 + du * 2.0) * np.clip(D * 2, 0, 1); V += wob * (cv * 2.4 + dv * 2.0) * np.clip(D * 2, 0, 1); U += dt * np.clip(D, 0, 1) * 2300 * max(0.0, 1 - z / 0.30); V -= sg * dt * D * (240 if z < CUT else -90)
            late = 4200 * dt * float(np.interp(z, (0.14, 0.22), (0, 1))) * np.clip(D * 2, 0, 1); a = math.sin(z * 19); U += late * (eu * a * 1.6 + du * (1 - a)); V += late * (ev * a * 1.6 + dv * (1 - a))   # the air about him never rests: no curl keeps its shape
            wz = (np.roll(V, -1, 1) - np.roll(V, 1, 1) - np.roll(U, -1, 0) + np.roll(U, 1, 0)) / 2; m = np.abs(wz); gx = (np.roll(m, -1, 1) - np.roll(m, 1, 1)) / 2; gy = (np.roll(m, -1, 0) - np.roll(m, 1, 0)) / 2; g = np.sqrt(gx ** 2 + gy ** 2) + 1e-3; U += dt * 9 * gy / g * wz; V -= dt * 9 * gx / g * wz
            rock = 0.5 * np.clip(1.5 - 1.5 * np.sqrt(((X - him(z)) / 12) ** 2 + ((h - 24) / 28) ** 2), 0, 1); U *= 1 - rock; V *= 1 - rock
            fu, fv = np.fft.fft2(U), np.fft.fft2(V); d = (KX * fu + KY * fv + 1j * np.fft.fft2(S)) / K2; U, V = mirror(np.real(np.fft.ifft2(fu - KX * d)), 1), mirror(np.real(np.fft.ifft2(fv - KY * d)), -1)
            bx, by = I - U * dt, J - V * dt; drag = 1 - 5.0 * dt; U, V, D = take(U, bx, by) * drag, take(V, bx, by) * drag, take(D, bx, by) * (1 - 0.8 * dt)
            ix, iy = P[:, 0] + CX, FLOOR - 0.5 - P[:, 1]; P[:, 0] += dt * take(U, ix, iy) + rng.normal(0, 0.34, len(P)); P[:, 1] = np.abs(P[:, 1] - dt * take(V, ix, iy) - dt * 9 * P[:, 5] + rng.normal(0, 0.34, len(P))); P[:, 3] -= dt * (0.55 if z < CUT + 0.06 else 2.5); P = P[P[:, 3] > 0]
        out.append(P.copy())
    return out


def draw(P, Frame, near=False, t=0.0):
    """The flecks as pixels: where they lie thick a dull body with a lit upper left side, where they are few single grains."""
    f = Frame(W, H); P = P[(P[:, 4] < 0.42) & ((P[:, 4] < 0.13) | (P[:, 1] < 20 + 5 * np.sin(P[:, 0] * 0.35))) & (P[:, 0] > -13 + 6 * np.sin(P[:, 1] * 0.3)) & (P[:, 4] < 0.42 - 3.2 * max(0.0, t - CUT))] if near else P   # nothing of it lies over her
    x, y = np.round(P[:, 0] + CX).astype(int), np.round(FLOOR - 1 - P[:, 1]).astype(int); k = (x >= 1) & (x < W - 1) & (y >= 1) & (y < H - 1); P, x, y = P[k], x[k], y[k]
    if len(P) < 3: return f
    C = np.zeros((H, W)); np.add.at(C, (y, x), np.clip(P[:, 3] * 2.4, 0, 1)); R = np.pad(C, 1); s1 = sum(R[1 + a:H + 1 + a, 1 + b:W + 1 + b] * w for a, b, w in ((0, 0, .20), (0, 1, .13), (0, -1, .13), (1, 0, .13), (-1, 0, .13), (1, 1, .07), (1, -1, .07), (-1, 1, .07), (-1, -1, .07)))
    R = np.pad(s1, 3); wide = sum(R[3 + a:H + 3 + a, 3 + b:W + 3 + b] for a in (-3, -1, 1, 3) for b in (-3, -1, 1, 3)) / 16; lit = np.zeros_like(wide); lit[3:, 2:] = wide[3:, 2:] - wide[:-3, :-2]
    f.put(s1 > 0.15, (60, 56, 68)); f.put((s1 > 0.24) & (wide > 0.16), (92, 88, 102)); f.put((s1 > 0.24) & (lit > 0.15), (150, 146, 170)); f.put((s1 > 0.60) & (lit > 0.62), (206, 212, 226)); f.put((s1 > 0.15) & (lit < -0.12), (60, 56, 68)); f.put((s1 > 0.15) & (lit < -0.55), (30, 10, 22))
    hot = P[:, 2] < 0.030
    for a, b, c, life in zip(x[hot], y[hot], P[hot, 2], P[hot, 3]): f.a[b, a] = (*(EMBER[0] if c < 0.010 else EMBER[1] if life > 0.35 else EMBER[2]), 255)
    return f
