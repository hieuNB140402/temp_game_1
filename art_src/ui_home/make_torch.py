"""The wall torches of Home: a flame from a small fluid simulation (hot gas that rises, curls and cools), brought down to art pixels and flat
tones, and the wrought iron basket it burns in, lit from above.
<venv python> -I art_src/ui_home/make_torch.py <out png> [8|6] [preview gif]      (numpy, scipy, Pillow)
One sheet: FRAMES cells of the flame, COLS in a row, then the iron. HomeScenery (TORCH_*) reads it with the same numbers."""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

PX = int(sys.argv[2]) if len(sys.argv) > 2 else 8      # points a pixel on the 1080 x 1920 background, whose own is 4
SW, SH = 32, 56        # what the simulation covers, in the background's pixels
W, H = {6: (21, 37), 8: (16, 28)}[PX]                 # one flame cell, in art pixels
FRAMES, COLS, FADE = 40, 10, 12
K = 3                  # simulation cells to one of those
IW, IH = {6: (20, 25), 8: (16, 20)}[PX]               # the iron
rng = np.random.default_rng(11)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
FIRE = ["8a2414", "c8451c", "ee7a24", "fbb440", "ffe28c"]
CUTS = [.17, .30, .45, .62, .80]


def simulate():
    w, h = SW * K, (SH + 10) * K
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u = np.zeros((h, w)); v = np.zeros((h, w)); t = np.zeros((h, w))
    kx = np.fft.fftfreq(w) * 2 * np.pi; ky = np.fft.fftfreq(h) * 2 * np.pi
    k2 = kx[None] ** 2 + ky[:, None] ** 2; k2[0, 0] = 1
    move = lambda f, c: map_coordinates(f, [yy - v * c, xx - u * c], order=1, mode="constant")
    base = h - 7 * K; mid = w / 2 - .5; out = []
    phase = rng.random(8) * 6.28
    for n in range(150 + (FRAMES + FADE) * 3):
        s = n * .11
        for c in range(5):       # five tongues that wander over the coals
            cx = mid + (c - 2) * 3.3 * K + np.sin(s * (.9 + .23 * c) + phase[c]) * 1.7 * K
            amp = (1.02 - .11 * abs(c - 2)) + .24 * np.sin(s * (1.7 + .41 * c) + phase[c] * 2)
            t = np.maximum(t, amp * np.exp(-((xx - cx) / (2.7 * K)) ** 2 - ((yy - base) / (3.0 * K)) ** 2))
        t = np.minimum(t, 1.05)
        curl = np.gradient(v, axis=1) - np.gradient(u, axis=0)
        gy, gx = np.gradient(np.abs(curl)); g = np.hypot(gx, gy) + 1e-5
        u += .20 * (gy / g) * curl; v -= .20 * (gx / g) * curl
        v -= .27 * t; u += (mid - xx) * .0016 * t * (yy < base) + .03 * np.sin(s * .8) * t
        u += .075 * t * gaussian_filter(rng.standard_normal((h, w)), 2.2 * K) * 9
        fu, fv = np.fft.fft2(u), np.fft.fft2(v)     # keep the gas from piling up
        d = (kx[None] * fu + ky[:, None] * fv) / k2
        u = np.fft.ifft2(fu - kx[None] * d).real * .985; v = np.fft.ifft2(fv - ky[:, None] * d).real * .985
        sp = np.hypot(u, v); lim = np.minimum(1, 2.7 / (sp + 1e-6)); u *= lim; v *= lim
        u, v, t = move(u, 1), move(v, 1), move(t, 1)
        t = np.clip(t - .0050 - .0190 * (1 - np.clip(t, 0, 1)) ** 1.1, 0, None)
        if n >= 150 and n % 3 == 0: out.append(t.copy())
    f = np.array(out)
    a = np.linspace(0, 1, FADE, endpoint=False)[:, None, None]
    f[:FADE] = f[FRAMES:FRAMES + FADE] * (1 - a) + f[:FADE] * a       # the end runs into the start
    return f[:FRAMES, h - SH * K:]


def flame(field):
    c = PX * K / 4; f = np.array(Image.fromarray(field.astype(np.float32)).resize((W, H), Image.BOX, box=(SW * K / 2 - W * c / 2, SH * K - H * c, SW * K / 2 + W * c / 2, SH * K)))
    f = f - np.clip((H * .23 - np.arange(H)) / (H * .23), 0, 1)[:, None] * .7      # dies out below the top of the cell
    a = np.zeros((H, W, 4), np.uint8)
    for c, cut in zip(FIRE, CUTS): a[f > cut] = (*rgb(c), 255)
    solid = a[..., 3] > 0      # no lone pixels
    near = sum(np.roll(solid, s, (0, 1)) for s in [(0, 1), (0, -1), (1, 0), (-1, 0)])
    a[solid & (near == 0)] = 0
    return a


SPARKS = [(rng.integers(0, FRAMES), rng.uniform(-4, 4), rng.uniform(1.0, 2.1), rng.uniform(0, 6.28), int(rng.integers(12, 20))) for _ in range(5)]


