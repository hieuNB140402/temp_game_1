"""His own pictures laid large: Giant(rig dir, form, parts) keeps them with a palette of 150 colours, four times as fine, so they can be turned and grown without ragged slopes."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import Frame  # noqa: E402

rot = lambda d: np.array([[math.cos(math.radians(d)), -math.sin(math.radians(d))], [math.sin(math.radians(d)), math.cos(math.radians(d))]])


def epx(a: np.ndarray) -> np.ndarray:
    """Twice as large with its slopes kept clean (Scale2x)."""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0))); c, u, d, l, r = p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; q = lambda x, y: (x == y).all(-1)
    o = np.repeat(np.repeat(a, 2, 0), 2, 1); ok = ~q(u, d) & ~q(l, r)
    for (i, j), m, s in (((0, 0), q(l, u), l), ((0, 1), q(u, r), r), ((1, 0), q(l, d), l), ((1, 1), q(d, r), r)): k = ok & m; o[i::2, j::2][k] = s[k]
    return o


class Giant:
    def __init__(self, d: dict, rig_dir: Path, form: str, names: list, colours: int = 150):
        P = {p["name"]: p for p in d["parts"]}; mv = d["forms"][form]["origins"] if form else {}; n = d["flicker"]["frames"]; raw = {}; self.at, self.piv = {}, {}
        for k in names:
            i = np.asarray(Image.open(rig_dir / form / P[k]["texture"]).convert("RGBA")); i = i[:, : i.shape[1] // n] if k in d["flicker"]["parts"] else i; raw[k] = i[::2, ::2]; o = mv.get(k, P[k]["origin"]); self.at[k] = np.array(P[k]["pivot"]) / 2; self.piv[k] = (np.array(P[k]["pivot"]) - o) / 2
        a = np.concatenate([v.reshape(-1, 4) for v in raw.values()]); pal = Image.fromarray(a[None, a[:, 3] > 100, :3].astype(np.uint8)).quantize(colours, dither=Image.Dither.NONE); self.tex = {}
        for k, v in raw.items(): q = np.asarray(Image.fromarray(v[..., :3]).quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")); self.tex[k] = epx(epx(np.dstack([q, np.where(v[..., 3] > 100, 255, 0).astype(np.uint8)])))

    def lay(self, f: Frame, name: str, M: np.ndarray, at, only=None) -> np.ndarray:
        """One picture, its joint on `at`, through M (cells for a texel); `only`: where it may be. Returns where it is."""
        t, piv = self.tex[name], self.piv[name]; I = np.linalg.inv(M); dx, dy = f.x - at[0], f.y - at[1]
        u = np.floor((I[0, 0] * dx + I[0, 1] * dy + piv[0]) * 4).astype(int); v = np.floor((I[1, 0] * dx + I[1, 1] * dy + piv[1]) * 4).astype(int); k = (u >= 0) & (v >= 0) & (u < t.shape[1]) & (v < t.shape[0]); s = t[np.clip(v, 0, t.shape[0] - 1), np.clip(u, 0, t.shape[1] - 1)]; k &= s[..., 3] > 100
        if only is not None: k &= only
        f.a[k] = s[k]; return k
