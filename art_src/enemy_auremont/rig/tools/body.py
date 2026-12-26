"""A body with weight. flow(target, t0, t1) follows a key-framed pose with a spring for every part, each with its own quickness: the hips set off first and stop first, then the back, the shoulders, the arm,
the wrist and the head come after, swing a little past and settle. So nothing starts or stops together and no pose is ever dead still: breath() keeps the chest, the free arm and the head alive.
glide(road, t0, t1) carries the body along its keys without a corner; bob() lets it sink onto a foot that lands and rise over a foot that passes."""
import math

STEP = 1 / 240
# (quickness, how much it is damped: under 0.7 it swings past, how much later than the hips)
PART = {"pel": (24, 0.85, 0.0), "lean": (19, 0.62, 0.015), "sl": (23, 0.60, 0.03), "sr": (17, 0.60, 0.06), "hl": (25, 0.70, 0.035), "al": (21, 0.62, 0.075), "hr": (12, 0.55, 0.08), "pad": (18, 0.45, 0.06), "head": (13, 0.66, 0.05), "core": (20, 0.8, 0.0), "bl": (27, 0.74, 0.03), "gp": (25, 0.72, 0.035), "lu": (25, 0.72, 0.03), "lx": (22, 0.68, 0.055), "lw": (17, 0.55, 0.08), "ru": (23, 0.72, 0.035), "rx": (20, 0.68, 0.06), "rw": (16, 0.55, 0.085), "fk": (30, 1.0, 0.0), "kn": (14, 1.0, 0.0), "gl": (15, 1.0, 0.0), "two": (15, 1.0, 0.0), "wind": (14, 0.9, 0.0), "gust": (14, 0.9, 0.0)}


def _spring(f, w, z, late, t0, t1) -> list:
    lead = 2 * z / w - late; n = round((t1 - t0) / STEP) + 1; x = list(f(t0)); v = [0.0] * len(x); out = []
    for i in range(n):
        out.append(tuple(x)); g = f(t0 + i * STEP + lead)
        for k in range(len(x)): v[k] += ((g[k] - x[k]) * w * w - 2 * z * w * v[k]) * STEP; x[k] += v[k] * STEP
    return out


def _read(a: list, t0: float, t: float) -> tuple:
    u = max(0.0, min(len(a) - 1.001, (t - t0) / STEP)); i = int(u); return tuple(p + (q - p) * (u - i) for p, q in zip(a[i], a[i + 1]))


def flow(target, t0: float, t1: float):
    """target(t) -> a normed pose; gives back pose(t)"""
    one = {n: isinstance(target(t0)[n], tuple) for n in PART}; run = {n: _spring(lambda t, n=n: target(t)[n] if one[n] else (target(t)[n],), w, z, late, t0, t1) for n, (w, z, late) in PART.items()}

    def pose(t: float) -> dict:
        s = dict(target(t))
        for n, a in run.items(): q = _read(a, t0, t); s[n] = q if one[n] else q[0]
        return s
    return pose


def glide(road: list, t0: float, t1: float, w: float = 17.0):
    def line(t):
        for (a, x), (b, y) in zip(road, road[1:]):
            if t <= b: return (x + (y - x) * max(0.0, (t - a) / (b - a)),)
        return (road[-1][1],)
    run = _spring(line, w, 0.92, 0.0, t0, t1); return lambda t: _read(run, t0, t)[0]


def breath(s: dict, t: float, much: float = 1.0) -> dict:
    a, b = math.sin(t * 2.5), math.sin(t * 1.7 + 0.8); m = much
    return dict(s, lean=s["lean"] + 0.55 * a * m, head=s["head"] - 0.8 * math.sin(t * 2.5 - 0.7) * m, sl=(s["sl"][0], s["sl"][1] - 0.35 * a * m), sr=(s["sr"][0], s["sr"][1] - 0.35 * a * m), hl=(s["hl"][0] + 0.5 * b * m, s["hl"][1] - (0.55 * math.sin(t * 2.5 - 0.5) + 0.25 * math.sin(t * 5.3)) * m), al=(s["al"][0], s["al"][1], s["al"][2] + 1.8 * math.sin(t * 2.5 - 1.1) * m), hr=(s["hr"][0] + 0.25 * a * m, s["hr"][1] - 0.25 * a * m), lu=s["lu"] + 1.1 * b * m, lx=s["lx"] + 2.2 * math.sin(t * 2.5 - 0.6) * m, ru=s["ru"] + 1.0 * a * m, rx=s["rx"] + 2.0 * math.sin(t * 2.1 + 0.9) * m)


def bob(steps: dict, t: float) -> float:
    """Down (art px): 1.3 as a foot takes the weight, a little up while the other passes."""
    y = 0.0
    for foot in steps.values():
        for lift, land, _, high, *_ in foot:
            if lift < t < land: u = (t - lift) / (land - lift); y -= 0.5 * math.sin(math.pi * u)
            if t >= land - 0.03: d = t - land + 0.03; y += min(2.2, 0.8 + high * 0.09) * math.sin(min(1.0, d / 0.09) * math.pi / 2) * math.exp(-max(0.0, d - 0.09) * 9)
    return y
