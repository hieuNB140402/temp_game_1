"""The Sunpiercer's attacks. He never closes in: each shot is a step into the wide stance, a draw with the whole back, and a recoil that ploughs his heels over the stones.
The place of the pelvis in both pictures: pel_d = pel_s - (44, 20); the back foot of the second picture stands 92 further back, so rf_d = rf_s - 92. FX params of the rig: nock (the arrow grows on the string), loose (the string lets go)."""
import math

from archer_pose import clip, pulse

SHOT_HIT, SHOT_LOOSE, NOCK_AT = 1.15, 0.93, 0.44
READY = {"pel": (6, 20, -1), "tor": -11, "head": (-3, 4, -8), "bh": (10, -10), "bw": 4, "rh": (-6, -14), "rw": 10, "flap": 8, "pau": 4}
AIM = {"set": "d", "pel": (8, 6, 1), "tor": 1, "head": (-1, 1, -3), "arr": 1, "pull": 1., "on": 1., "flap": 4, "flat": 1.}


def draw_pull(t: float) -> float:
    """How far the string is back at `t` in the first shot (the effect script asks too)."""
    u = max(0.0, min(1.0, (t - 0.47) / 0.33)); return u * u * (3 - 2 * u)


def shot(rig) -> dict:
    """He sinks over his front knee (the tell), throws the back foot far out behind him and lands wide, side on; two fingers take fire off the ring and set it to the string, and he opens the bow with his whole back until the arrow has grown
    out of the thread between his hands. A held breath: everything trembles but the eye. The string goes: arms fly apart, the bow tips over, the heels plough back; he watches it fly, lets the bow sink and steps home."""
    s1 = {"fol": 1., "pel": (26, 0, 4), "tor": 6, "head": (0, 0, 8), "bh": (-6, -36), "bw": 30, "rh": (6, -30), "rw": -24, "lf": (-4, -10, -10), "rf": (40, -16, 10), "flap": 22, "pau": 6}
    d1 = {"set": "d", "pel": (-18, -20, 4), "tor": 7, "head": (1, 0, 10), "bh": (12, 26), "bw": 14, "pull": 0., "on": 0., "cl": 0.7, "shw": 10, "el": -1., "lf": (-4, -10, -10), "rf": (-52, -16, 10), "flap": 22}
    land = {"set": "d", "pel": (4, 26, -1), "tor": -8, "head": (-3, 3, -7), "bh": (10, 16), "bw": 4, "pull": 0., "on": 0., "cl": 1., "shw": 24, "flap": -12, "el": -1.}
    hook = {"set": "d", "pel": (2, 18, 0), "tor": -7, "head": (-2, 2, -5), "bh": (0, 2), "bw": 0, "pull": 0., "on": 1., "flap": -4, "flat": 1.}
    full = dict(AIM, pel=(12, 10, 2), tor=3, head=(-2, 1, -4)); held = dict(AIM, pel=(15, 14, 2), tor=4, head=(-3, 2, -5))
    off = dict(held, arr=0, pull=0., on=0., sh=(46, -8), shw=-10, bh=(-10, 0), bw=-4)
    open_ = {"set": "d", "fol": 0.4, "pel": (20, 10, 4), "tor": 9, "head": (-3, 1, -2), "pull": 0., "on": 0., "sh": (124, 0), "shw": 0, "flat": 1., "mir": 1., "bh": (-20, -4), "bw": -20, "flap": 26, "lf": (8, 0, 0), "rf": (8, 0, 0)}
    slid = dict(open_, pel=(34, 22, 1), tor=2, head=(-3, 2, -4), es=-1., flat=0., sh=(122, 62), bh=(-2, 6), bw=-30, flap=-14, lf=(26, 0, 0), rf=(26, 0, 0))
    watch = dict(slid, pel=(32, 18, 0), tor=0, sh=(106, 92), bh=(6, 18), bw=-22, flap=4)
    d2 = {"set": "d", "pel": (2, 2, -2), "tor": -4, "head": (0, 1, 2), "pull": 0., "on": 0., "cl": 0., "es": -1., "mir": 1., "sh": (92, 96), "bh": (22, 70), "bw": 2, "fol": 0.4, "lf": (14, -8, 4), "rf": (-40, -14, 14), "flap": -14}
    s2 = {"pel": (40, 18, -2), "tor": -4, "head": (0, 1, 2), "bh": (-6, -26), "bw": 16, "rh": (4, -16), "rw": -12, "lf": (14, -8, 4), "rf": (46, -12, 12), "flap": -14}
    keys = [(0.0, {}), (0.13, READY, "o"), (0.17, dict(READY, pel=(4, 25, -2), tor=-13), "s"), (0.26, s1, "i"), (0.277, d1, "l"), (0.35, land, "i"), (0.39, dict(land, pel=(4, 20, 0), tor=-6), "o"), (0.46, hook, "s"), (0.80, full, "s"), (SHOT_LOOSE - 0.002, held, "s"), (SHOT_LOOSE + 0.016, off, "l"), (0.985, open_, "o"), (1.13, slid, "o"), (1.38, watch, "s"), (1.56, d2, "s"), (1.577, s2, "l"), (1.72, {"pel": (8, 12, 0), "tor": -4, "head": (-1, 2, -3), "bh": (3, -6), "rf": (2, 0, 0), "flap": 8}, "s"), (1.95, {}, "s")]
    def strain(t: float, s: dict) -> dict:
        if 0.46 <= t <= SHOT_LOOSE: s["pull"] = draw_pull(t)
        if s.get("set") == "d": s["arr"] = 1 if 0.62 <= t < SHOT_LOOSE else 0
        if 0.66 < t < SHOT_LOOSE: q = math.sin(t * 150) * min(1.0, (t - 0.66) / 0.2); s["tor"] += 0.5 * q; s["bw"] += 0.9 * q
        return s
    end = 1.95; return clip(rig, "atk_sshot", [(t, s, *(e or ["s"])) for t, s, *e in keys], {"nock": pulse(end, (NOCK_AT, 0.52)), "loose": pulse(end, (SHOT_LOOSE, 1.0)), "plant": pulse(end, (0.35, 0.41)), "skid": pulse(end, (0.985, 1.04))}, hit=SHOT_HIT, tweak=strain, steady=True)


