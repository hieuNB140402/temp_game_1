"""The EXECUTE button of the battle panel (UltimateFace): each hero's ultimate as a wide picture, and the fire that burns behind the button.
  <venv python> -I ultimate.py pics <raw captures of tools/rig/skill_art_shot.gd> <out dir>      sk_<hero>_execute_w.png, W x H
  <venv python> -I ultimate.py fire <out png>      FRAMES cells of CW x CH art pixels, COLS in a row, seamless from side to side
The raw captures: skill_art_shot.gd -- <raw dir> <hero id> <sk_..._execute>. (numpy, scipy, Pillow)"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 640, 260
PICS = {   # frame, middle x, middle y, height of the crop, in raw px of the 1080 x 900 band
    "sk_aldric_execute": (72, 600, 245, 436), "sk_hellfire_execute": (73, 600, 440, 340),
    "sk_althea_execute": (16, 440, 390, 500), "sk_valeria_execute": (104, 610, 515, 380)}
CW, CH, FRAMES, COLS, FADE = 128, 24, 24, 4, 8
K = 2
FIRE = ["5c1210", "a82a14", "e85c1c", "fbab3a", "ffe79a"]
CUTS = [.14, .27, .43, .62, .82]
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def pics(raw, out):
    for sid, (f, cx, cy, h) in PICS.items():
        a = np.asarray(Image.open(f"{raw}/{sid}/f_{f:03d}.png").convert("RGB")).astype(int)
        big = np.zeros((900 + 600, 1080 + 800, 3), np.uint8); ink = np.median(a[-60:, :200].reshape(-1, 3), 0)
        m = np.abs(a - ink).sum(2) > 9
        big[:] = (12, 7, 9)
        big[300:1200, 400:1480][m] = a[m]
        w = h * W // H; x, y = cx + 400 - w // 2, cy + 300 - h // 2
        im = Image.fromarray(big[y:y + h, x:x + w]).resize((W, H), Image.BOX)
        im.quantize(96, dither=0).save(f"{out}/{sid}_w.png", optimize=True)


def fire(path):
    rng = np.random.default_rng(5)
    w, h = CW * K, (CH + 8) * K
    yy, xx = np.mgrid[0:h, 0:w].astype(float); base = h - 5 * K
    u = np.zeros((h, w)); v = np.zeros((h, w)); t = np.zeros((h, w)); out = []
    kx = np.fft.fftfreq(w) * 2 * np.pi; ky = np.fft.fftfreq(h) * 2 * np.pi
    k2 = kx[None] ** 2 + ky[:, None] ** 2; k2[0, 0] = 1
    def move(f):   # wraps from side to side, open at the top
        return map_coordinates(np.pad(f, ((0, 0), (8, 8)), mode="wrap"), [np.clip(yy - v, 0, h - 1), (xx - u) % w + 8], order=1, mode="constant")
    n_t = 17; ph = rng.random((n_t, 3)) * 6.28
    for n in range(120 + (FRAMES + FADE) * 3):
        s = n * .11
        for c in range(n_t):
            cx = (c + .5) * w / n_t + np.sin(s * (.7 + .05 * (c % 5)) + ph[c, 0]) * 2.6 * K
            amp = .86 + .34 * np.sin(s * (1.1 + .13 * (c % 4)) + ph[c, 1])
            dx = (xx - cx + w / 2) % w - w / 2
            t = np.maximum(t, amp * np.exp(-(dx / (3.6 * K)) ** 2 - ((yy - base) / (2.6 * K)) ** 2))
        t = np.maximum(t, (.62 + .10 * np.sin(xx * 2 * np.pi * 3 / w + s)) * np.exp(-((yy - base) / (3.6 * K)) ** 2))   # one bed of fire: no gaps between the tongues
        t = np.minimum(t, 1.05)
        curl = np.gradient(v, axis=1) - np.gradient(u, axis=0)
        gy, gx = np.gradient(np.abs(curl)); g = np.hypot(gx, gy) + 1e-5
        u += .16 * (gy / g) * curl; v -= .16 * (gx / g) * curl
        v -= .22 * t; u += .07 * t * gaussian_filter(rng.standard_normal((h, w)), 2 * K, mode=("nearest", "wrap")) * 9
        fu, fv = np.fft.fft2(u), np.fft.fft2(v); d = (kx[None] * fu + ky[:, None] * fv) / k2
        u = np.fft.ifft2(fu - kx[None] * d).real * .98; v = np.fft.ifft2(fv - ky[:, None] * d).real * .98
        sp = np.hypot(u, v); lim = np.minimum(1, 2.0 / (sp + 1e-6)); u *= lim; v *= lim
        u, v, t = move(u), move(v), move(t)
        t = np.clip(t - .008 - .030 * (1 - np.clip(t, 0, 1)) ** 1.1, 0, None)
        if n >= 120 and n % 3 == 0: out.append(t.copy())
    f = np.array(out); a = np.linspace(0, 1, FADE, endpoint=False)[:, None, None]
    f[:FADE] = f[FRAMES:FRAMES + FADE] * (1 - a) + f[:FADE] * a
    f = f[:FRAMES, h - CH * K:].reshape(FRAMES, CH, K, CW, K).mean((2, 4))
    f = f - np.clip((CH * .2 - np.arange(CH)) / (CH * .2), 0, 1)[None, :, None] * .6
    sheet = np.zeros((-(-FRAMES // COLS) * CH, COLS * CW, 4), np.uint8)
    for i, c in enumerate(f):
        cell = np.zeros((CH, CW, 4), np.uint8)
        for col, cut in zip(FIRE, CUTS): cell[c > cut] = (*rgb(col), 255)
        solid = cell[..., 3] > 0; near = sum(np.roll(solid, s, (0, 1)) for s in [(0, 1), (0, -1), (1, 0), (-1, 0)]); cell[solid & (near == 0)] = 0
        sheet[i // COLS * CH:i // COLS * CH + CH, i % COLS * CW:i % COLS * CW + CW] = cell
    Image.fromarray(sheet).save(path, optimize=True)


if __name__ == "__main__":
    pics(*sys.argv[2:4]) if sys.argv[1] == "pics" else fire(sys.argv[2])
