"""Aldric Veyr's clips for rig.json, made from the kit's own animations (source/godot/aldric_veyr_rig.json "animations": per bone
"position_offset" [dx, dy] art px and "rotation_deg" keyed frame by frame, a channel with no key at a frame is at rest there; the shield's
"attachment" and the left arm's "z_index" per frame) on the game's time line for a hero:

  idle          the kit's idle x1.67 (2.0 s loop, the samurai's length)
  telegraph     the kit's attack: the sword drawn back, swung over the head and down into the cut by 0.33 s (the dash is 0.34 s and the
                FSM's impact lands as it ends)
  strike        from the cut: the follow-through and the step back (0.58 s), a hard cut from the telegraph's last pose
  hurt          the kit's hit, twice as fast (0.46 s)
  parry_dodge   the kit's dodge in 0.5 s, its slide back cut to a third (the samurai's dodge goes back about 48 rig px)
  parry         the kit's parry from the shield coming round: the flat face square to the blow by 0.08 s, then the shove back (0.62 s)
  counter       from the parry's shield to the raised sword in 0.19 s, the cut lands 0.07 s later (BattleThemeHelper.COUNTER_CHOP_SEC)
  defeated      aldric_defeat.py: to one knee, held up by the sword (the kit's die was the first version)

A remap is [(kit t0, kit t1, new t0, new t1)] pieces in order: the kit's frames inside each piece, put on the new time line, joined
linearly (the kit is keyed every frame). Shield faces switch on the frame (scale 1 / 0 keys a hair apart); the left arm's draw order
comes as "zt": {part: [[t0, t1, z], ...]} (CutoutRig: RigZ).
"""

import aldric_pose

KIT: dict = {}
PARTS: dict = {}
RIG: list = []
FLOOR = 0.0          # rig y of the soles' last row (setup)
SINK = {"die": 2.0}  # art px a clip may put the sword point into the stones (the design: the point is driven into the floor as he kneels)
G = 6
BONE_PART = {"root": "", "sword": "blade"}
FACES = ("shield_back", "shield_front_angled", "shield_front")
ARM = ("pauldron_l", "upper_arm_l", "forearm_l")


def setup(kit: dict, parts: dict, grid: int, ground: list) -> None:
    KIT.update(kit["animations"])
    PARTS.update(parts)
    global G, FLOOR
    G = grid
    FLOOR = float(ground[1])
    RIG.append(aldric_pose.Rig({n: p for n, p in parts.items()}))


def _lift(pose: dict, face: str) -> dict:
    """Raise the whole body (the rig root) by what any shown part but the sword would put under the floor: the kit drops the hips without
    bending the legs, and a foot goes into the stones."""
    r = RIG[0]
    shown = [n for n in PARTS if n != "blade" and n not in FACES and aldric_pose.PIXELS.get(n)] + [face]
    low = max(r.lowest(pose, n) for n in shown)
    if low <= FLOOR:
        return pose
    rx, ry, rr = pose.get("", (0.0, 0.0, 0.0))
    return dict(pose, **{"": (rx, round(ry - (low - FLOOR), 3), rr)})


LAST_TURN: list = [0.0]   # the sword's last correction in this clip (remap resets it): corrections stay continuous from key to key


def _keep_blade(pose: dict, sink_art: float = 0.0) -> dict:
    """The kit's own sword angle wherever it stays above the floor (+ sink_art art px); where the hanging blade would run through the
    stones, the least turn at the wrist that clears them, searched from the previous key's turn so that it does not flip sides."""
    r = RIG[0]
    lim = FLOOR + sink_art * G
    if r.lowest(pose, "blade") <= lim:
        LAST_TURN[0] = 0.0
        return pose
    base = pose.get("blade", (0.0, 0.0, 0.0))
    last = LAST_TURN[0]
    for k in range(1, 1800):
        for sgn in (-1, 1):
            off = last + sgn * k * 0.2
            cand = dict(pose, blade=(base[0], base[1], round(base[2] + off, 2)))
            if r.lowest(cand, "blade") <= lim:
                LAST_TURN[0] = off
                return cand
    return pose


def _frames(clip: str) -> tuple:
    a = KIT[clip]
    fps = float(a["fps"])
    n = int(round(float(a["duration"]) * fps))
    return a, fps, n


def _chan(clip: str, bone: str, field: str) -> dict:
    a, fps, _ = _frames(clip)
    out = {int(round(float(k["time"]) * fps)): k["value"] for k in a["tracks"].get(bone, {}).get(field, [])}
    for (c, b, fl, fr), v in OVERRIDE.items():
        if c == clip and b == bone and fl == field: out[fr] = v
    return out