# ---- 2. Homing Shaft: a shot from a leap back; the arrow drags a burning thread out of his hand, and he tears it home through the hero's back ----
HOME_HIT, HOME_LOOSE, HOME_END, BACK_HIT = 1.15, 0.93, 1.5, 0.60   # clip 1 runs to HOME_END, clip 2 starts there (second impact 950 ms after the first)
LOW = {"set": "d", "fol": 1., "pel": (62, 62, -2), "tor": -15, "head": (-4, 4, -6), "pull": 0., "on": 0., "bh": (0, 14), "bw": -34, "sh": (6, 30), "es": -1., "lf": (22, 0, 0), "rf": (54, 0, 0), "flap": 6}   # how he crouches with the thread in his fist


def home_1(rig) -> dict:
    """He sinks and springs up and back off both feet (the tell), knees drawn in, and opens the bow in the air with the whole body tipped at the hero; at the top of the fall he lets go, comes down in a wide crouch and ploughs back. The fist does
    not open: a thread of the string still runs from it to the arrow."""
    s1 = {"fol": 1., "pel": (40, -34, 5), "tor": 5, "head": (0, 0, 8), "bh": (-8, -40), "bw": 26, "rh": (4, -26), "rw": -20, "lf": (0, -12, -34), "rf": (26, -34, 24), "flap": 26, "pau": 6}
    air = {"set": "d", "fol": 1., "flat": 1., "lf": (0, -70, -26), "rf": (-34, -96, 34), "flap": 20}
    d1 = dict(air, pel=(-4, -54, 5), tor=2, head=(1, 0, 8), bh=(6, 14), bw=10, pull=0., on=0., cl=0.4, flat=0., es=1., el=-1., lf=(-6, -26, -34), rf=(-60, -44, 26))
    hook = dict(air, pel=(20, -96, 0), tor=-8, head=(-1, 1, -2), bh=(0, 4), bw=-8, pull=0., on=1., lf=(-2, -84, -20), rf=(-44, -112, 40))
    full = dict(air, pel=(38, -100, -2), tor=-12, head=(-2, 2, -5), bw=-13, pull=1., on=1., flap=-4); held = dict(full, pel=(46, -66, -2), tor=-13, bw=-14, lf=(6, -50, -14), rf=(-10, -74, 30), flap=-22)
    off = dict(held, pel=(47, -58, -1), pull=0., on=0., sh=(46, -8), mir=1., bh=(-8, 0)); open_ = dict(off, pel=(52, -34, 2), tor=-6, bw=-28, sh=(118, 4), bh=(-14, 0), lf=(12, -20, -8), rf=(24, -34, 14), flap=-30)
    land = dict(LOW, pel=(58, 78, -4), tor=-20, head=(-6, 6, -12), bw=-40, mir=1., sh=(92, 60), flap=26); fist = dict(LOW, sh=(30, 66), mir=0.)
    keys = [(0.0, {}), (0.12, READY, "o"), (0.2, dict(READY, pel=(2, 40, -3), tor=-17, bh=(12, 4), rh=(8, 0)), "s"), (0.29, s1, "i"), (0.307, d1, "l"), (0.45, hook, "o"), (0.72, full, "s"), (HOME_LOOSE - 0.002, held, "q"), (HOME_LOOSE + 0.016, off, "l"), (0.99, open_, "o"), (1.06, land, "l"), (1.2, dict(fist, pel=(64, 66, -2)), "o"), (1.34, dict(LOW, pel=(62, 60, -2)), "s"), (HOME_END, LOW, "s")]
    def strain(t: float, s: dict) -> dict:
        if 0.45 <= t <= HOME_LOOSE: u = max(0.0, min(1.0, (t - 0.46) / 0.3)); s["pull"] = u * u * (3 - 2 * u)
        if s.get("set") == "d": s["arr"] = 1 if 0.6 <= t < HOME_LOOSE else 0
        return s
    end = HOME_END; return clip(rig, "atk_shome_1", [(t, s, *(e or ["s"])) for t, s, *e in keys], {"nock2": pulse(end, (0.45, 0.53)), "loose": pulse(end, (HOME_LOOSE, 1.0)), "leapdust": pulse(end, (0.27, 0.33)), "skidfar": pulse(end, (1.06, 1.12))}, hit=HOME_HIT, tweak=strain, steady=True)


