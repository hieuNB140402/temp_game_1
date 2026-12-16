"""Combat and skill clips for the Hellfire Samurai rig, authored as poses (rig_pose.py: IK for hands and feet, canvas px, degrees) and turned into
keyframe tracks by rig_pose.anim(). Every clip that hands over to idle / telegraph ends on the rest pose; durations match `windupMs` in data/skills.json.
The hit of a dash-and-strike clip (strike, skill_eruption) lands at t=0 of that clip, so the slash is at the start."""
from rig_pose import anim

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
    # Defeated: recoil, the knees give way, he sinks onto one knee with the katana on the ground, head bowed; the blade cools to steel from the tip back.
    "defeated": anim(0.95, [
        dict(t=0),
        dict(t=0.10, root=(-6, 0), torso=(-14, 4, -14), head=-20, fa=(-30, 0), ba=(40, 10), blade=-12, ease="o"),
        dict(t=0.38, torso=(10, 16, 8), head=6, fa=(10, 4), ba=(22, 8), blade=12, ff=(14, 0), bf=(-14, 0), ease="o"),
        dict(t=0.95, torso=(20, 34, 20), head=(32, 6, 6), fa=(30, 0), ba=(14, 0), blade=28, ff=(30, -2), bf=(-30, 14), bfr=0, ease="o"),
    ], FX["defeated"], "fire"),
}