# kit frame pairs where a joint turns the long way round (the kit jumps between them in one frame; the short way would be wrong):
# (clip, bone): [(frame a, frame b), ...]. The attack's sword arm goes from behind the shoulder over the head into the cut, not under.
LONG_WAY = {("attack", "upper_arm_r"): [(3, 4)], ("skill_03_dap_canh_khien", "upper_arm_r"): [(7, 8)],
            ("skill_06_chan_dia_pha_son", "upper_arm_r"): [(8, 9)], ("skill_09_khi_the_chien_truong", "upper_arm_r"): [(7, 8)],
            ("skill_10_song_tram_do_sap", "upper_arm_r"): [(8, 9)], ("skill_11_pha_thiet_tam_lien", "upper_arm_r"): [(10, 11)],
            ("skill_12_thien_tru_thiet_tram", "upper_arm_r"): [(10, 11)]}
# kit keys replaced: (clip, bone, field, frame) -> value. Skill 12's 0.92 s frame has the arm thrown back mid-chop (94); the chop goes on over
# the top from 136 to -32, so its middle (-128, i.e. 232) stands there instead
OVERRIDE = {("skill_12_thien_tru_thiet_tram", "upper_arm_r", "rotation_deg", 11): -128.0}


def _value(clip: str, bone: str, t: float) -> tuple:
    """(dx, dy, rot) of a bone at kit time t (art px, degrees), linear between frames, rest where a frame has no key."""
    a, fps, n = _frames(clip)
    f = max(0.0, min(t * fps, float(n)))
    i0 = int(f)
    i1 = min(i0 + 1, n)
    u = f - i0
    pos, rot = _chan(clip, bone, "position_offset"), _chan(clip, bone, "rotation_deg")

    def at(i: int) -> tuple:
        if i >= n:   # past the last frame: a loop comes back to its first, a one-shot (the death) holds its last
            i = 0 if bool(a.get("loop", False)) else n - 1
        p = pos.get(i, [0.0, 0.0])
        return float(p[0]), float(p[1]), float(rot.get(i, 0.0))

    v0, v1 = at(i0), at(i1)
    r1 = v1[2]
    if (i0, i1) in LONG_WAY.get((clip, bone), []):
        r1 = v1[2] + (360.0 if v1[2] < v0[2] else -360.0)
    rot = v0[2] + (r1 - v0[2]) * u
    rot = (rot + 180.0) % 360.0 - 180.0   # the same angle, back in -180..180 (_tracks splits the jump at +-180 so it does not swing back)
    return v0[0] + (v1[0] - v0[0]) * u, v0[1] + (v1[1] - v0[1]) * u, rot


def _face(clip: str, t: float) -> str:
    a, fps, n = _frames(clip)
    i = min(int(t * fps + 1e-6), n - 1)
    return str(_chan(clip, "shield", "attachment").get(i, "shield_back"))


def _z(clip: str, part: str, t: float):
    a, fps, n = _frames(clip)
    i = min(int(t * fps + 1e-6), n - 1)
    return _chan(clip, part, "z_index").get(i)


def _pose(clip: str, t: float, root_k: float = 1.0) -> dict:
    out = {}
    for bone in KIT[clip]["tracks"]:
        part = BONE_PART.get(bone, bone)
        if part not in PARTS and part != "":
            continue
        dx, dy, rot = _value(clip, bone, t)
        k = root_k if part == "" else 1.0
        out[part] = (dx * G * k, dy * G, rot)
    return out


SUB = 4   # samples per kit frame: the kit jumps from frame to frame, the rig joins them smoothly, and in between a long sword can swing
          # through the stones; every sample is kept above the floor, so the in-between frames are keys too


def _key_times(clip: str, pieces: list) -> list:
    """(kit t, new t) for every kit frame (and SUB - 1 points between frames) inside the pieces, plus the pieces' ends."""
    a, fps, n = _frames(clip)
    out = []
    for k0, k1, n0, n1 in pieces:
        ts = sorted({k0, k1} | {i / (fps * SUB) for i in range(n * SUB + 1) if k0 < i / (fps * SUB) < k1})
        for t in ts:
            nt = n0 + (t - k0) / max(1e-6, k1 - k0) * (n1 - n0)
            if out and abs(out[-1][1] - nt) < 1e-6:
                out[-1] = (t, nt)
            else:
                out.append((t, nt))
    return out