def home_2(rig) -> dict:
    """The fist goes out along the slack thread and shuts on it; hips, back and arm tear it home, elbow past the ribs, and he hangs back on it like a man hauling a rope. The arrow comes back through the hero and into the ring it was made of:
    it knocks him upright, the fire goes through him, and he steps home."""
    reach = dict(LOW, pel=(50, 66, -4), tor=-24, head=(-6, 5, -8), bw=-40, bh=(8, 20), sh=(-22, 52), flap=12); shut = dict(reach, pel=(48, 68, -4), tor=-25, sh=(-26, 50))
    rip = dict(LOW, pel=(74, 50, 5), tor=6, head=(-6, 4, -12), bw=-24, bh=(-8, 4), sh=(84, 78), mir=0., flap=-22, lf=(20, 0, 0)); hang = dict(rip, pel=(82, 58, 6), tor=11, head=(-7, 4, -16), sh=(92, 84), flap=-4)
    struck = dict(LOW, pel=(92, 26, 9), tor=19, head=(3, 0, 16), bw=-4, bh=(-14, -20), sh=(80, 30), flap=28, lf=(30, 0, 0), rf=(60, 0, 0)); sag = dict(LOW, pel=(84, 40, 0), tor=-10, head=(-3, 4, -10), bw=-22, bh=(4, 30), sh=(88, 88), flap=-12, lf=(26, 0, 0), rf=(58, 0, 0))
    d2 = {"set": "d", "fol": 0.6, "pel": (22, 6, -2), "tor": -4, "head": (0, 1, 2), "pull": 0., "on": 0., "es": -1., "mir": 1., "sh": (92, 96), "bh": (22, 60), "bw": 0, "lf": (26, -10, 6), "rf": (-26, -14, 14), "flap": -14}
    s2 = {"pel": (62, 20, -2), "tor": -4, "head": (0, 1, 2), "bh": (-6, -26), "bw": 14, "rh": (4, -16), "rw": -12, "lf": (26, -10, 6), "rf": (62, -12, 12), "flap": -14}
    keys = [(0.0, LOW), (0.13, reach, "s"), (0.18, shut, "s"), (0.29, rip, "i"), (0.42, hang, "o"), (0.6, dict(hang, pel=(86, 56, 6), tor=13), "s"), (0.81, dict(hang, pel=(80, 52, 5), tor=9), "s"), (0.86, struck, "o"), (0.93, dict(struck, pel=(96, 30, 8), tor=17), "l"), (1.12, sag, "s"), (1.3, d2, "s"), (1.317, s2, "l"), (1.5, {"pel": (12, 12, 0), "tor": -4, "head": (-1, 2, -3), "bh": (3, -6), "rf": (2, 0, 0), "flap": 8}, "s"), (1.75, {}, "s")]
    def pullback(t: float, s: dict) -> dict:
        if 0.3 < t < 0.8: q = math.sin(t * 130) * (0.6 if t < 0.42 else 1.0); s["tor"] += 0.5 * q; s["sh"] = (s["sh"][0] + 1.4 * q, s["sh"][1])
        return s
    end = 1.75; return clip(rig, "atk_shome_2", [(t, s, *(e or ["s"])) for t, s, *e in keys], {"burst_d": pulse(end, (0.835, 0.9)), "skidfar": pulse(end, (0.29, 0.35), (0.86, 0.92))}, hit=BACK_HIT, tweak=pullback, steady=True)


