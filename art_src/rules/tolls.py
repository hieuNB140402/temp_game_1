"""What a rule of the place does to the hero as his turn begins (StageTollHud), on the hero's pixel (1 cell = 4.96 pt), hard edges, flat tones, 30 fps.
  <venv python> -I art_src/rules/tolls.py assets/sprites/vfx/rules [preview dir]   then   art_src/traps/pack.py assets/sprites/vfx/rules
miasma_back / miasma_front  the poison lying about him, a sheet behind and one before, is drawn out into threads and breathed in (all of it is gone at 0.62 s, StageToll.HIT_MS),
                            then a little is coughed out. The pivot is his feet, the mouth MOUTH above them.
flame_lick                  one black flame of the Black Eclipse (sky/black_flame, the same fire): it draws in, shoots up along him, bites at 0.62 s and sinks back. The pivot is its foot; it leans right."""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_erosion, label

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "traps"))
import traps as T  # noqa: E402
from fxkit import Frame, save  # noqa: E402

FPS, HIT = 30.0, 0.62
W, H, CX, FY = 120, 80, 60, 70
MOUTH = (4.0, 45.0)
SICK = [(20, 32, 26), (54, 80, 50), (104, 134, 70), (170, 188, 104)]
N1, N2 = T.Noise(5), T.Noise(12)


def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def clean(on, least=6):
    lab, n = label(on, np.ones((3, 3)))
    for k in range(1, n + 1):
        if (lab == k).sum() < least: on = on & (lab != k)
    return on


def paint(f, v):
    """Four flat tones out of a field: dark torn edge, body, lighter heart, thin crest where it is thickest and faces up."""
    on = clean(v > 0.34)
    if not on.any(): return
    f.put(on, SICK[0]); inn = binary_erosion(on); f.put(inn, SICK[1]); f.put(inn & (v > 0.55), SICK[2])
    up = inn & (v > 0.55) & ~np.roll(inn & (v > 0.55), 1, 0); f.put(up & (v > 0.62), SICK[3])


def vapour(f, t, seed, behind):
    """The fog that lies about him, then a sink opens at his mouth: what is at r now came from r0 = sqrt(r2 + V2), turned a little on its way, so the fog draws itself out into threads."""
    mx, my = CX + MOUTH[0], FY - MOUTH[1]
    dx, dy = f.x - mx, f.y - my
    r = np.hypot(dx, dy) + 1e-6
    V = 78.0 * np.clip((t - 0.16) / (HIT - 0.15), 0, 1) ** 1.7
    r0 = np.sqrt(r * r + V * V)
    a = np.arctan2(dy, dx) + (0.55 if behind else -0.45) * (r0 - r) / 60.0
    x0, y0 = mx + r0 * np.cos(a), my + r0 * np.sin(a)
    u = (x0 - CX) / 54.0; up = smooth(-0.06, 0.24, t)
    top = (30.0 if behind else 19.0) * up * np.clip(1 - u * u, 0, 1) ** 0.55 * (0.72 + 0.55 * N1.at(x0 * 0.055 + seed, np.full_like(x0, t * 1.4)))
    d = (FY + 3.5 - y0) / np.maximum(top, 0.01)
    n = N1.at(x0 * 0.10 + seed + t * 0.8, y0 * 0.17 + t * 2.2) * 0.55 + N2.at(x0 * 0.23 - seed, y0 * 0.36 + t * 3.4) * 0.45
    v = np.where((d > -0.12) & (d < 1.25) & (top > 1.2) & (y0 < FY + 1.0 + 3.0 * N2.at(x0 * 0.2, np.full_like(x0, seed))), 1.04 - d * 0.36 - (1 - n) * (1.0 if behind else 1.22) + 0.12 * V / 78.0, 0)
    v = np.where((r < 2.2) & (V > 8) & (t < HIT), 0.0, v)
    return v