def _mix(a: dict, b: dict, u: float) -> dict:
    out = {}
    for n in set(a) | set(b):
        va, vb = a.get(n, (0.0, 0.0, 0.0)), b.get(n, (0.0, 0.0, 0.0))
        out[n] = tuple(va[c] + (vb[c] - va[c]) * u for c in range(3))
    return out


def _split_wraps(ks: list) -> list:
    """Where a rotation jumps by more than half a turn between two keys (an angle crossing +-180), put two keys at the crossing, one at
    +180 and one a hair later at -180 (or the other way), so the rig turns on through it instead of swinging back the short way."""
    out = [ks[0]]
    for a, b in zip(ks, ks[1:]):
        d = b[3] - a[3]
        if abs(d) > 180.0:
            edge = 180.0 if d < 0 else -180.0          # a goes up to +180 (b is far below) or down to -180
            span = (edge - a[3]) + (b[3] + (360.0 if d < 0 else -360.0) - edge)
            u = (edge - a[3]) / span if span else 0.5
            tc = a[0] + (b[0] - a[0]) * u
            mid = [round(a[c] + (b[c] - a[c]) * u, 3) for c in (1, 2)]
            out.append([round(tc, 4), mid[0], mid[1], edge, a[4], a[5], "l"])
            out.append([round(tc + 0.0001, 4), mid[0], mid[1], -edge, b[4], b[5], "l"])
        out.append(b)
    return out


def _tracks(keys: list, extra: dict = None) -> list:
    """keys: [(new t, {part: (dx, dy, rot)})] -> CutoutRig tracks (linear), plus extra tracks {part: [[t, dx, dy, rot, sx, sy, ease]]}."""
    names = sorted({p for _, pose in keys for p in pose} | set(PARTS) | {""})
    out = []
    for n in names:
        if extra and n in extra:
            continue
        ks = [[round(t, 4)] + [round(c, 3) for c in pose.get(n, (0.0, 0.0, 0.0))] + [1, 1, "l"] for t, pose in keys]
        if all(abs(k[1]) < 1e-3 and abs(k[2]) < 1e-3 and abs(k[3]) < 1e-3 for k in ks):
            continue
        out.append({"part": n, "keys": _split_wraps(ks)})
    for n, ks in (extra or {}).items():
        out.append({"part": n, "keys": ks})
    return out


def _faces_and_z(clip: str, times: list) -> tuple:
    """Scale tracks for the shield's three faces (one shown at a time, switched on the frame; none if the back face shows throughout:
    RigZ keeps the other two hidden in a clip without their tracks) and the arm's "zt" intervals [new t0, new t1, z]."""
    seq = [(nt, _face(clip, kt), {p: _z(clip, p, kt) for p in ARM}) for kt, nt in times]
    faces = {}
    if any(f != "shield_back" for _, f, _ in seq):
        faces = {g: [] for g in FACES}
        prev = None
        for nt, f, _ in seq:
            for g in FACES:
                if prev is not None and f != prev:
                    s0 = 1 if g == prev else 0
                    faces[g].append([round(nt - 0.001, 4), 0, 0, 0, s0, s0, "l"])
                s1 = 1 if g == f else 0
                faces[g].append([round(nt, 4), 0, 0, 0, s1, s1, "l"])
            prev = f
    zt = {}
    for p in ARM:
        iv = []
        for i, (nt, _, zs) in enumerate(seq):
            z = zs[p]
            end = seq[i + 1][0] if i + 1 < len(seq) else nt
            if z is None:
                continue
            if iv and iv[-1][2] == int(z) and abs(iv[-1][1] - nt) < 1e-6:
                iv[-1][1] = round(end, 4)
            else:
                iv.append([round(nt, 4), round(end, 4), int(z)])
        if iv:
            zt[p] = iv
    return faces, zt


def _refine(keys: list, sink_art: float, depth: int = 4) -> list:
    """Where the rig's straight-line blend between two keys would put the sword through the floor at their midpoint, add the midpoint
    (its sword turned clear of the stones), and look again in each half (depth times): only the fast swings get extra keys."""
    r = RIG[0]
    lim = FLOOR + sink_art * G + 1.0
    out = [keys[0]]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        out += _halves(r, t0, p0, t1, p1, lim, sink_art, depth)
    return out


