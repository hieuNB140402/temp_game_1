"""Kragor's skeleton on the approved 128 image (work/grid/full_clean_128.png; faces left, feet end on row 119, ground = y 120).
PARTS: rig part -> (parent, joint (x, y) in 128 art px: where it turns on its parent, z: higher is drawn on top).
SHEET: which fitted sheet parts (fit.json) give a rig part its shape (the hidden pixels behind the parts in front)."""
PARTS = {
    "pelvis":       ("",            (68.0, 71.0), 12),
    "loincloth":    ("pelvis",      (68.0, 67.0), 11),
    "belly":        ("pelvis",      (67.0, 66.0), 13),
    "torso":        ("belly",       (66.0, 57.0), 14),
    "ridge":        ("torso",       (64.0, 26.0), 1),
    "head":         ("torso",       (55.0, 33.0), 19),
    "jaw":          ("head",        (51.0, 39.0), 18),
    "maw":          ("head",        (51.0, 39.0), 17),
    "arm_back":     ("torso",       (83.0, 33.0), 3),
    "fore_back":    ("arm_back",    (96.0, 45.0), 4),
    "strap_back":   ("fore_back",   (106.0, 59.0), 5),
    "fist_back":    ("fore_back",   (105.0, 64.0), 6),
    "mount_back":   ("fist_back",   (110.0, 70.0), 7),
    "claws_back":   ("mount_back",  (111.0, 74.0), 2),
    "thigh_back":   ("pelvis",      (78.0, 73.0), 10),
    "shin_back":    ("thigh_back",  (90.0, 88.0), 9),
    "foot_back":    ("shin_back",   (96.0, 104.0), 8),
    "thigh_front":  ("pelvis",      (56.0, 72.0), 15),
    "shin_front":   ("thigh_front", (40.0, 89.0), 16),
    "foot_front":   ("shin_front",  (46.0, 103.0), 17),
    "arm_front":    ("torso",       (63.0, 46.0), 20),
    "fore_front":   ("arm_front",   (41.0, 53.0), 21),
    "fist_front":   ("fore_front",  (27.0, 63.0), 22),
    "claws_front":  ("fist_front",  (20.0, 71.0), 23),
}
SHEET = {
    "pelvis": ["pelvis"], "loincloth": ["loincloth"], "belly": ["belly"], "torso": ["torso"],
    "ridge": [f"spine_{i}" for i in range(2, 12)], "head": ["head"], "jaw": ["jaw"],
    "arm_back": ["arm_r"], "fore_back": ["fore_r"], "strap_back": ["strap_r"], "fist_back": ["fist_r"], "mount_back": ["mount_r"], "claws_back": ["claws_r"],
    "thigh_back": ["thigh_r"], "shin_back": ["shin_r"], "foot_back": ["foot_r", "toe_44", "toe_45", "toe_46", "toe_47"],
    "thigh_front": ["thigh_l"], "shin_front": ["shin_l"], "foot_front": ["foot_l", "toe_40", "toe_41", "toe_43"],
    "arm_front": ["arm_l"], "fore_front": ["fore_l"], "fist_front": ["fist_l"], "claws_front": ["claws_l"],
}
GROUND_Y = 120.0      # the feet's last row is 119
ROOT_COL = 73.5       # the feet's centre column: rig x 340 (the battle capture used it)
# parts drawn by hand (no pixels of their own at rest): the maw is the dark mouth behind the jaw, seen when the jaw drops (rows from top to low)
EXTRA = {"maw": {"poly": [(40, 38), (46, 37), (51, 36), (54, 38), (53, 43), (49, 45), (41, 44)], "top": 1, "mid": 6, "low": 8}}
