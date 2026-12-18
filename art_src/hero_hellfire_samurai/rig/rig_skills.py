"""Combat and skill clips for the Hellfire Samurai rig, authored as poses (rig_pose.py: IK for hands and feet, canvas px, degrees) and turned into
keyframe tracks by rig_pose.anim(). Every clip that hands over to idle / telegraph ends on the rest pose; durations match `windupMs` in data/skills.json.
The hit of a dash-and-strike clip (strike, skill_eruption) lands at t=0 of that clip, so the slash is at the start."""
import math
from rig_pose import anim, TORSO


def _l2w(loc, torso):
    dx, dy, rot = torso
    r = math.radians(rot)
    c, sn = math.cos(r), math.sin(r)
    vx, vy = loc[0] - TORSO[0], loc[1] - TORSO[1]
    return (TORSO[0] + dx + c * vx - sn * vy, TORSO[1] + dy + sn * vx + c * vy)


def _w2l(world, torso):
    dx, dy, rot = torso
    r = math.radians(-rot)
    c, sn = math.cos(r), math.sin(r)
    vx, vy = world[0] - TORSO[0] - dx, world[1] - TORSO[1] - dy
    return (TORSO[0] + c * vx - sn * vy, TORSO[1] + sn * vx + c * vy)


BLADE_LEN = 163.0   # hilt pivot to tip, canvas px (rig.json blade.tip)


def on_blade(torso, fh, bw, frac, off=(0.0, 0.0)):
    """Torso-frame IK target for the free hand's wrist when it rests `frac` (0 hilt .. 1 tip) of the way along the blade held at `fh` (torso frame) at world angle `bw`.
    The back arm is short (84 px), so beyond ~0.3 the IK clamps: the hand then ends as far along the blade as it can reach."""
    hx, hy = _l2w(fh, torso)
    a = math.radians(bw)
    wx = hx + math.cos(a) * (frac * BLADE_LEN - 14.0) + off[0]
    wy = hy + math.sin(a) * (frac * BLADE_LEN - 14.0) + off[1]
    lx, ly = _w2l((wx, wy), torso)
    return (round(lx, 1), round(ly, 1))


FX = {
    "skill_brand": {
        "heat": [
            [
                0,
                0
            ],
            [
                0.4,
                0
            ],
            [
                0.58,
                0.5,
                "l"
            ],
            [
                0.82,
                1.0,
                "o"
            ],
            [
                1.1,
                1.0
            ]
        ],
        "flame": [
            [
                0,
                0
            ],
            [
                0.45,
                0
            ],
            [
                0.7,
                0.6
            ],
            [
                0.85,
                1.0
            ],
            [
                1.0,
                0.8
            ],
            [
                1.1,
                0.5
            ]
        ],
        "sparks": [
            [
                0,
                0
            ],
            [
                0.5,
                0
            ],
            [
                0.72,
                0.6
            ],
            [
                0.9,
                1.0
            ],
            [
                1.1,
                0.3
            ]
        ],
        "trail": [
            [
                0,
                0
            ],
            [
                0.84,
                0
            ],
            [
                0.85,
                1
            ],
            [
                0.97,
                1
            ],
            [
                0.98,
                0
            ]
        ]
    },
    "skill_grudge": {
        "heat": [
            [
                0,
                0
            ],
            [
                0.5,
                0
            ],
            [
                0.78,
                1.0,
                "l"
            ],
            [
                1.067,
                1.0
            ]
        ],
        "flame": [
            [
                0,
                0
            ],
            [
                0.56,
                0
            ],
            [
                0.8,
                1.0
            ],
            [
                1.067,
                0.6
            ]
        ],
        "sparks": [
            [
                0,
                0
            ],
            [
                0.6,
                0
            ],
            [
                0.85,
                0.8
            ],
            [
                1.067,
                0.3
            ]
        ],
        "aura": [
            [
                0,
                0
            ],
            [
                0.3,
                0.25
            ],
            [
                0.55,
                1.0
            ],
            [
                0.95,
                1.0
            ],
            [
                1.067,
                0.2
            ]
        ],
        "trail": [
            [
                0,
                0
            ],
            [
                0.9,
                0
            ],
            [
                0.91,
                1
            ],
            [
                1.0,
                1
            ],
            [
                1.01,
                0
            ]
        ]
    },
    "skill_oath": {
        "heat": [
            [
                0,
                0
            ],
            [
                0.3,
                0
            ],
            [
                0.7,
                1.0,
                "l"
            ],
            [
                1.183,
                1.0
            ]
        ],
        "flame": [
            [
                0,
                0
            ],
            [
                0.5,
                0
            ],
            [
                0.75,
                1.0
            ],
            [
                1.0,
                1.0
            ],
            [
                1.183,
                0.4
            ]
        ],
        "sparks": [
            [
                0,
                0
            ],
            [
                0.6,
                0
            ],
            [
                0.85,
                0.9
            ],
            [
                1.183,
                0.3
            ]
        ],
        "aura": [
            [
                0,
                0
            ],
            [
                0.3,
                0.2
            ],
            [
                0.7,
                1.0
            ],
            [
                1.0,
                1.0
            ],
            [
                1.183,
                0.2
            ]
        ],
        "drip": [
            [
                0,
                0
            ],
            [
                0.17,
                0
            ],
            [
                0.3,
                1.0
            ],
            [
                0.55,
                0.8
            ],
            [
                0.7,
                0
            ]
        ],
        "seal": [
            [
                0,
                0
            ],
            [
                0.3,
                0
            ],
            [
                0.65,
                1.0
            ],
            [
                0.95,
                1.0
            ],
            [
                1.183,
                0.3
            ]
        ]
    },
    "skill_ward": {
        "heat": [
            [
                0,
                0.9
            ],
            [
                1.167,
                1.0
            ]
        ],
        "flame": [
            [
                0,
                0.2
            ],
            [
                0.5,
                0.6
            ],
            [
                0.8,
                1.0
            ],
            [
                1.167,
                0.3
            ]
        ],
        "sparks": [
            [
                0,
                0
            ],
            [
                0.5,
                0.3
            ],
            [
                0.8,
                0.8
            ],
            [
                1.167,
                0.2
            ]
        ],
        "ward": [
            [
                0,
                0
            ],
            [
                0.17,
                0
            ],
            [
                0.4,
                0.45
            ],
            [
                0.7,
                1.0
            ],
            [
                0.95,
                1.0
            ],
            [
                1.167,
                0.35
            ]
        ],
        "aura": [
            [
                0,
                0
            ],
            [
                0.5,
                0.3
            ],
            [
                0.9,
                0.4
            ],
            [
                1.167,
                0.1
            ]
        ]
    },
    "skill_eruption": {
        "heat": [
            [
                0,
                1
            ]
        ],
        "flame": [
            [
                0,
                1.0
            ],
            [
                0.11,
                1.3
            ],
            [
                0.24,
                1.1
            ],
            [
                0.6,
                0.4
            ]
        ],
        "sparks": [
            [
                0,
                0.6
            ],
            [
                0.11,
                1.3
            ],
            [
                0.4,
                0.8
            ],
            [
                0.6,
                0.2
            ]
        ],
        "aura": [
            [
                0,
                0.3
            ],
            [
                0.11,
                0.9
            ],
            [
                0.6,
                0.2
            ]
        ],
        "trail": [
            [
                0,
                0
            ],
            [
                0.05,
                0
            ],
            [
                0.06,
                1.8
            ],
            [
                0.24,
                1.8
            ],
            [
                0.25,
                0
            ]
        ]
    },
    "defeated": {
        "heat": [
            [
                0,
                1
            ],
            [
                0.3,
                0.9
            ],
            [
                0.95,
                0.0,
                "l"
            ]
        ],
        "flame": [
            [
                0,
                0.5
            ],
            [
                0.3,
                0.3
            ],
            [
                0.55,
                0
            ]
        ],
        "sparks": [
            [
                0,
                0.6
            ],
            [
                0.2,
                0.4
            ],
            [
                0.5,
                0
            ]
        ],
        "aura": [
            [
                0,
                0.2
            ],
            [
                0.4,
                0
            ]
        ]
    }
}