# ---- 3. Shoot Down the Sun: three arrows into the sky, and while they fall he tears the fourth out of his own chest ----
SKY_HIT, SKY_UP, SKY_END, SUN_HIT, SUN_LOOSE = 1.65, (0.62, 0.90, 1.24), 2.8, 1.05, 0.86   # clip 1 starts 0.05 s into the attack, clip 2 at 2.85
TEAR = (0.17, 0.40); SUN_DRAW = (0.52, 0.78); EMBER_OUT, RELIT = 0.24, 1.42   # clip 2: the fist tears the arrow out; the string goes back; the ring in his chest is dark from EMBER_OUT on
GRASP = {"set": "d", "fol": 1., "pel": (24, 34, -2), "tor": -9, "head": (-4, 5, -14), "pull": 0., "on": 0., "bh": (6, 44), "bw": -8, "cl": 1., "grab": 1., "sh": (0, 0), "es": -1., "lf": (10, 0, 0), "rf": (22, 0, 0), "flap": 4}


def sky_1(rig) -> dict:
    """He throws the back foot out, leans his whole back away and empties the bow at the sky: planted; then a foot further back; then off the ground, knees up. He comes down low and stays there, face lifted, waiting for them to fall;
    they do, one, two, three. Meanwhile he gets up, and his hand has gone to the fire in his chest."""
    s1 = {"fol": 1., "pel": (26, 0, 4), "tor": 6, "head": (0, 0, 12), "bh": (-6, -40), "bw": 34, "rh": (6, -30), "rw": -24, "lf": (-4, -10, -10), "rf": (40, -16, 10), "flap": 22, "pau": 6}
    d1 = {"set": "d", "fol": 1., "pel": (-18, -20, 4), "tor": 12, "head": (1, 0, 14), "bh": (12, 0), "bw": 30, "pull": 0., "on": 0., "cl": 0.5, "shw": 10, "el": -1., "lf": (-4, -10, -10), "rf": (-52, -16, 10), "flap": 22}
    up = {"set": "d", "fol": 1., "flat": 1., "aim": 48., "bw": 48, "tor": 21, "head": (2, 0, 16), "bh": (10, -46)}
    hook1 = dict(up, pel=(4, 26, 1), pull=0., on=1., flap=-10); full1 = dict(up, pel=(12, 20, 3), tor=24, pull=1., on=1., flap=2); off1 = dict(full1, pull=0., on=0., sh=(46, -8), bh=(2, -48)); open1 = dict(off1, pel=(20, 30, 4), tor=27, sh=(112, 14), mir=1., bw=36, flap=24, lf=(6, 0, 0), rf=(6, 0, 0))
    hook2 = dict(up, pel=(30, 12, 2), tor=19, pull=0., on=1., flap=6, lf=(6, 0, 0), rf=(40, -14, 8)); full2 = dict(up, pel=(38, 26, 4), tor=25, pull=1., on=1., flap=-10, lf=(8, 0, 0), rf=(52, 0, 0)); off2 = dict(full2, pull=0., on=0., sh=(46, -8), bh=(2, -48)); open2 = dict(off2, pel=(42, 40, 3), tor=22, sh=(112, 14), mir=1., bw=34, flap=22)
    hook3 = dict(up, pel=(42, -30, 2), tor=17, pull=0., on=1., flap=24, lf=(20, -36, -30), rf=(30, -40, 24)); full3 = dict(up, pel=(46, -78, 4), tor=26, pull=1., on=1., flap=2, lf=(24, -84, -30), rf=(4, -92, 36)); held3 = dict(full3, pel=(48, -74, 4), tor=27)
    off3 = dict(held3, pull=0., on=0., sh=(46, -8), bh=(2, -48)); open3 = dict(off3, pel=(52, -44, 3), tor=20, sh=(114, 10), mir=1., bw=30, flap=-28, lf=(28, -40, -14), rf=(30, -48, 20))
    land = dict(LOW, pel=(60, 80, -3), tor=-16, head=(-4, 6, -4), bw=-30, mir=1., sh=(96, 64), flap=26); wait = dict(LOW, pel=(62, 62, -1), tor=-6, head=(1, 1, 16), bw=-26, bh=(2, 26), mir=1., sh=(88, 92), flap=2)
    rise = dict(GRASP, pel=(44, 46, -1), tor=-2, head=(0, 1, 13), cl=0.15, sh=(70, 80), lf=(18, 0, 0), rf=(42, 0, 0), bw=-16)
    keys = [(0.0, {}), (0.12, READY, "o"), (0.16, dict(READY, pel=(4, 25, -2), tor=-13), "s"), (0.25, s1, "i"), (0.267, d1, "l"), (0.36, hook1, "o"), (0.56, full1, "s"), (SKY_UP[0] - 0.002, dict(full1, tor=25), "l"), (SKY_UP[0] + 0.016, off1, "l"), (0.67, open1, "o"),
            (0.76, hook2, "s"), (0.87, full2, "s"), (SKY_UP[1] - 0.002, dict(full2, tor=26), "l"), (SKY_UP[1] + 0.016, off2, "l"), (0.955, open2, "o"), (1.06, hook3, "s"), (1.18, full3, "o"), (SKY_UP[2] - 0.002, held3, "l"), (SKY_UP[2] + 0.016, off3, "l"), (1.31, open3, "o"), (1.40, land, "i"), (1.6, wait, "o"),
            (2.05, dict(wait, pel=(60, 58, -1), head=(1, 0, 18)), "s"), (2.45, rise, "s"), (SKY_END, GRASP, "s")]
    def strain(t: float, s: dict) -> dict:
        if s.get("set") == "d":
            s["arr"] = 0
            for a, b in zip((0.38, 0.77, 1.07), SKY_UP):
                if a <= t < b: s["arr"] = 1; u = min(1.0, (t - a) / (0.7 * (b - a))); s["pull"] = u * u * (3 - 2 * u)
        return s
    end = SKY_END; ups = [(b, b + 0.06) for b in SKY_UP]
    return clip(rig, "atk_ssky_1", [(t, s, *(e or ["s"])) for t, s, *e in keys], {"looseup": pulse(end, *ups), "spark": pulse(end, *[(a, a + 0.06) for a in (0.38, 0.77, 1.07)]), "plant": pulse(end, (0.33, 0.39), (0.84, 0.89)), "leapdust": pulse(end, (1.0, 1.05)), "skidfar": pulse(end, (1.4, 1.46))}, hit=SKY_HIT, tweak=strain, steady=True)