def _halves(r, t0: float, p0: dict, t1: float, p1: dict, lim: float, sink_art: float, depth: int) -> list:
    if depth <= 0 or t1 - t0 < 0.004 or any(abs(p0.get(n, (0, 0, 0))[2] - p1.get(n, (0, 0, 0))[2]) > 180.0 for n in set(p0) | set(p1)):
        return [(t1, p1)]
    pm = _mix(p0, p1, 0.5)
    if r.lowest(pm, "blade") <= lim:
        return [(t1, p1)]
    tm = (t0 + t1) / 2.0
    LAST_TURN[0] = 0.0
    km = _keep_blade(pm, sink_art)
    return _halves(r, t0, p0, tm, km, lim, sink_art, depth - 1) + _halves(r, tm, km, t1, p1, lim, sink_art, depth - 1)


def remap(clip: str, pieces: list, root_k: float = 1.0) -> tuple:
    times = _key_times(clip, pieces)
    LAST_TURN[0] = 0.0
    keys = [(nt, _keep_blade(_lift(_pose(clip, kt, root_k), _face(clip, kt)), SINK.get(clip, 0.0))) for kt, nt in times]
    keys = _refine(keys, SINK.get(clip, 0.0))
    faces, zt = _faces_and_z(clip, times)
    return keys, faces, zt, times[-1][1]


import math   # noqa: E402

TIP_DOWN = None   # the blade's world angle that points its tip straight down (set on first use from the rig's tip)


def _near(a: float, ref: float) -> float:
    """The same angle as a, within half a turn of ref (keys stay continuous)."""
    return a + 360.0 * round((ref - a) / 360.0)


def _wrap(a: float) -> float:
    """Back in -180..180, as the kit's own keys are (_split_wraps turns through +-180 the right way)."""
    return (a + 180.0) % 360.0 - 180.0