TEL = dict(torso=(-6, 2, -7), head=-6, fh=(262, 244), bw=-118, bh=(238, 262), ff=(4, 0), bf=(-4, 0))   # katana raised behind the head, both hands up

ANIMS = {
    "telegraph": anim(0.40, [
        dict(t=0),
        dict(t=0.2, torso=(-3, 1, -3), fh=(292, 292), bw=-72, bh=(196, 336), ease="o"),
        dict(t=0.4, ease="o", **TEL),
    ]),
    "strike": anim(0.52, [
        dict(t=0, **TEL),
        dict(t=0.07, torso=(28, 8, 14), head=8, fh=(322, 336), bw=-10, bh=(250, 330), ff=(16, 0), bf=(-12, 0), ease="o"),
        dict(t=0.16, torso=(26, 8, 12), head=6, fh=(320, 340), bw=-8, bh=(248, 332), ff=(16, 0), bf=(-12, 0)),
        dict(t=0.52),
    ]),
    "parry_dodge": anim(0.40, [
        dict(t=0),
        dict(t=0.08, torso=(-8, 5, -9), head=-6, fh=(290, 286), bw=-86, bh=(246, 316), ff=(2, 0), bf=(-4, 0), ease="o"),
        dict(t=0.2, torso=(-8, 5, -8), head=-6, fh=(290, 286), bw=-84, bh=(246, 316), ff=(2, 0), bf=(-4, 0)),
        dict(t=0.4),
    ]),
    "hurt": anim(0.42, [
        dict(t=0),
        dict(t=0.05, root=(-4, 0), torso=(-10, 3, -10), head=-16, fa=(-22, 4), ba=(40, 12), blade=-10, ease="o"),
        dict(t=0.14, torso=(-6, 1, -6), head=-8, fa=(-12, 2), ba=(22, 8)),
        dict(t=0.42),
    ]),
    # Parry (video: Sekiro deflect): he scoops the katana up into an upright block in front of the chest (t=0.085 = contact, ClashFx freezes the frame: blades crossed, sparks),
    # the stroke carries on upward in slow motion and throws the enemy's weapon aside, and he ends with the katana raised OVER HIS HEAD (the telegraph pose), where he holds
    # and the blade starts to burn: the counter chops from there. Hard cut in (blend 0). No `heat` track: the katana keeps its look.
    "parry": anim(0.62, [
        dict(t=0),
        dict(t=0.035, torso=(-2, 4, -3), head=-3, fh=(292, 346), bw=-6, bh=(256, 346), ff=(4, 0), bf=(-4, 0), ease="o"),
        dict(t=0.085, torso=(10, 3, 5), head=-4, fh=(304, 322), bw=-64, bh=(268, 326), ff=(10, 0), bf=(-8, 0), ease="l"),
        dict(t=0.17, torso=(2, 2, -3), head=-6, fh=(284, 270), bw=-102, bh=(250, 284), ff=(6, 0), bf=(-5, 0), ease="o"),
        dict(t=0.25, ease="o", **TEL),
        dict(t=0.62, ease="s", **TEL),
    ], {
        "sparks": [[0, 0], [0.08, 0], [0.09, 2.0], [0.22, 0.7], [0.45, 0]],
        "trail": [[0, 0], [0.01, 1.2], [0.24, 1.2], [0.25, 0]],
        "flame": [[0, 0], [0.12, 0], [0.3, 0.9], [0.62, 1.2]],
    }, "spark", blend=0.0),
    # Counter: starts on the raised katana of the parry. He holds, coils (blade back, spine arched, rear heel up), then ONE huge overhead chop: the blade travels ~200 degrees in
    # 70 ms while the body drops into a lunge; impact at 0.26 s (BattleFSM COUNTER_IMPACT_MS), then the weight settles on the front foot and he recovers.
    "counter": anim(0.78, [
        dict(t=0, **TEL),
        dict(t=0.10, ease="s", **TEL),
        dict(t=0.19, torso=(-16, 12, -16), head=-16, fh=(244, 240), bw=-150, bh=(224, 264), ff=(-3, 0), bf=(-6, 0), bfr=-14, ease="o"),
        dict(t=0.225, root=(16, 0), torso=(14, 12, 0), head=0, fh=(300, 270), bw=-72, bh=(252, 286), ff=(34, -4), bf=(-2, 0), bfr=10, ease="i"),
        dict(t=0.26, root=(36, 0), torso=(32, 28, 10), head=8, fh=(330, 330), bw=4, bh=(264, 324), ff=(62, 0), bf=(0, 0), bfr=35, ease="l"),
        dict(t=0.30, root=(42, 0), torso=(38, 32, 15), head=12, fh=(340, 372), bw=52, bh=(270, 356), ff=(66, 0), bf=(2, 0), bfr=38, ease="o"),
        dict(t=0.50, root=(40, 0), torso=(36, 30, 13), head=10, fh=(338, 368), bw=48, bh=(268, 352), ff=(64, 0), bf=(2, 0), bfr=36),
        dict(t=0.78),
    ], {
        "flame": [[0, 1.2], [0.19, 1.6], [0.26, 2.2], [0.5, 1.0], [0.78, 0.2]],
        "sparks": [[0, 0.6], [0.19, 1.0], [0.26, 2.4], [0.5, 0.5], [0.78, 0]],
        "trail": [[0, 0], [0.2, 0], [0.205, 3.2], [0.30, 3.2], [0.32, 0]],
    }, "fire"),
    # Cinder Brand: lunge with the katana level at the chest, the off-hand wipes along the blade and the fire follows it, flourish up.
    "skill_brand": anim(1.10, [
        dict(t=0),
        dict(t=0.2, torso=(-6, 4, -3), fa=(6, 0), blade=10, ease="o"),
        dict(t=0.42, torso=(24, 8, 6), head=3, fh=(254, 326), bw=-2, bh=(232, 332), ff=(12, 0), bf=(-8, 0), ease="o"),
        dict(t=0.58, torso=(24, 8, 6), head=3, fh=(254, 326), bw=-2, bh=(262, 326), ff=(12, 0), bf=(-8, 0)),
        dict(t=0.80, torso=(24, 8, 6), head=2, fh=(254, 326), bw=-2, bh=(280, 322), ff=(12, 0), bf=(-8, 0)),
        dict(t=0.90, torso=(20, 8, 5), head=2, fh=(256, 326), bw=-6, bh=(254, 298), ff=(12, 0), bf=(-8, 0), ease="o"),
        dict(t=0.97, torso=(14, 6, 2), fh=(272, 288), bw=-62, bh=(236, 300), ff=(6, 0), bf=(-4, 0), ease="o"),
        dict(t=1.10),
    ], FX["skill_brand"], "fire"),
    # Grudge Slash: takes the blow, drops into a crouch, the katana drinks the grudge (crimson), rises with a surge.
    "skill_grudge": anim(1.067, [
        dict(t=0),
        dict(t=0.17),
        dict(t=0.30, torso=(-10, 4, -9), head=-14, fa=(-18, 0), ba=(34, 10), blade=-10, ease="o"),
        dict(t=0.50, torso=(-2, 20, 12), head=10, fh=(310, 376), bw=38, bh=(262, 352), ff=(22, 0), bf=(-18, 0), ease="o"),
        dict(t=0.78, torso=(-2, 20, 12), head=10, fh=(310, 376), bw=38, bh=(262, 352), ff=(22, 0), bf=(-18, 0)),
        dict(t=0.92, torso=(-8, 2, -8), head=-6, fh=(262, 244), bw=-118, bh=(238, 262), ff=(6, 0), bf=(-6, 0), ease="o"),
        dict(t=1.067),
    ], FX["skill_grudge"], "blood", carry="blood"),
    # Blood Oath: katana upright, blood runs from the hand and soaks the blade, a blood seal opens at his feet, the blade is raised blazing.
    "skill_oath": anim(1.183, [
        dict(t=0),
        dict(t=0.2, torso=(-3, 0, -3), fh=(292, 300), bw=-60, ease="o"),
        dict(t=0.45, torso=(-4, 2, -4), fh=(270, 290), bw=-88, bh=(246, 318), ff=(6, 0), bf=(-6, 0), ease="o"),
        dict(t=0.72, torso=(-8, 2, -9), head=-12, fh=(262, 244), bw=-118, bh=(238, 262), ff=(6, 0), bf=(-6, 0), ease="o"),
        dict(t=0.95, torso=(-8, 2, -9), head=-12, fh=(262, 244), bw=-118, bh=(238, 262), ff=(6, 0), bf=(-6, 0)),
        dict(t=1.183),
    ], FX["skill_oath"], "blood"),
    # Burning Ward: plants his feet wide, katana upright in guard, a cage of hellfire rises around him.
    "skill_ward": anim(1.167, [
        dict(t=0),
        dict(t=0.25, torso=(-2, 6, 0), fh=(286, 306), bw=-60, bh=(236, 330), ff=(8, 0), bf=(-8, 0), ease="o"),
        dict(t=0.5, torso=(0, 12, -2), head=-3, fh=(272, 296), bw=-88, bh=(250, 320), ff=(16, 0), bf=(-16, 0), ease="o"),
        dict(t=0.95, torso=(0, 12, -2), head=-3, fh=(272, 296), bw=-88, bh=(250, 320), ff=(16, 0), bf=(-16, 0)),
        dict(t=1.167),
    ], FX["skill_ward"], "fire"),
    # Hellfire Eruption: from the raised telegraph pose, a huge downward slash with a fat flame trail, deep lunge, recover.
    "skill_eruption": anim(0.60, [
        dict(t=0, **TEL),
        dict(t=0.04, torso=(-10, 3, -10), head=-9, fh=(256, 232), bw=-128, bh=(232, 252), ff=(4, 0), bf=(-4, 0), ease="o"),
        dict(t=0.11, torso=(34, 10, 15), head=8, fh=(326, 340), bw=8, bh=(252, 332), ff=(20, 0), bf=(-14, 0), ease="o"),
        dict(t=0.24, torso=(30, 18, 18), head=8, fh=(330, 356), bw=16, bh=(252, 340), ff=(28, 0), bf=(-20, 0)),
        dict(t=0.60),
    ], FX["skill_eruption"], "fire"),
    # ---- Vô Vỏ Chi Kiếm clips (the 12 skills; each is authored as pose keys) ----
    # Xích Hỏa Liên Trảm: three slashes in a row from the raised katana: an overhead chop (hit 1, t=0.10), a rising backhand (hit 2, t=0.23) and a lunging sweep (hit 3, t=0.37).
    "skill_chain": anim(0.66, [
        dict(t=0, **TEL),
        dict(t=0.03, torso=(-12, 6, -12), head=-12, fh=(254, 240), bw=-132, bh=(232, 258), ff=(-6, 0), bf=(-4, 0), ease="o"),
        dict(t=0.07, torso=(30, 12, 16), head=8, fh=(326, 340), bw=22, bh=(258, 330), ff=(20, 0), bf=(-14, 0), ease="i"),
        dict(t=0.12, torso=(18, 6, 4), head=2, fh=(300, 300), bw=-34, bh=(262, 312), ff=(14, 0), bf=(-10, 0), ease="o"),
        dict(t=0.17, torso=(24, 8, 8), head=4, fh=(318, 288), bw=-76, bh=(268, 296), ff=(16, 0), bf=(-12, 0), ease="i"),
        dict(t=0.23, torso=(10, 4, -4), head=-2, fh=(286, 314), bw=-14, bh=(250, 324), ff=(10, 0), bf=(-8, 0), ease="o"),
        dict(t=0.29, torso=(44, 16, 18), head=10, fh=(340, 334), bw=6, bh=(274, 338), ff=(32, 0), bf=(-24, 0), ease="i"),
        dict(t=0.44, torso=(40, 14, 16), head=8, fh=(338, 336), bw=10, bh=(272, 336), ff=(30, 0), bf=(-22, 0)),
        dict(t=0.66),
    ], {
        "trail": [[0, 0], [0.04, 0], [0.06, 2.4], [0.11, 2.4], [0.12, 0], [0.14, 0], [0.16, 2.4], [0.22, 2.4], [0.23, 0], [0.26, 0], [0.28, 3.0], [0.37, 3.0], [0.42, 0]],
        "flame": [[0, 0.5], [0.4, 1.2], [0.66, 0.2]],
        "sparks": [[0, 0], [0.05, 0], [0.07, 1.6], [0.12, 0], [0.15, 0], [0.17, 1.6], [0.22, 0], [0.27, 0], [0.29, 2.2], [0.42, 0]],
    }, "fire"),
    # Địa Ngục Xung Kích: crouches with the katana drawn low behind him (iaido), then bursts through the enemy in a level draw cut; UnitActor / SkillMotion move him past the enemy.
    "skill_rush": anim(0.70, [
        dict(t=0),
        dict(t=0.10, torso=(-16, 14, -14), head=-12, fh=(250, 340), bw=160, bh=(222, 352), ff=(-4, 0), bf=(-8, 0), ease="o"),
        dict(t=0.14, torso=(-18, 16, -16), head=-14, fh=(246, 346), bw=164, bh=(218, 356), ff=(-4, 0), bf=(-10, 0)),
        dict(t=0.24, torso=(40, 26, 22), head=12, fh=(346, 356), bw=6, bh=(288, 364), ff=(44, 0), bf=(-6, 0), bfr=30, ease="i"),
        dict(t=0.36, torso=(44, 28, 24), head=14, fh=(350, 360), bw=12, bh=(292, 368), ff=(46, 0), bf=(-4, 0), bfr=34),
        dict(t=0.52, torso=(14, 10, 8), head=2, fh=(300, 330), bw=-30, bh=(262, 336), ff=(10, 0), bf=(-6, 0), ease="o"),
        dict(t=0.70),
    ], {
        "trail": [[0, 0], [0.18, 0], [0.20, 3.4], [0.38, 3.4], [0.40, 0]],
        "flame": [[0, 0.4], [0.2, 1.4], [0.45, 1.0], [0.7, 0.2]],
        "sparks": [[0, 0], [0.2, 0], [0.22, 2.4], [0.4, 0.6], [0.55, 0]],
    }, "fire"),
    # Thế Thủ Luyện Ngục, after the reference video: the sword hand twirls the katana over and lays it level across the chest with the TIP turned back toward the free hand (edge up),
    # the free hand rises from below to the middle of the blade, lays its fingers over it and drags toward the tip while the cold fire runs ahead of it, then lifts off the tip and flicks out.
    "skill_guard": anim(1.5, [
        dict(t=0),
        dict(t=0.10, torso=(-2, 4, -2), fh=(292, 296), bw=-88),
        dict(t=0.11, torso=(-2, 4, -2), fh=(292, 296), bw=-88, flip=True),
        dict(t=0.26, torso=(6, 6, 4), head=2, fh=(300, 334), bw=-172, flip=True, bh=on_blade((6, 6, 4), (300, 334), -172, 0.6, (0, 30)), ease="o"),
        dict(t=0.36, torso=(6, 6, 4), head=2, fh=(300, 334), bw=-172, flip=True, bh=on_blade((6, 6, 4), (300, 334), -172, 0.56), ease="o"),
        dict(t=0.52, torso=(6, 6, 4), head=2, fh=(300, 334), bw=-175, flip=True, bh=on_blade((6, 6, 4), (300, 334), -175, 0.68)),
        dict(t=0.72, torso=(6, 6, 4), head=2, fh=(300, 334), bw=-178, flip=True, bh=on_blade((6, 6, 4), (300, 334), -178, 0.82)),
        dict(t=0.92, torso=(6, 6, 4), head=1, fh=(300, 334), bw=-180, flip=True, bh=on_blade((6, 6, 4), (300, 334), -180, 0.97)),
        dict(t=1.02, torso=(6, 6, 4), head=1, fh=(300, 334), bw=-180, flip=True, bh=on_blade((6, 6, 4), (300, 334), -180, 1.04)),
        dict(t=1.10, torso=(6, 6, 4), head=1, fh=(300, 334), bw=-180, flip=True, bh=on_blade((6, 6, 4), (300, 334), -180, 1.0, (-22, -52)), ease="o"),
        dict(t=1.22, torso=(6, 6, 4), head=1, fh=(300, 334), bw=-180, flip=True, bh=on_blade((6, 6, 4), (300, 334), -180, 0.85, (-8, 34)), ease="o"),
        dict(t=1.32, torso=(4, 6, 2), fh=(300, 334), bw=-178, flip=True, ease="o"),
        dict(t=1.40, torso=(0, 4, 0), fh=(292, 300), bw=-100, flip=True, ease="o"),
        dict(t=1.41, torso=(0, 4, 0), fh=(292, 300), bw=-100),
        dict(t=1.5),
    ], {
        "heat": [[0, 0], [0.34, 0], [0.44, 0.5, "o"], [0.5, 0.58, "l"], [0.7, 0.8, "l"], [0.9, 0.95, "l"], [1.02, 1.0, "o"], [1.5, 1.0]],
        "flame": [[0, 0], [0.36, 0], [0.7, 0.25], [1.0, 0.5], [1.16, 0.4], [1.5, 0.1]],
    }, "purgatory", z={"fore_back": 12}),
    # U Minh Bộ: he drops low with the katana tucked (the vanish), reappears behind the enemy (UnitActor / SkillMotion place and flip him) and stabs level.
    "skill_step": anim(0.80, [
        dict(t=0),
        dict(t=0.10, torso=(-14, 16, -12), head=-10, fh=(256, 346), bw=-70, bh=(230, 350), ff=(0, 0), bf=(-6, 0), ease="o"),
        dict(t=0.24, torso=(-14, 16, -12), head=-10, fh=(256, 346), bw=-70, bh=(230, 350), ff=(0, 0), bf=(-6, 0)),
        dict(t=0.26, torso=(38, 22, 20), head=12, fh=(344, 336), bw=2, bh=(284, 344), ff=(40, 0), bf=(-4, 0), bfr=30, ease="l"),
        dict(t=0.52, torso=(40, 22, 20), head=12, fh=(346, 338), bw=4, bh=(286, 346), ff=(40, 0), bf=(-4, 0), bfr=30),
        dict(t=0.70, torso=(14, 8, 6), head=2, fh=(300, 320), bw=-30, bh=(262, 330), ff=(10, 0), bf=(-6, 0), ease="o"),
        dict(t=0.80),
    ], {
        "trail": [[0, 0], [0.25, 0], [0.27, 3.0], [0.40, 3.0], [0.44, 0]],
        "flame": [[0, 0.2], [0.26, 1.8], [0.55, 1.0], [0.8, 0.2]],
        "sparks": [[0, 0], [0.25, 0], [0.27, 2.6], [0.5, 0.4], [0.8, 0]],
    }, "fire"),
    # Huyết Hỏa Đao Khí: he stays where he is; the katana is drawn right back behind him (torso wound up, a held beat), then one very fast level sweep with a stamp forward throws the blade-wave; the blade carries on up past level.
    "skill_wave": anim(0.70, [
        dict(t=0),
        dict(t=0.06, torso=(-20, 10, -18), head=-14, fh=(246, 356), bw=178, bh=(224, 362), ff=(-6, 0), bf=(-10, 0), ease="o"),
        dict(t=0.14, torso=(-22, 10, -20), head=-16, fh=(242, 358), bw=180, bh=(220, 364), ff=(-6, 0), bf=(-10, 0)),
        dict(t=0.20, torso=(40, 16, 22), head=10, fh=(344, 336), bw=-2, bh=(280, 332), ff=(36, 0), bf=(-20, 0), ease="i"),
        dict(t=0.26, torso=(38, 14, 20), head=8, fh=(346, 326), bw=-16, bh=(280, 326), ff=(36, 0), bf=(-20, 0), ease="o"),
        dict(t=0.40, torso=(36, 14, 18), head=6, fh=(344, 328), bw=-10, bh=(278, 328), ff=(36, 0), bf=(-20, 0)),
        dict(t=0.56, torso=(12, 6, 6), head=0, fh=(304, 330), bw=-28, bh=(262, 332), ff=(8, 0), bf=(-6, 0), ease="o"),
        dict(t=0.70),
    ], {
        "trail": [[0, 0], [0.12, 0], [0.14, 3.6], [0.26, 3.6], [0.30, 0]],
        "flame": [[0, 0.2], [0.2, 1.4], [0.5, 0.9], [0.7, 0.2]],
        "sparks": [[0, 0], [0.14, 0], [0.16, 2.0], [0.28, 0.3], [0.4, 0]],
    }, "fire"),
    # Thiên Hỏa Phần Thành: the katana goes up in both hands with the whole body arched back (held a beat), swings over and is driven point-down into the ground in front of him (0.31 s) with his weight behind it; he stays bowed over it, shaking, while the pillars rise.
    "skill_pyre": anim(0.85, [
        dict(t=0),
        dict(t=0.14, torso=(-12, 2, -14), head=-14, fh=(268, 228), bw=-98, bh=(248, 238), ff=(2, 0), bf=(-4, 0), ease="o"),
        dict(t=0.25, torso=(-14, 2, -16), head=-16, fh=(266, 222), bw=-94, bh=(246, 234), ff=(2, 0), bf=(-4, 0)),
        dict(t=0.31, torso=(30, 18, 22), head=14, fh=(332, 286), bw=88, ff=(22, 0), bf=(-14, 0), ease="i"),
        dict(t=0.38, torso=(30, 20, 22), head=16, fh=(332, 288), bw=88, ff=(22, 0), bf=(-14, 0), ease="s"),
        dict(t=0.46, torso=(32, 18, 20), head=14, fh=(334, 284), bw=88, ff=(22, 0), bf=(-14, 0)),
        dict(t=0.54, torso=(30, 20, 22), head=16, fh=(332, 288), bw=88, ff=(22, 0), bf=(-14, 0)),
        dict(t=0.66, torso=(30, 18, 22), head=14, fh=(332, 286), bw=88, ff=(22, 0), bf=(-14, 0)),
        dict(t=0.85),
    ], {
        "flame": [[0, 0.2], [0.25, 0.8], [0.31, 1.6], [0.66, 1.2], [0.85, 0.2]],
        "sparks": [[0, 0], [0.3, 0], [0.32, 2.4], [0.5, 0.8], [0.7, 0]],
    }, "fire"),
    # Tàn Tro Hấp Thụ: the free hand reaches far out toward the enemy (palm out, body leaning in), closes and is torn back to the chest while he arches and breathes the fire in, the katana hanging low behind.
    "skill_absorb": anim(0.85, [
        dict(t=0),
        dict(t=0.14, torso=(22, 6, 14), head=6, fh=(290, 356), bw=42, bh=(250, 288), ff=(12, 0), bf=(-8, 0), ease="o"),
        dict(t=0.30, torso=(24, 6, 16), head=7, fh=(290, 358), bw=44, bh=(252, 284), ff=(12, 0), bf=(-8, 0)),
        dict(t=0.46, torso=(2, 6, -2), head=-2, fh=(286, 358), bw=44, bh=(204, 320), ff=(2, 0), bf=(-4, 0), ease="s"),
        dict(t=0.58, torso=(-10, 6, -14), head=-20, fh=(284, 356), bw=44, bh=(196, 326), ff=(0, 0), bf=(-4, 0), ease="o"),
        dict(t=0.72, torso=(-10, 6, -14), head=-20, fh=(284, 356), bw=44, bh=(196, 326), ff=(0, 0), bf=(-4, 0)),
        dict(t=0.85),
    ], {
        "flame": [[0, 0.1], [0.3, 0.4], [0.6, 0.9], [0.85, 0.1]],
    }, "fire", z={"fore_back": 12}),
    # Nghịch Lân Phản Trảm: he sinks very low with the katana drawn down behind him, then cuts UP against the grain in one violent rising diagonal and flings the blade back over his shoulder.
    "skill_riposte": anim(0.70, [
        dict(t=0),
        dict(t=0.10, torso=(10, 26, 12), head=6, fh=(256, 372), bw=138, bh=(230, 378), ff=(16, 0), bf=(-10, 0), bfr=14, ease="o"),
        dict(t=0.22, torso=(16, 28, 14), head=8, fh=(258, 374), bw=142, bh=(232, 380), ff=(20, 0), bf=(-12, 0), bfr=18),
        dict(t=0.30, torso=(32, 18, 18), head=8, fh=(324, 322), bw=-14, bh=(266, 330), ff=(28, 0), bf=(-16, 0), ease="i"),
        dict(t=0.37, torso=(36, 14, 20), head=12, fh=(312, 258), bw=-82, bh=(266, 276), ff=(30, 0), bf=(-18, 0), ease="o"),
        dict(t=0.44, torso=(30, 12, 14), head=10, fh=(296, 252), bw=-112, bh=(258, 270), ff=(28, 0), bf=(-18, 0), ease="o"),
        dict(t=0.56, torso=(30, 12, 14), head=10, fh=(296, 252), bw=-112, bh=(258, 270), ff=(28, 0), bf=(-18, 0)),
        dict(t=0.70),
    ], {
        "trail": [[0, 0], [0.24, 0], [0.27, 4.0], [0.42, 4.0], [0.46, 0]],
        "flame": [[0, 0.3], [0.3, 1.8], [0.6, 1.0], [0.7, 0.2]],
        "sparks": [[0, 0], [0.26, 0], [0.28, 3.0], [0.45, 0.6], [0.6, 0]],
    }, "fire"),
    # Bất Diệt Hỏa Thân: the katana goes up, comes down planted in front of him, and he throws both arms wide, arches back and roars while the fire takes his body; then the blade is pulled out (self-only: the clip is the whole action).
    "skill_body": anim(1.10, [
        dict(t=0),
        dict(t=0.16, torso=(-8, 2, -10), head=-10, fh=(280, 252), bw=-98, bh=(250, 262), ff=(2, 0), bf=(-4, 0), ease="o"),
        dict(t=0.32, torso=(18, 12, 12), head=4, fh=(322, 290), bw=88, ff=(10, 0), bf=(-8, 0), ease="i"),
        dict(t=0.52, torso=(-10, 8, -20), head=-30, fh=(322, 290), bw=88, bh=(176, 262), ff=(10, 0), bf=(-8, 0), ease="o"),
        dict(t=0.88, torso=(-10, 8, -20), head=-30, fh=(322, 290), bw=88, bh=(176, 262), ff=(10, 0), bf=(-8, 0)),
        dict(t=1.00, torso=(8, 4, 4), head=0, fh=(300, 330), bw=-30, ff=(4, 0), bf=(-4, 0), ease="o"),
        dict(t=1.10),
    ], {
        "flame": [[0, 0.2], [0.32, 0.8], [0.52, 1.8], [0.88, 1.3], [1.1, 0.3]],
        "sparks": [[0, 0], [0.5, 0], [0.54, 2.4], [0.9, 0.7], [1.1, 0]],
    }, "fire"),
    # Hỏa Ngục Dấu Ấn: the free hand comes up before his chest in a sealing sign while the katana hangs forward-low (a held beat), then a lunging level thrust straight at the enemy sends the brand; held, then recovered.
    "skill_mark": anim(0.85, [
        dict(t=0),
        dict(t=0.10, torso=(8, 4, 4), head=2, fh=(292, 346), bw=22, bh=(250, 300), ff=(8, 0), bf=(-6, 0), ease="o"),
        dict(t=0.24, torso=(8, 4, 4), head=2, fh=(292, 346), bw=22, bh=(252, 298), ff=(8, 0), bf=(-6, 0)),
        dict(t=0.30, torso=(30, 10, 16), head=4, fh=(350, 320), bw=-4, bh=(212, 300), ff=(26, 0), bf=(-14, 0), ease="i"),
        dict(t=0.52, torso=(30, 10, 16), head=4, fh=(352, 320), bw=-4, bh=(212, 300), ff=(26, 0), bf=(-14, 0)),
        dict(t=0.68, torso=(8, 4, 4), head=0, fh=(306, 330), bw=-24, bh=(256, 334), ff=(6, 0), bf=(-4, 0), ease="o"),
        dict(t=0.85),
    ], {
        "flame": [[0, 0.2], [0.24, 0.6], [0.3, 1.4], [0.52, 1.0], [0.85, 0.2]],
        "sparks": [[0, 0], [0.28, 0], [0.3, 2.0], [0.46, 0.4], [0.6, 0]],
    }, "fire", z={"fore_back": 12}),
    # Đoạn Hồn Trảm: he stands tall and utterly still with the katana upright before his face (a long held beat), then crosses the enemy in one extreme level cut and flicks the blade clean (chiburi); SkillMotion carries him through.
    "skill_sever": anim(0.92, [
        dict(t=0),
        dict(t=0.10, torso=(2, 2, 0), head=0, fh=(292, 258), bw=-90, bh=(262, 266), ff=(2, 0), bf=(-2, 0), ease="o"),
        dict(t=0.22, torso=(2, 2, 0), head=0, fh=(292, 258), bw=-90, bh=(262, 266), ff=(2, 0), bf=(-2, 0)),
        dict(t=0.27, torso=(50, 26, 26), head=14, fh=(354, 352), bw=2, bh=(296, 354), ff=(44, 0), bf=(-6, 0), bfr=30, ease="i"),
        dict(t=0.44, torso=(52, 28, 28), head=16, fh=(356, 354), bw=4, bh=(298, 356), ff=(46, 0), bf=(-4, 0), bfr=32),
        dict(t=0.56, torso=(40, 20, 20), head=8, fh=(350, 342), bw=48, bh=(290, 346), ff=(36, 0), bf=(-4, 0), bfr=22, ease="o"),
        dict(t=0.68, torso=(30, 14, 12), head=16, fh=(344, 340), bw=98, bh=(284, 344), ff=(30, 0), bf=(-4, 0), bfr=14, ease="o"),
        dict(t=0.80, torso=(30, 14, 12), head=16, fh=(344, 340), bw=98, bh=(284, 344), ff=(30, 0), bf=(-4, 0), bfr=14),
        dict(t=0.92),
    ], {
        "trail": [[0, 0], [0.22, 0], [0.25, 4.2], [0.40, 4.2], [0.44, 0]],
        "flame": [[0, 0.1], [0.26, 1.2], [0.5, 0.7], [0.8, 0.1]],
        "sparks": [[0, 0], [0.25, 0], [0.27, 2.0], [0.45, 0.4], [0.55, 0]],
    }, "fire"),
    # Khai Mở: A Tu La Giới: he crouches deep, leaps high with the katana inverted above him in both hands (a hang beat), and slams it into the ground (0.34 s), kneeling over it with his head bowed: the realm opens.
    "skill_realm": anim(0.85, [
        dict(t=0),
        dict(t=0.10, torso=(-12, 22, -10), head=-10, fh=(260, 344), bw=-112, bh=(238, 334), ff=(0, 0), bf=(-6, 0), ease="o"),
        dict(t=0.19, root=(0, -64), torso=(-8, -6, -10), head=-14, fh=(268, 220), bw=-96, bh=(248, 232), ff=(0, -64), bf=(-6, -58), ease="o"),
        dict(t=0.26, root=(0, -66), torso=(-8, -6, -12), head=-16, fh=(268, 216), bw=-94, bh=(248, 228), ff=(0, -66), bf=(-6, -60)),
        dict(t=0.31, root=(0, -26), torso=(12, 2, 8), head=-2, fh=(326, 262), bw=60, ff=(8, -26), bf=(-8, -22), ease="i"),
        dict(t=0.34, torso=(30, 20, 24), head=14, fh=(334, 286), bw=88, ff=(20, 0), bf=(-14, 0), ease="i"),
        dict(t=0.70, torso=(30, 20, 24), head=16, fh=(334, 286), bw=88, ff=(20, 0), bf=(-14, 0)),
        dict(t=0.85),
    ], {
        "flame": [[0, 0.2], [0.2, 1.0], [0.34, 1.8], [0.7, 1.3], [0.85, 0.3]],
        "sparks": [[0, 0], [0.32, 0], [0.35, 3.0], [0.6, 0.8], [0.8, 0]],
    }, "fire"),
    # Diêm La Trảm (EXECUTE, a staggered enemy): a deep crouch with the katana drawn back over the shoulder, a leap high and forward (a hang beat at the top, the blade
    # far behind the head), then one falling chop that carries the whole body down into a lunge: impact at 0.34 s (BattleFSM PLAYER_IMPACT_MS), held on the floor, recover.
    "skill_execute": anim(0.85, [
        dict(t=0),
        dict(t=0.07, torso=(-12, 22, -10), head=-8, fh=(246, 300), bw=-140, bh=(232, 312), ff=(0, 0), bf=(-6, 0), bfr=-10, ease="o"),
        dict(t=0.17, root=(20, -76), torso=(-8, -6, -18), head=-16, fh=(250, 214), bw=-160, bh=(236, 236), ff=(26, -70), bf=(10, -60), ease="o"),
        dict(t=0.27, root=(28, -80), torso=(-10, -6, -20), head=-18, fh=(248, 210), bw=-164, bh=(234, 232), ff=(34, -74), bf=(18, -64)),
        dict(t=0.31, root=(40, -30), torso=(14, 8, 0), head=0, fh=(300, 270), bw=-72, bh=(252, 286), ff=(58, -26), bf=(28, -22), ease="i"),
        dict(t=0.34, root=(48, 0), torso=(36, 32, 14), head=12, fh=(338, 366), bw=56, bh=(268, 352), ff=(74, 0), bf=(12, 0), bfr=38, ease="l"),
        dict(t=0.38, root=(50, 0), torso=(40, 34, 17), head=14, fh=(342, 374), bw=62, bh=(272, 358), ff=(76, 0), bf=(14, 0), bfr=40, ease="o"),
        dict(t=0.64, root=(50, 0), torso=(40, 34, 17), head=16, fh=(342, 374), bw=62, bh=(272, 358), ff=(76, 0), bf=(14, 0), bfr=40),
        dict(t=0.85),
    ], {
        "flame": [[0, 0.6], [0.17, 1.6], [0.30, 2.4], [0.40, 1.6], [0.64, 0.8], [0.85, 0.2]],
        "sparks": [[0, 0.2], [0.17, 1.0], [0.33, 0.6], [0.34, 3.0], [0.5, 0.8], [0.7, 0]],
        "trail": [[0, 0], [0.28, 0], [0.29, 3.6], [0.36, 3.6], [0.38, 0]],
    }, "blood"),
    # Defeated: recoil, the knees give way, he sinks onto one knee with the katana on the ground, head bowed; the blade cools to steel from the tip back.
    "defeated": anim(0.95, [
        dict(t=0),
        dict(t=0.10, root=(-6, 0), torso=(-14, 4, -14), head=-20, fa=(-30, 0), ba=(40, 10), blade=-12, ease="o"),
        dict(t=0.38, torso=(10, 16, 8), head=6, fa=(10, 4), ba=(22, 8), blade=12, ff=(14, 0), bf=(-14, 0), ease="o"),
        dict(t=0.95, torso=(20, 34, 20), head=(32, 6, 6), fa=(30, 0), ba=(14, 0), blade=28, ff=(30, -2), bf=(-30, 14), bfr=0, ease="o"),
    ], FX["defeated"], "fire"),
}
