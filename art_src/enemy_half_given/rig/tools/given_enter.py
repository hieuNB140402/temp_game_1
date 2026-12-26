"""He comes into the fight (1.3 s), his death told backwards. What stands in his place is the cut they made, a scratch in the air: it tears open into the door he was half given to, and he throws himself out of it. It has him by the wound still;
its threads run out taut and haul him back on his heels. He swings the altar's knife back over his head and cuts them. It shuts, and he drops into his crouch. DOOR: how far behind his place it stands, px."""
from given_pose import clip, plus, pulse, span

OPEN, TAUT, CUT, DOWN, D, DOOR = 0.13, 0.36, 0.66, 0.84, 1.3, 118.0
WAY = [[0.0, DOOR, 0], [OPEN, DOOR, 0], [0.22, 44, -22], [0.32, -34, 0], [TAUT, -38, 0], [0.48, -4, 0], [CUT, 3, 0], [DOWN, -10, 0], [0.96, 0, 0]]
F = {"wl": 1, "wr": 1, "kr": -1}
IN = dict(F, hip=(2.0, 10.0, -8), tor=-18, head=22, pl=(4.0, 6.0, -30), sw=-34, pr=(6.0, -12.0, -120), fl=(-4.0, -2.0, 24), fr=(8.0, -2.0, 50), padl=4, padr=-6, hot=2)
OUT = dict(F, hip=(-7.0, 9.0, -16), tor=-26, head=34, pl=(-15.0, -2.0, -46), sw=-40, pr=(13.0, -8.0, -96), fl=(-13.0, 0.0, 0), fr=(14.0, -3.0, 62), padl=-4, padr=8, hot=2)
HELD = dict(F, hip=(5.0, 7.0, 10), tor=16, head=16, pl=(-9.0, 4.0, -38), sw=-40, pr=(12.0, -8.0, -86), fl=(-12.0, -1.0, 18), fr=(12.0, 0.0, 20), padl=14, padr=-12, hot=2)
BACK = dict(F, hip=(5.0, 5.0, 12), tor=16, head=6, pl=(13.0, -45.0, 26), sw=22, pr=(12.0, -2.0, -80), fl=(-12.0, -1.0, 18), fr=(12.0, 0.0, 20), padl=20, padr=-10, hot=2)
SLASH = dict(F, hip=(6.0, 6.0, 14), tor=20, head=-4, pl=(25.0, -44.0, 66), sw=50, pr=(12.0, 4.0, -70), fl=(-12.0, -1.0, 18), fr=(12.0, 0.0, 20), padl=22, padr=-8, hot=2)
LOW = dict(F, hip=(-4.0, 20.0, -16), tor=-34, head=22, pl=(-10.0, 19.0, -46), sw=-42, pr=(5.0, 14.0, -70), fl=(-10.0, 0, 0), fr=(14.0, -1.5, 46), padl=-6, padr=12, hot=2)


def build(r, S) -> dict:
    keys = [(0.0, IN), (OPEN, IN, "l"), (0.29, OUT, "o"), (TAUT, plus(OUT, hip=(-0.6, 1.0, -1), tor=-1, head=2, hot=2), "l"), (0.47, HELD, "s"), (0.54, plus(HELD, tor=2, head=-4, hot=2), "s"), (0.61, BACK, "s"), (CUT, SLASH, "q"), (CUT + 0.04, plus(SLASH, tor=1, pl=(0, 2.0, 4), hot=2), "o"),
            (0.77, plus(BACK, hip=(-6.0, 3.0, -14), tor=-22, head=10, pl=(-8.0, 4.0, -20), sw=-10), "s"), (DOWN, LOW, "q"), (DOWN + 0.07, plus(LOW, hip=(0, 1.6, -1), tor=-3, hot=1), "o"), (1.02, plus(LOW, hip=(0.4, -1.0, 2), tor=4, head=4, hot=1), "s"), (D, dict(S, hot=0), "s")]
    return {"enter": clip(r, keys, D, fx={"gape": span(D, (0.13, CUT + 0.1)), "spray": pulse(CUT, D)}, next="idle")}


META = {"enter": {"hidden": OPEN, "still": ["res://assets/sprites/vfx/enemy_half_given/scratch", 0, 0, 3.1], "path": WAY, "shakes": [[0.05, 5.0, 0.1], [0.32, 8.0, 0.14], [CUT, 11.0, 0.18], [DOWN, 9.0, 0.16]]}}