def cough(f, t):
    v = np.zeros_like(f.x); u = t - HIT - 0.05
    for k, (dx, dy, r, d) in enumerate([(19, -1, 5.4, 0.0), (28, -6, 4.0, 0.05), (14, 6, 3.6, 0.03), (24, 5, 2.6, 0.08)]):
        p = (u - d) / 0.42
        if not 0 < p < 1: continue
        e = 1 - (1 - p) ** 2.2; x, y = CX + MOUTH[0] + 4 + dx * e, FY - MOUTH[1] + dy * e - 3 * p * p
        rr = r * (0.6 + 0.7 * p) * (1 - p ** 3)
        n = N2.at(f.x * 0.45 + k * 3, f.y * 0.45 + t * 5)
        v = np.maximum(v, 1.2 - np.hypot(f.x - x, f.y - y) / max(0.5, rr) * 0.8 - (1 - n) * 0.5 * p)
    return v


def miasma(out):
    back, front = [], []
    for i in range(36):
        t = i / FPS
        b, f = Frame(W, H), Frame(W, H)
        paint(b, vapour(b, t, 1.7, True))
        paint(f, np.maximum(vapour(f, t, 9.3, False), cough(f, t)))
        back.append(b); front.append(f)
    save(out, "miasma_back", back, FPS, (CX, FY)); save(out, "miasma_front", front, FPS, (CX, FY))
    return back, front


FW, FH = 52, 70
FIRE = [(216, 64, 42), (255, 138, 69), (122, 19, 34), (10, 5, 9)]


def lick(out):
    fr = []; pn1, pn2 = T.Noise(21), T.Noise(22)
    for i in range(31):
        t = i / FPS; f = Frame(FW, FH)
        k = 32 - 9 * smooth(0.0, 0.26, t) + 41 * smooth(0.3, 0.56, t) - 32 * smooth(0.68, 0.98, t)
        lean = 13.0 * smooth(0.32, 0.6, t) * (1 - smooth(0.7, 0.98, t))
        x0 = FW / 2 - 6
        q = (FH - 1 - (f.y - 0.5)) / k                                   # 0 at its foot, 1 at its tip
        u = (f.x - x0 - lean * np.clip(q, 0, 1.2) ** 1.6) / (12.5 - 3.0 * smooth(0.3, 0.56, t) * np.clip(q, 0, 1))
        nz = pn1.at(f.x * 0.13, f.y * 0.16 + t * 11) * .6 + pn2.at(f.x * 0.28, f.y * 0.3 + t * 17) * .4
        sway = .22 * q * np.sin(q * 5 - t * 14)
        body = 1.25 - 1.05 * q - (np.abs(u - sway) ** 2) * (1 + 1.9 * q) + (nz - .5) * (.55 + 1.55 * np.clip(q, 0, 1.2))
        body[-3:] -= np.abs(u[-3:]) * .5
        on = clean(body > .36, 3); lab, n = label(on)
        big = lab == (1 + int(np.argmax([(lab == j + 1).sum() for j in range(n)]))) if n else on
        spark = on & ~big; inn = binary_erosion(big, border_value=1); in2 = binary_erosion(inn, border_value=1)
        f.put(big, FIRE[0]); f.put(big & (q > .5) & ~inn, FIRE[1]); f.put(inn, FIRE[2]); f.put(in2, FIRE[3]); f.put(spark, FIRE[0])
        fr.append(f)
    save(out, "flame_lick", fr, FPS, (FW / 2 - 6, FH))
    return fr


if __name__ == "__main__":
    out = Path(sys.argv[1]); b, f = miasma(out); l = lick(out)
    if len(sys.argv) > 2:
        from PIL import Image
        prev = Path(sys.argv[2]); prev.mkdir(parents=True, exist_ok=True)
        for name, rows in (("miasma", [[Image.alpha_composite(Image.fromarray(b[i].a), Image.fromarray(f[i].a)) for i in range(0, 36, 3)]]), ("lick", [[Image.fromarray(l[i].a) for i in range(0, 31, 3)]])):
            w, h = rows[0][0].size; im = Image.new("RGBA", (w * 6, h * 2), (70, 76, 80, 255))
            for n, c in enumerate(rows[0]): im.alpha_composite(c, (n % 6 * w, n // 6 * h))
            im.resize((im.width * 3, im.height * 3), 0).save(prev / (name + ".png"))
