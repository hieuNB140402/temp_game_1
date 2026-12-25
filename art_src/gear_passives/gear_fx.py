"""The small effects of the gear passives (GearPassives, GearHud): python -I gear_fx.py <vfx dir>/gear [check.png], then ../traps/pack.py on that folder.
thorns_red / thorns_violet: barbed spikes that shoot into the enemy from the hero's side, hold a beat and break. ward_up: blood hardens into a wall of blades in
front of the hero. ward_soak: the same wall takes a blow. One pixel is the hero's (GearHud plays them at 4.96), hard edges, few tones."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "traps"))
from fxkit import Frame, save  # noqa: E402

INK = (14, 8, 16)
RED = [(58, 10, 22), (128, 18, 34), (206, 40, 46), (255, 132, 96)]
VIO = [(40, 16, 70), (86, 34, 142), (150, 78, 218), (222, 170, 255)]


def spike(f, x0, y0, ang, L, w, pal, hot=0.0):
    """A faceted blade from its root to its point: a dark side, a lit side, an edge of light; two barbs."""
    if L < 2: return
    c, s = math.cos(ang), math.sin(ang); x1, y1 = x0 + c * L, y0 + s * L; nx, ny = -s, c
    barbs = [(0.40, 1), (0.58, -1)] if L > 14 else []
    for grow, ink in ((2.0, True), (0.0, False)):
        for q, side in barbs:
            bx, by = x0 + c * L * q, y0 + s * L * q; r = w * 0.95; tx, ty = bx + nx * side * r - c * r * 0.9, by + ny * side * r - s * r * 0.9
            f.line(bx, by, tx, ty, w * 0.5 + grow, 0.8 + grow * 0.6, INK if ink else pal[1 if side > 0 else 2])
        f.line(x0, y0, x1 + c * grow, y1 + s * grow, w + grow, 0.6 + grow * 0.6, INK if ink else pal[1])
    f.line(x0 - nx * w * 0.2, y0 - ny * w * 0.2, x1, y1, w * 0.55, 0.6, pal[2])
    f.line(x0 + c * L * 0.15 - nx * w * 0.26, y0 + s * L * 0.15 - ny * w * 0.26, x1, y1, 1.2 + 1.4 * hot, 0.8, pal[3])


def briar(f, x0, y0, ang, L, w, pal, bend, cut=0.0):
    """A thorn that bends: thin at its root, thickest at a third, a needle at its point; barbs on both sides. `cut` takes it away from the root on."""
    N = 14; pts = [(x0, y0)]; a = ang - bend / 2
    for k in range(N): pts.append((pts[-1][0] + math.cos(a) * L / N, pts[-1][1] + math.sin(a) * L / N)); a += bend / N
    wd = [w * min(1.0, k / 3) * (1 - max(0.0, k - 3) / (N - 3)) + 0.5 for k in range(N + 1)]
    for ink in (True, False):
        for k in range(N):
            if k / N < cut: continue
            (ax, ay), (bx, by) = pts[k], pts[k + 1]; g = 2.0 if ink else 0.0; f.line(ax, ay, bx, by, wd[k] + g, wd[k + 1] + g, INK if ink else pal[1]); f.disc(bx, by, (wd[k + 1] + g) / 2, INK if ink else pal[1])
            if k in (3, 5, 7, 9):
                t = math.atan2(by - ay, bx - ax); side = 1 if k in (5, 9) else -1; q = t + side * 2.45; r = (wd[k] * 0.5 + 8.5 - k * 0.55) * min(1.0, L / 40)
                f.line(ax, ay, ax + math.cos(q) * r, ay + math.sin(q) * r, 3.4 + g, 0.7 + g * 0.6, INK if ink else pal[2 if side < 0 else 1])
    for k in range(N):
        if k / N < cut: continue
        (ax, ay), (bx, by) = pts[k], pts[k + 1]; t = math.atan2(by - ay, bx - ax); ux, uy = math.sin(t), -math.cos(t); q = wd[k] * 0.2
        f.line(ax + ux * q, ay + uy * q, bx + ux * q, by + uy * q, wd[k] * 0.5, wd[k + 1] * 0.5, pal[2]); q = wd[k] * 0.32
        if k > 1: f.line(ax + ux * q, ay + uy * q, bx + ux * q, by + uy * q, 1.0, 1.0, pal[3])


def bits(r, pts, n, sp):
    return [(*pts[r.integers(len(pts))], r.uniform(-sp, sp), r.uniform(-sp, 0.2 * sp), r.uniform(2, 5), r.uniform(0, 6.28), r.uniform(0.16, 0.34)) for _ in range(n)]


def splinters(f, bs, t, pal):
    for x, y, vx, vy, s, a, life in bs:
        if 0 <= t < life:
            k = 1 - t / life; px, py = x + vx * t, y + vy * t + 210 * t * t; dx, dy = math.cos(a + 9 * t) * s * k, math.sin(a + 9 * t) * s * k
            f.line(px - dx, py - dy, px + dx, py + dy, 2.6, 1.2, INK); f.line(px - dx, py - dy, px + dx, py + dy, 1.2, 0.8, pal[3 if k > 0.6 else 2])


def thorns(out, name, pal, set_, seed):
    W, H, CX, CY = 84, 76, 50, 38; r = np.random.default_rng(seed); fr = []
    tips = [(x + math.cos(a) * L, y + math.sin(a) * L) for x, y, a, L, w, d, b in set_]; mids = [(x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5) for x, y, a, L, w, d, b in set_]
    hit = bits(r, [(CX + x, CY + y) for x, y in tips], 9, 90); fall = bits(r, [(CX + x, CY + y) for x, y in mids + tips], 14, 46)
    for i in range(27):
        f = Frame(W, H)
        for x, y, a, L, w, d, b in set_:
            q = i - d
            if q < 0 or q > 15: continue
            k = (0.45, 0.95, 1.10, 1.04)[q] if q < 4 else 1.0
            briar(f, CX + x, CY + y, a, L * k, w * (1 if q < 12 else 1 - 0.12 * (q - 11)), pal, b, 0.0 if q < 12 else (q - 11) * 0.22)
        splinters(f, hit, (i - 2) / 60, pal); splinters(f, fall, (i - 12) / 60, pal); fr.append(f)
    save(out, name, fr, 60.0, (CX, CY)); return fr


WALL = [(30, 0, 34, 7.0, 1), (22, 1, 46, 8.6, 0), (38, 1, 26, 6.0, 3), (13, 2, 30, 6.4, 2)]   # (x, y under the foot line, height, width, delay): right of the hero


def ward(out, name, up):
    W, H, CX, FY = 84, 84, 30, 74; r = np.random.default_rng(5); fr = []; n = 40 if up else 24
    br = bits(r, [(CX + x, FY - h * 0.6) for x, y, h, w, d in WALL], 20, 70); mist = [(r.uniform(8, 44), r.uniform(0, 1), r.uniform(18, 44), r.uniform(0, 10)) for _ in range(16)]
    for i in range(n):
        f = Frame(W, H); t = i / 60
        if up:                                                                    # drops of blood rise into the wall
            for x, p, h, d in mist:
                q = (i - d) / 16
                if 0 < q < 1: yy = FY - h * q ** 0.8; f.line(CX + x * (1 - 0.15 * q), yy + 4 * (1 - q), CX + x * (1 - 0.15 * q), yy, 1.0, 2.2 * (1 - q) + 0.8, RED[2 if q < 0.6 else 1])
        pool = (min(1.0, i / 6) if up else 1.0) * max(0.0, 1 - max(0, i - (n - 10)) / 9)
        if pool > 0: f.disc(CX + 25, FY + 1.5, 21 * pool + 1, INK, 0.16); f.disc(CX + 25, FY + 1.5, 20 * pool, RED[0], 0.15); f.disc(CX + 23, FY + 1.0, 14 * pool, RED[1], 0.12)
        for x, y, h, w, d in sorted(WALL, key=lambda b: b[1]):
            q = i - (d * 2 if up else 0)
            if q < 0: continue
            k = min(1.0, 0.25 + q * 0.15) * (1.08 if q in (5, 6) else 1.0) if up else 1.0
            end = (i - (n - 12 + d)) / 9.0
            if end >= 1: continue
            if end > 0: k *= 1 - end * end
            jolt = 0 if up else {1: 3, 2: 3, 3: 2, 4: 1}.get(i, 0)
            spike(f, CX + x - jolt, FY + y, -math.pi / 2 - 0.05 + 0.10 * (x - 24) / 16, h * k, w * (1 if end <= 0 else 1 - 0.6 * end), RED, 1.0 if (up and 5 <= q <= 9) or (not up and i < 5) else 0.0)
        if not up:
            splinters(f, br, (i - 1) / 60, RED)
            if i < 5:
                for a, L in ((0, 15), (0.7, 10), (-0.7, 10), (1.5, 7), (-1.5, 7)): g = 1 - i / 5; f.line(CX + 34, FY - 26, CX + 34 + L * g * math.cos(a), FY - 26 + L * g * math.sin(a), 2.6 * g, 0.8, RED[3])
        fr.append(f)
    save(out, name, fr, 60.0, (CX, FY)); return fr


def main():
    out = Path(sys.argv[1]); d = math.radians
    red = [(-34, 6, d(2), 50, 7.0, 0, 0.5), (-24, 24, d(-30), 46, 6.4, 1, -0.7), (-30, -14, d(-8), 44, 5.8, 2, 0.9), (-10, 31, d(-66), 34, 5.0, 3, -0.6)]
    vio = [(-36, 14, d(-22), 56, 5.4, 0, -0.6), (-32, -12, d(6), 50, 5.2, 2, 0.8), (-22, 30, d(-52), 46, 4.8, 4, 0.7)]
    all_ = [thorns(out, "thorns_red", RED, red, 3), thorns(out, "thorns_violet", VIO, vio, 4), ward(out, "ward_up", True), ward(out, "ward_soak", False)]
    if len(sys.argv) > 2:
        im = Image.new("RGB", (8 * 258, 4 * 258), (70, 70, 82))
        for r_, fr in enumerate(all_):
            for q in range(8):
                c = Image.fromarray(fr[min(len(fr) - 1, [0, 1, 3, 7, 12, 16, 22, 32][q])].a); c = c.resize((c.width * 3, c.height * 3), 0); im.paste(c, (q * 258, r_ * 258), c)
        im.save(sys.argv[2])


main()
