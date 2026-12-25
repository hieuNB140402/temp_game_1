"""His end: the eclipse eats him. python -I swallow.py <out dir> <rig dir>. The rig's own picture at SWALLOW (knight_states.py, clip "defeated") is wound into the sun cell by cell: what is near goes first, what is
far (the greatsword's point) last, every cell keeps its neighbours, so the plate draws out into threads without tearing. Anchored on the ground point "sun_hold", like sun_out; the rig hides its parts from that moment."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent / "rig/tools")]; import fxkit as fk  # noqa: E402
from flames import F  # noqa: E402
from knight_states import SUN_HOLD, SWALLOW  # noqa: E402
from rigtrail import Rig  # noqa: E402

FPS, G = 42, 4; W, H = 190, 170; CX, CY = 95, 68   # the sun's centre on the sheet
WAIT, FALL, FAR, DISC = 0.31, 0.36, 104.0, 23.0


def picture(rig: Rig, rd: Path) -> np.ndarray:
    """The rig at SWALLOW, one cell = one art px, the sun's centre at (CX, CY)."""
    a = next(v for k, v in rig.d["anims"].items() if k == "defeated"); t = SWALLOW - 0.004; pose = rig.pose(a, t); im = Image.new("RGBA", (W, H)); gx, gy = rig.d["ground"]; ox, oy = (gx + SUN_HOLD[0]) / G - CX, (gy + SUN_HOLD[1]) / G - CY
    on = {tr["part"]: next((k[4] for k in reversed(tr["keys"]) if k[0] <= t), 1) for tr in a["tracks"]}
    for p in sorted(rig.d["parts"], key=lambda q: q["z"]):
        n = p["name"]
        if n in ("ground", "sun") or on.get(n, 0 if n in rig.d["hidden"] else 1) == 0: continue
        m = np.array(rig.world(pose, n), float); m = np.vstack([m, [0, 0, 1]])[:3] if m.shape[0] == 2 else m
        o = np.eye(3); o[0, 2], o[1, 2] = p["origin"][0] - p["pivot"][0], p["origin"][1] - p["pivot"][1]; q = np.array([[1 / G, 0, -ox], [0, 1 / G, -oy], [0, 0, 1]]) @ m @ o
        im.alpha_composite(Image.open(rd / p["texture"]).convert("RGBA").transform((W, H), Image.AFFINE, tuple(np.linalg.inv(q)[:2].flatten()), Image.NEAREST))
    q = np.array(im); q[..., 3] = (q[..., 3] > 127) * 255; return q


def main() -> None:
    out, rd = Path(sys.argv[1]), Path(sys.argv[2]); rig = Rig(rd / "rig.json"); pic = picture(rig, rd); yy, xx = np.mgrid[0:H, 0:W]; dx, dy = xx + .5 - CX, yy + .5 - CY; rho, phi = np.hypot(dx, dy), np.arctan2(dy, dx)
    rgb = Image.fromarray(pic[..., :3]).quantize(110, dither=0).convert("RGB"); pic[..., :3] = np.array(rgb); r0 = np.linspace(0, FAR * 1.35, 900); fr = []
    for i in range(int((WAIT + FALL) * FPS) + 2):
        t = i / FPS; u = np.clip((t - WAIT * r0 / FAR) / FALL, 0, 1); r = np.maximum.accumulate(r0 * (1 - u ** 2.3)); turn = 1.15 * u ** 1.7
        s = np.interp(rho, r, r0); k = np.interp(s, r0, turn); uu = np.interp(s, r0, u); a = phi - k; sx, sy = np.floor(CX + s * np.cos(a)).astype(int), np.floor(CY + s * np.sin(a)).astype(int)
        ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H) & (rho < r[-1]); o = np.zeros((H, W, 4), np.uint8); o[ok] = pic[sy[ok], sx[ok]]
        o[(uu > .30) & (rho < 4 + 11 * np.clip((uu - .3) / .5, 0, 1) + 1.6 * np.sin(5 * phi - 14 * t))] = 0; m = o[..., 3] > 0; c = o[..., :3].astype(float); lum = c.max(-1)   # what has fallen to the middle is gone
        solid = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1); edge = m & ~solid & (rho > DISC)
        deep = m & (rho <= DISC) & (uu > .22); c[deep] *= np.where(uu[deep] > .5, .38, .66)[:, None]   # over the disc it sinks into the dark
        c[edge & (uu > .3)] = (150, 26, 24); c[edge & (uu > .5)] = (228, 62, 28); c[edge & (uu > .68)] = (255, 150, 66); gl = solid & (uu > .55) & (rho > DISC) & (lum > 92); c[gl] = (214, 78, 40)   # its rim takes fire, the plate keeps its own colour
        o[..., :3] = np.clip(np.round(c / 5) * 5, 0, 255); fr.append(F(o))
    fk.save(out, "swallow", fr, FPS, (CX, CY))


main()