def _plunge(base: dict, hand: tuple, elbow: str, prev: dict, sink_art: float = None) -> dict:
    """base with the sword arm set by two-bone IK so that the sword joint is at `hand` (rig px, in the body's frame: rest coordinates plus
    the root's offset) and the sword hangs point straight down; elbow "back" (an arm raised overhead) or "down" (an arm thrust forward).
    With sink_art, the hand is moved up or down until the blade's lowest pixel is that many art px under the floor (driven in)."""
    global TIP_DOWN
    r = RIG[0]
    if TIP_DOWN is None:
        lo = max(PIXEL_TIP(), key=lambda q: q[0] * q[0] + q[1] * q[1])
        TIP_DOWN = 90.0 - math.degrees(math.atan2(lo[1], lo[0]))
    rx, ry, _ = base.get("", (0.0, 0.0, 0.0))
    hx, hy = hand[0] + rx, hand[1] + ry
    out = dict(base)
    for _ in range(6):
        for n in ("upper_arm_r", "forearm_r", "blade"):
            out[n] = (0.0, 0.0, out.get(n, (0.0, 0.0, 0.0))[2])
        sx, sy, _a = r.world(out, "upper_arm_r")
        a_torso = r.world(out, "torso")[2]
        l1 = math.dist(r.pivot["upper_arm_r"], r.pivot["forearm_r"])
        l2 = math.dist(r.pivot["forearm_r"], r.pivot["blade"])
        u0 = math.degrees(math.atan2(r.pivot["forearm_r"][1] - r.pivot["upper_arm_r"][1], r.pivot["forearm_r"][0] - r.pivot["upper_arm_r"][0]))
        f0 = math.degrees(math.atan2(r.pivot["blade"][1] - r.pivot["forearm_r"][1], r.pivot["blade"][0] - r.pivot["forearm_r"][0]))
        dx, dy = hx - sx, hy - sy
        d = min(max(math.hypot(dx, dy), abs(l1 - l2) + 1.0), l1 + l2 - 0.5)
        th = math.degrees(math.atan2(dy, dx))
        al = math.degrees(math.acos((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
        best = None
        for sg in (-1.0, 1.0):
            pu = th + sg * al
            ex, ey = sx + l1 * math.cos(math.radians(pu)), sy + l1 * math.sin(math.radians(pu))
            score = -ex if elbow == "back" else ey
            if best is None or score > best[0]:
                best = (score, pu, ex, ey)
        _, pu, ex, ey = best
        pf = math.degrees(math.atan2(hy - ey, hx - ex))
        a_u = pu - u0
        ru = _near(a_u - a_torso, prev.get("upper_arm_r", (0, 0, 0))[2])
        a_u = a_torso + ru
        rf = _near(pf - f0 - a_u, prev.get("forearm_r", (0, 0, 0))[2])
        rb = _near(TIP_DOWN - (a_u + rf), prev.get("blade", (0, 0, 0))[2])
        out.update({"upper_arm_r": (0.0, 0.0, round(_wrap(ru), 2)), "forearm_r": (0.0, 0.0, round(_wrap(rf), 2)),
                    "blade": (0.0, 0.0, round(_wrap(rb), 2))})
        if sink_art is None:
            break
        err = r.lowest(out, "blade") - (FLOOR + sink_art * G)
        if abs(err) < 0.5:
            break
        hy -= err
    return out


def PIXEL_TIP() -> list:
    return aldric_pose.PIXELS.get("blade", [(1.0, 0.0)])


def _ultimate() -> dict:
    """Phán Quyết Thành Lũy: the kit's clip up to the rising cut (kit 1.25 s, new 1.48 s); then the last hit is a plunge (the owner's
    call, 2026-12-20): the leap from the kit with the sword raised over the head point down (1.56 .. 1.82 s), the drop with the blade
    driven straight down into the stones in front of him (1.9 s, the FSM's impact, 3 art px under the floor), held, then the kit's
    recovery from 2.08 s (new 2.38 .. 2.8 s; the blade comes up out of the stones as it turns forward). A giant sword falls behind the enemy in the effect layers (vfx_aldric_ultimate)."""
    clip = "ultimate_phan_quyet_thanh_luy"
    pieces = [(0.0, 0.1667, 0.0, 0.3), (0.1667, 0.3333, 0.3, 0.45), (0.3333, 0.4167, 0.45, 0.55), (0.4167, 0.6667, 0.55, 0.85),
              (0.6667, 0.75, 0.85, 0.95), (0.75, 1.0, 0.95, 1.2), (1.0, 1.0833, 1.2, 1.3), (1.0833, 1.1667, 1.3, 1.4), (1.1667, 1.25, 1.4, 1.48),
              (1.25, 1.5833, 1.48, 1.82), (1.5833, 1.6667, 1.82, 1.9), (1.6667, 2.5823, 1.9, 2.8)]
    _, faces, zt, dur = remap(clip, pieces)
    LAST_TURN[0] = 0.0
    head = [(nt, _keep_blade(_lift(_pose(clip, kt), _face(clip, kt)))) for kt, nt in _key_times(clip, pieces[:9])]
    head = _refine(head, 0.0)
    prev = head[-1][1]
    keys = list(head)
    # (new t, kit t of the body, hand in the body's frame, elbow, sink): the kit's leap and landing carry the body and the legs
    plan = [(1.56, 1.3333, (384.0, 286.0), "back", None), (1.66, 1.4167, (380.0, 272.0), "back", None),
            (1.76, 1.5, (382.0, 270.0), "back", None), (1.84, 1.5833, (404.0, 290.0), "back", None),
            (1.9, 1.6667, (470.0, 390.0), "down", 3.0), (2.05, 1.8333, (470.0, 390.0), "down", 3.0), (2.3, 2.0, (466.0, 390.0), "down", 3.0)]
    for nt, kt, hand, elbow, sink in plan:
        base = _lift(_pose(clip, kt), _face(clip, kt))
        pose = _plunge(base, hand, elbow, prev, sink)
        keys.append((nt, pose))
        prev = pose
    LAST_TURN[0] = 0.0
    tail = [(nt, _keep_blade(_lift(_pose(clip, kt), _face(clip, kt)), 3.0)) for kt, nt in _key_times(clip, [(2.0833, 2.5823, 2.38, 2.8)])]
    keys = keys + _refine([keys[-1]] + tail, 3.0)[1:]
    return _clip(keys, faces, zt, dur)


def _clip(keys: list, faces: dict, zt: dict, dur: float, loop: bool = False, **more) -> dict:
    out = {"duration": round(dur, 3), "loop": loop, "tracks": _tracks(keys, faces)}
    if zt:
        out["zt"] = zt
    out.update(more)
    return out


def build() -> dict:
    anims = {}
    k, f, z, d = remap("idle", [(0.0, 1.2, 0.0, 2.0)])
    anims["idle"] = _clip(k, f, z, d, True)
    # the dash (UnitActor.play_attack_dash) is 0.34 s of telegraph, then the strike clip starts on the FSM's impact (340 ms): the raise and
    # most of the overhead swing play during the dash, the blade comes down 0.02 s into the strike
    k, f, z, d = remap("attack", [(0.0, 0.25, 0.0, 0.24), (0.25, 0.3333, 0.24, 0.33)])
    anims["telegraph"] = _clip(k + [(0.34, k[-1][1])], f, z, 0.34)
    k, f, z, d = remap("attack", [(0.3333, 1.0829, 0.0, 0.58)])
    anims["strike"] = _clip(k, f, z, d, blend=0.0)   # it starts on the telegraph's last pose: a hard cut, the blade must not lag the impact
    k, f, z, d = remap("hit", [(0.0, 0.9163, 0.0, 0.46)])
    anims["hurt"] = _clip(k, f, z, d)
    k, f, z, d = remap("dodge", [(0.0, 1.2495, 0.0, 0.5)], root_k=0.33)
    anims["parry_dodge"] = _clip(k, f, z, d)
    k, f, z, d = remap("parry", [(0.27, 0.4545, 0.0, 0.08), (0.4545, 1.3635, 0.08, 0.62)])
    anims["parry"] = _clip(k, f, z, d, blend=0.0)
    # counter: the parry's held shield (its pose at kit 0.4545) eases into the attack's raised sword, then the attack's cut and follow-through
    hold = _lift(_pose("parry", 0.4545), "shield_front")
    k2, f2, z2, d2 = remap("attack", [(0.1667, 0.25, 0.05, 0.19), (0.25, 0.3333, 0.19, 0.26), (0.3333, 1.0829, 0.26, 0.78)])
    first = k2[0][1]
    LAST_TURN[0] = 0.0
    bridge = [(0.05 * i / 6, _keep_blade(_mix(hold, first, i / 6))) for i in range(6)]   # the shield drops and the sword comes up
    show = {"shield_front": [[0, 0, 0, 0, 1, 1, "l"], [0.05, 0, 0, 0, 1, 1, "l"], [0.051, 0, 0, 0, 0, 0, "l"], [d2, 0, 0, 0, 0, 0, "l"]],
            "shield_back": [[0, 0, 0, 0, 0, 0, "l"], [0.05, 0, 0, 0, 0, 0, "l"], [0.051, 0, 0, 0, 1, 1, "l"], [d2, 0, 0, 0, 1, 1, "l"]]}
    arm = {p: [[0.0, 0.05, z]] for p, z in (("pauldron_l", 21), ("upper_arm_l", 20), ("forearm_l", 21))}
    anims["counter"] = _clip(bridge + k2, show, arm, d2)
    k, f, z, d = remap("die", [(0.0, 1.7, 0.0, 1.7)])
    anims["defeated"] = _clip(k, f, z, d)
    import aldric_idle
    anims["idle"] = aldric_idle.build()   # a heavy breath
    # skills() (the kit conversions) is no longer called: every one of its clips is made by its own module below
    import aldric_hurt
    anims["hurt"] = aldric_hurt.build()   # the blow on the breastplate
    import aldric_iron
    anims["basic_cut"] = aldric_iron.build()   # Iron Cut, review round 3
    import aldric_dodge
    anims["parry_dodge"] = aldric_dodge.build()   # the dodge with planted feet
    import aldric_parry
    anims["parry"] = aldric_parry.build()         # the shield slammed out to meet the blow
    import aldric_counter
    anims["counter"] = aldric_counter.build()   # shield knock, one long step, the slanting cut
    import aldric_enter; anims["enter"] = aldric_enter.build()   # he comes into the fight
    import aldric_counter_air
    anims["counter_air"] = aldric_counter_air.build()   # the same cut from above, after a leaping dodge
    import aldric_defeat
    anims["defeated"] = aldric_defeat.build()   # to one knee, held up by the sword
    import aldric_bastion
    anims["skill_ultimate"] = aldric_bastion.build()   # the ultimate: salute, charge, sweep, rising cut, the walls, the leap
    import aldric_judgment
    import aldric_heaven; anims["skill_judgment"] = aldric_heaven.build()   # shield down, the great rising cut, the sky called, the pillar
    import aldric_triple
    import aldric_forge; anims["skill_triple"] = aldric_forge.build()   # the thrust, the shield edge ripped up, the pin
    import aldric_collapse
    import aldric_ruin; anims["skill_collapse"] = aldric_ruin.build()   # the shield swung like a maul, the sword with all his weight
    import aldric_warcry
    import aldric_host; anims["skill_warcry"] = aldric_host.build()   # the roar, the charge, the burning chop
    import aldric_ironwall
    import aldric_phalanx; anims["skill_ironwall"] = aldric_phalanx.build()   # one slash, then the blade rung on the shield and laid on guard
    import aldric_bulwark
    import aldric_fortress; anims["skill_bulwark"] = aldric_fortress.build()   # the shove, then the shield planted for the wall
    import aldric_quake
    import aldric_sunder; anims["skill_quake"] = aldric_sunder.build()   # the shield planted, the ground split
    import aldric_combo
    import aldric_threefold; anims["skill_combo"] = aldric_threefold.build()   # pommel, sweep, thrust
    import aldric_ram
    import aldric_charge; anims["skill_ram"] = aldric_charge.build()   # a run behind the shield, the whole weight into it
    import aldric_slam
    import aldric_edge; anims["skill_shieldslam"] = aldric_edge.build()   # the face shoves, the edge chops
    import aldric_pierce
    import aldric_spit; anims["skill_pierce"] = aldric_spit.build()   # couched, buried, wrenched out
    import aldric_rend
    import aldric_rip; anims["skill_rend"] = aldric_rip.build()   # the point ploughs the stones, then rips up
    return anims


def skills() -> dict:
    """The skills' clips (skills.json "anim"), each on its skill's motion: "lunge" plays the clip from the action's start while he coils
    (coilMs), springs to the enemy and lands 40 ms before the impact (impactMs)."""
    out = {}
    # 1 Lưỡi Cắt Rách Giáp (lunge, impact 440 ms): the sword dragged low in front through the coil and the spring, the rising cut on the
    # impact, held up, then back to rest
    k, f, z, d = remap("skill_01_luoi_cat_rach_giap", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.5, 0.44, 0.62),
                                                       (0.5, 1.0829, 0.62, 1.1)])
    out["skill_rend"] = _clip(k, f, z, d)
    # 2 Mũi Kiếm Xẻ Thịt (lunge, impact 440 ms = the thrust): drawn back through the coil and the spring, the thrust on the impact, held in,
    # the drag cut down and back (hit 2, 0.74 s), then back to rest
    k, f, z, d = remap("skill_02_mui_kiem_xe_thit", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.5833, 0.44, 0.66),
                                                     (0.5833, 0.6667, 0.66, 0.74), (0.6667, 1.2495, 0.74, 1.25)])
    out["skill_pierce"] = _clip(k, f, z, d)
    # 3 Đập Cạnh Khiên Đè Thế (lunge, impact 440 ms = the shield's edge): the shield drawn and the sword up through the spring, the bash on
    # the impact, the sword high overhead, the flat of the blade slammed down over the top (hit 2, 0.74 s), then back
    k, f, z, d = remap("skill_03_dap_canh_khien", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.5833, 0.44, 0.66),
                                                   (0.5833, 0.6667, 0.66, 0.74), (0.6667, 1.3328, 0.74, 1.3)])
    out["skill_shieldslam"] = _clip(k, f, z, d)
    # 4 Húc Thuẫn Đoạt Nhịp (lunge, impact 440 ms = the ram): crouched behind the shield through the coil, the ram on the impact, held
    # against the chest, then back
    k, f, z, d = remap("skill_04_huc_thuan_doat_nhip", [(0.0, 0.1667, 0.0, 0.3), (0.1667, 0.3333, 0.3, 0.44), (0.3333, 0.5833, 0.44, 0.66),
                                                        (0.5833, 1.1662, 0.66, 1.15)])
    out["skill_ram"] = _clip(k, f, z, d)
    # 5 Liên Kích Cán & Mũi (lunge, impact 440 ms = the crossguard jab): the jab, the shield-edge sweep (0.66 s), the deep thrust (0.9 s)
    k, f, z, d = remap("skill_05_lien_kich_can_mui", [(0.0, 0.0833, 0.0, 0.3), (0.0833, 0.1667, 0.3, 0.44), (0.1667, 0.4167, 0.44, 0.66),
                                                      (0.4167, 0.6667, 0.66, 0.9), (0.6667, 1.3328, 0.9, 1.45)])
    out["skill_combo"] = _clip(k, f, z, d)
    # 6 Chấn Địa Phá Sơn (lunge, impact 440 ms = the shield driven into the floor): the shield slam, the sword raised high, the chop down
    # over the top (hit 2, 0.82 s), then back
    k, f, z, d = remap("skill_06_chan_dia_pha_son", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.6667, 0.44, 0.74),
                                                     (0.6667, 0.75, 0.74, 0.82), (0.75, 1.4994, 0.82, 1.5)])
    out["skill_quake"] = _clip(k, f, z, d)
    # 7 Lập Trận Thành Lũy (lunge, impact 440 ms = the push): the shield shoved into the chest, half a step back, the shield driven into
    # the floor (0.7 s) and held low behind it while he goes home
    k, f, z, d = remap("skill_07_lap_tran_thanh_luy", [(0.0, 0.0833, 0.0, 0.3), (0.0833, 0.1667, 0.3, 0.44), (0.1667, 0.4167, 0.44, 0.7),
                                                      (0.4167, 0.8333, 0.7, 1.05), (0.8333, 1.1662, 1.05, 1.35)])
    out["skill_bulwark"] = _clip(k, f, z, d)
    # 8 Giáp Sắt Phản Đòn (lunge, impact 440 ms = the shield's edge across the foe), then back into the half-turned guard, the blade
    # along his side pointing ahead (the glint at 0.75 s)
    k, f, z, d = remap("skill_08_giap_sat_phan_don", [(0.0, 0.0833, 0.0, 0.3), (0.0833, 0.1667, 0.3, 0.44), (0.1667, 0.4167, 0.44, 0.7),
                                                     (0.4167, 1.1662, 0.7, 1.4)])
    out["skill_ironwall"] = _clip(k, f, z, d)
    # 9 Khí Thế Chiến Trường (lunge, coil 300 ms: the flat of the sword knocked on the shield at home, 0.2 s), the shield ram on the impact
    # (440 ms), the heavy cut down over the top (hit 2, 0.7 s), then back
    k, f, z, d = remap("skill_09_khi_the_chien_truong", [(0.0, 0.1667, 0.0, 0.2), (0.1667, 0.3333, 0.2, 0.36), (0.3333, 0.4167, 0.36, 0.44),
                                                         (0.4167, 0.5833, 0.44, 0.62), (0.5833, 0.6667, 0.62, 0.7), (0.6667, 1.4161, 0.7, 1.4)])
    out["skill_warcry"] = _clip(k, f, z, d)
    # 10 Song Trảm Đổ Sập (lunge, impact 440 ms = the shield swung like a hammer), the sword drawn far back over the shoulder, the
    # collapsing cut over the top down to the stones (hit 2, 0.84 s), then back
    k, f, z, d = remap("skill_10_song_tram_do_sap", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.6667, 0.44, 0.76),
                                                     (0.6667, 0.75, 0.76, 0.84), (0.75, 1.5827, 0.84, 1.6)])
    out["skill_collapse"] = _clip(k, f, z, d)
    # 11 Phá Thiết Tam Liên (lunge, impact 440 ms = the armour-piercing thrust), the shield uppercut (0.7 s), the sword up, the vertical chop
    # over the top pinning the floor (hit 3, 1.06 s), then back
    k, f, z, d = remap("skill_11_pha_thiet_tam_lien", [(0.0, 0.0833, 0.0, 0.3), (0.0833, 0.1667, 0.3, 0.44), (0.1667, 0.5, 0.44, 0.7),
                                                       (0.5, 0.8333, 0.7, 0.98), (0.8333, 0.9167, 0.98, 1.06), (0.9167, 1.7493, 1.06, 1.85)])
    out["skill_triple"] = _clip(k, f, z, d)
    # 12 Vong Binh Thiết Trảm (lunge, impact 440 ms = the shield driven down like a pile), the huge rising cut (0.68 s), the low leap with
    # the sword high, the falling chop over the top driven into the ground (hit 3, 1.06 s), then back
    k, f, z, d = remap("skill_12_thien_tru_thiet_tram", [(0.0, 0.25, 0.0, 0.36), (0.25, 0.3333, 0.36, 0.44), (0.3333, 0.5, 0.44, 0.6),
                                                         (0.5, 0.5833, 0.6, 0.68), (0.5833, 0.9167, 0.68, 0.98), (0.9167, 1.0, 0.98, 1.06),
                                                         (1.0, 1.9159, 1.06, 1.95)])
    out["skill_judgment"] = _clip(k, f, z, d)
    # the ultimate Phán Quyết Thành Lũy (SkillMotion "assault": he charges at 0.45 s, stays through the four hits, the FSM's impact is the
    # finisher at 1.9 s): the glint (0.3 s), the charge and shield ram (0.55 s), the sweeping cut (0.95 s), the shield driven into the
    # stones (1.3 s) and the rising cut (1.48 s), the leap with the sword raised point down, the plunge into the stones (1.9 s), then back
    out["skill_ultimate"] = _ultimate()
    return out