def sparks(a, i):
    for start, x, speed, ph, life in SPARKS:
        age = (i - start) % FRAMES
        if age >= life: continue
        px = int(round(W / 2 + x + np.sin(age * .5 + ph) * 2 + x * age * .05)); py = int(round(H * .55 - age * speed))
        if 0 <= px < W and 0 <= py < H and a[py, px, 3] == 0: a[py, px] = (*rgb("fbb440" if age < life * .4 else "ee7a24" if age < life * .75 else "8a2414"), 255)


mid = lambda px: 12 if px == 6 else 10      # the column the flame stands on


def iron():
    """Seen from the side, the wall on the left. The rim is row 3, the flame stands in it; its middle is column 12 (10 at PX 8)."""
    m = np.zeros((IH, IW, 4), np.uint8)
    T = ["100f14", "22212a", "35333f", "4d4a57", "6a6573", "a06a48", "e09a4c"]
    def p(x, y, t):
        if 0 <= x < IW and 0 <= y < IH: m[y, x] = (*rgb(T[t]), 255)
    def box(x0, y0, x1, y1, t):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): p(x, y, t)
    big = PX == 6
    mid, r, deep = (12, 6, 5) if big else (10, 5, 4)
    foot = IH - 2                                             # the strap on the wall
    box(0, 2, 3 if big else 2, foot, 2); box(0, 2, 0, foot, 1); box(3 if big else 2, 3, 3 if big else 2, foot // 2 + 2, 3)
    box(1, 1, 2 if big else 1, 1, 3); box(1, foot + 1, 2 if big else 1, foot + 1, 1)
    for y in (4, (foot + 4) // 2, foot - 2): p(1, y, 4); p(1, y + 1, 0)
    arm = 3 + deep + 3
    box(3, arm, mid, arm, 3); box(3, arm + 1, mid, arm + 1, 1)   # the arm, the brace under it, the stem
    n = mid - 4
    for i in range(n + 1):
        y = arm + 2 + round((foot - 2 - arm - 2) * (1 - (i / n) ** 2) ** .5); p(3 + i, y, 2); p(3 + i, y + 1, 0)
    box(mid - 1, arm - 2, mid + 1, arm + 3, 1); box(mid - 1, arm - 2, mid, arm + 2, 2); box(mid - 2, arm, mid + 2, arm, 4); p(mid, arm + 4, 1)
    for k in range(deep + 1):                                  # the basket: coals behind bars
        y = 4 + k; half = r - 1 - k * (.62 if big else .7)
        for x in range(int(round(mid - half)), int(round(mid + half)) + 1):
            hot = 1.05 - k * .19 - abs(x - mid) * .10 + ((x * 7 + y * 13) % 5 - 2) * .09
            m[y, x] = (*rgb(["1c1012", "4a1a14", "98301a", "e0682a", "fbb040"][int(np.clip(hot * 4.6, 0, 4))]), 255)
        for b in ((-1, -.38, .38, 1)): p(int(round(mid + b * half)), y, 2 if b < 0 else 1)
    y = 4 + deep // 2 + 1; half = int(round(r - 1 - (y - 4) * .62)); box(mid - half, y, mid + half, y, 3)
    box(mid - 2, 4 + deep, mid + 2, 4 + deep, 1)
    box(mid - r, 3, mid + r, 3, 6); p(mid - r, 3, 4); p(mid + r, 3, 4); box(mid - r + 1, 4, mid + r - 1, 4, 1)
    for x in (mid - r, mid + r): p(x, 2, 4); p(x, 1, 6)       # the two spikes of the rim
    return m


if __name__ == "__main__":
    cells = [flame(f) for f in simulate()]
    for i, c in enumerate(cells): sparks(c, i)
    rows = -(-FRAMES // COLS)
    sheet = np.zeros((rows * H + IH, COLS * W, 4), np.uint8)
    for i, c in enumerate(cells): sheet[i // COLS * H:i // COLS * H + H, i % COLS * W:i % COLS * W + W] = c
    ir = iron(); sheet[rows * H:, :IW] = ir
    Image.fromarray(sheet).save(sys.argv[1], optimize=True)
    lum = [round(float((c[..., :3].sum(axis=-1) * (c[..., 3] > 0)).sum()) / 1e5, 2) for c in cells]
    print("light of each frame:", [round(l / max(lum), 2) for l in lum])
    if len(sys.argv) > 3:
        fr = []
        for c in cells:
            bg = Image.new("RGBA", (30, H + IH), (24, 25, 32, 255)); bg.alpha_composite(Image.fromarray(c), (mid(PX) + 3 - W // 2, 1)); bg.alpha_composite(Image.fromarray(ir), (3, H - 3))
            fr.append(bg.convert("RGB").resize((30 * PX * 2, (H + IH) * PX * 2), 0))
        fr[0].save(sys.argv[3], save_all=True, append_images=fr[1:], duration=50, loop=0)
        st = Image.new("RGB", (fr[0].width * 5, fr[0].height)); [st.paste(fr[j * 6], (fr[0].width * j, 0)) for j in range(5)]; st.save(sys.argv[3] + ".png")