def sky_2(rig) -> dict:
    """The sky goes dark. The fist shuts on the ring; he folds over it, then the whole body arches open and tears the arrow out, and his chest is black. He lays it on the string, draws with everything he has left and lets it go flat; it
    throws him back over his heels. He hangs there empty until the fire finds its way home, and straightens."""
    grip = dict(GRASP, pel=(22, 48, -4), tor=-19, head=(-6, 7, -20), bh=(12, 56), bw=-16, flap=12)
    torn = dict(GRASP, pel=(40, 14, 5), tor=15, head=(1, 0, 14), cl=0., sh=(104, 6), es=1., mir=1., bh=(-4, 10), bw=14, flap=26, lf=(12, 0, 0), rf=(30, 0, 0)); high = dict(torn, pel=(42, 16, 5), tor=17, sh=(108, -2))
    hook = {"set": "d", "fol": 0.6, "pel": (18, 26, 0), "tor": -7, "head": (-3, 2, -6), "bh": (0, 4), "bw": 0, "pull": 0., "on": 1., "flat": 1., "flap": -14, "lf": (6, 0, 0), "rf": (26, 0, 0)}
    full = dict(hook, pel=(32, 24, 3), tor=6, head=(-2, 1, -5), pull=1., flap=4); held = dict(full, pel=(36, 30, 3), tor=7, head=(-3, 2, -6))
    off = dict(held, pull=0., on=0., sh=(46, -8), bh=(-10, 0), bw=-4); open_ = dict(off, pel=(50, 22, 7), tor=15, head=(-3, 0, 2), sh=(126, -2), mir=1., bh=(-24, -10), bw=-26, flap=32, lf=(18, 0, 0), rf=(44, 0, 0))
    thrown = dict(open_, pel=(76, 48, 3), tor=5, head=(-3, 3, -6), flat=0., es=-1., sh=(118, 64), bh=(-2, 10), bw=-36, flap=-20, lf=(52, 0, 0), rf=(84, 0, 0)); empty = dict(LOW, pel=(82, 64, -4), tor=-20, head=(-6, 6, -18), bw=-30, bh=(8, 34), mir=1., sh=(84, 96), flap=2, lf=(52, 0, 0), rf=(84, 0, 0))
    lit = dict(empty, pel=(84, 46, 1), tor=-3, head=(-1, 1, 6), sh=(92, 80), bw=-14, flap=16)
    d2 = {"set": "d", "fol": 0.6, "pel": (22, 6, -2), "tor": -4, "head": (0, 1, 2), "pull": 0., "on": 0., "es": -1., "mir": 1., "sh": (92, 96), "bh": (22, 60), "bw": 0, "lf": (26, -10, 6), "rf": (-26, -14, 14), "flap": -14}
    s2 = {"pel": (62, 20, -2), "tor": -4, "head": (0, 1, 2), "bh": (-6, -26), "bw": 14, "rh": (4, -16), "rw": -12, "lf": (26, -10, 6), "rf": (62, -12, 12), "flap": -14}
    keys = [(0.0, GRASP), (0.13, grip, "o"), (TEAR[0], dict(grip, pel=(22, 50, -4), tor=-20), "l"), (0.28, torn, "i"), (TEAR[1], high, "o"), (0.51, hook, "s"), (SUN_DRAW[1], full, "s"), (SUN_LOOSE - 0.002, held, "s"), (SUN_LOOSE + 0.016, off, "l"), (0.915, open_, "o"), (1.09, thrown, "o"), (1.45, empty, "s"), (1.62, dict(empty, pel=(82, 66, -4)), "s"), (1.76, lit, "o"), (1.98, d2, "s"), (1.997, s2, "l"), (2.18, {"pel": (12, 12, 0), "tor": -4, "head": (-1, 2, -3), "bh": (3, -6), "rf": (2, 0, 0), "flap": 8}, "s"), (2.45, {}, "s")]
    def strain(t: float, s: dict) -> dict:
        if s.get("set") == "d": s["arr"] = 1 if 0.51 <= t < SUN_LOOSE else 0
        if 0.51 <= t <= SUN_LOOSE: u = max(0.0, min(1.0, (t - SUN_DRAW[0]) / (SUN_DRAW[1] - SUN_DRAW[0]))); s["pull"] = u * u * (3 - 2 * u)
        if 0.1 < t < TEAR[0] or 0.66 < t < SUN_LOOSE: q = math.sin(t * 150); s["tor"] += 0.7 * q; s["bw"] += 1.0 * q
        return s
    end = 2.45; c = clip(rig, "atk_ssky_2", [(t, s, *(e or ["s"])) for t, s, *e in keys], {"tear": pulse(end, (TEAR[0], TEAR[0] + 0.06)), "sunnock": pulse(end, (0.51, 0.57)), "loose": pulse(end, (SUN_LOOSE, 0.93)), "low": pulse(end, (EMBER_OUT, RELIT + 0.1)), "relit": pulse(end, (RELIT, RELIT + 0.06)), "plant": pulse(end, (0.27, 0.32)), "skidfar": pulse(end, (0.93, 0.99))}, hit=SUN_HIT, tweak=strain, steady=True)
    c["fx"]["ring_d"] = [[0.0, 1.0, "l"], [EMBER_OUT - 0.001, 1.0, "l"], [EMBER_OUT, 0.0, "l"], [RELIT + 0.399, 0.0, "l"], [RELIT + 0.4, 1.0, "l"], [1.98, 1.0, "l"], [1.981, 0.0, "l"], [end, 0.0, "l"]]; return c


def build(rig) -> dict: return {"atk_sshot": shot(rig), "atk_shome_1": home_1(rig), "atk_shome_2": home_2(rig), "atk_ssky_1": sky_1(rig), "atk_ssky_2": sky_2(rig)}


V = "res://assets/sprites/vfx/enemy_sunpiercer/"
META = {"loops": [{"param": "looseup", "sheet": V + "loose", "at": "bow_d", "loop": False, "z": 19}, {"param": "spark", "sheet": V + "quick_nock", "at": "bow_d", "loop": False, "z": 19}, {"param": "sunnock", "sheet": V + "sun_nock", "at": "bow_d", "loop": False, "z": 19}, {"param": "tear", "sheet": V + "sun_tear", "at": "ring_d", "loop": False, "level": True, "z": 19}, {"param": "nock", "sheet": V + "nock", "at": "bow_d", "loop": False, "z": 19}, {"param": "loose", "sheet": V + "loose", "at": "bow_d", "loop": False, "level": True, "z": 19}, {"param": "nock2", "sheet": V + "nock", "at": "bow_d", "loop": False, "z": 19}, {"param": "leapdust", "sheet": V + "heel_skid", "at": "heels", "loop": False, "level": True}, {"param": "skidfar", "sheet": V + "heel_skid", "at": "heels_far", "loop": False, "level": True}, {"param": "plant", "sheet": V + "foot_plant", "at": "backfoot", "loop": False, "level": True}],
        "fx_points": {"muzzle": ["d_bow", [-104.0, -2.0]], "backfoot": ["ground", [176.0, 4.0]], "heels_far": ["ground", [96.0, 4.0]]}}
