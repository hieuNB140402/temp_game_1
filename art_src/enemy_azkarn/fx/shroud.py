"""Veyrath's black smoke and the dead inside it (2026-12-26: "khói đen và linh hồn"). The smoke is a small flow of air worked out frame by frame (Air), so it tears, curls and thins as smoke does, and is
then painted in a few flat tones on the hero's pixel (CELL): black, a deep violet rim on the lit side, ash where it thins. The dead (face, arm) are carried by the same air. Used by reaper.py and the rest.
Blade: where the scythe is at any moment, read off the rig's own clip."""
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

FPS = 60.0
PX = 4.96                                  # points a cell in the fight = the hero's pixel
CELL = 4 * PX / 3.84                       # the same in rig pixels (he is shown at 0.8271 x 1.16)
VOID, SOOT, COAL, DUSK, RIM, ASH = (9, 6, 13), (19, 13, 25), (33, 23, 41), (47, 33, 57), (76, 44, 96), (104, 88, 116)
BONE = ((52, 38, 48), (112, 92, 96), (170, 150, 138), (224, 208, 184))
EDGE = ((120, 34, 104), (232, 96, 176), (255, 226, 240))           # the scythe's own pink: only on the blade, only as it cuts


def smooth(r, h, w, s):
    n = nd.gaussian_filter(r.standard_normal((h, w)), s, mode="wrap"); return n / n.std()


class Air:
    """Velocity (u, v) in cells a second, soot d, and any number of motes carried along. floor: the row of the stones."""

    def __init__(self, w, h, seed, floor=None, up=-60.0, curl=9.0, thin=1.6, drag=1.2, stir=26.0):
        self.w, self.h, self.floor, self.up, self.curl, self.thin, self.drag, self.stir = w, h, floor, up, curl, thin, drag, stir
        self.r = np.random.default_rng(seed); self.u = np.zeros((h, w)); self.v = np.zeros((h, w)); self.d = np.zeros((h, w)); self.y, self.x = np.mgrid[0:h, 0:w].astype(float)
        self.kx, self.ky = np.meshgrid(np.fft.fftfreq(w) * 2 * np.pi, np.fft.fftfreq(h) * 2 * np.pi); self.k2 = self.kx ** 2 + self.ky ** 2; self.k2[0, 0] = 1
        self.noise = [smooth(self.r, h, w, s) for s in (3.0, 6.0, 3.0, 6.0)]; self.grain = smooth(self.r, h, w, 0.8); self.t = 0.0

    def back(self, f, dt, order=1): return nd.map_coordinates(f, (self.y - self.v * dt, self.x - self.u * dt), order=order, mode="constant", cval=0.0)

    def carry(self, f, dt):
        """MacCormack: keeps the torn edges sharp."""
        a = self.back(f, dt); b = nd.map_coordinates(a, (self.y + self.v * dt, self.x + self.u * dt), order=1, mode="constant", cval=0.0); c = a + 0.5 * (f - b)
        lo, hi = nd.minimum_filter(a, 3), nd.maximum_filter(a, 3); return np.clip(c, lo, hi)

    def step(self, dt=1 / FPS):
        a = self.t * 1.7; n = self.noise; psi = (n[0] * math.cos(a) + n[2] * math.sin(a)) * 2.2 + (n[1] * math.cos(a * 0.6) + n[3] * math.sin(a * 0.6)) * 5.0
        live = np.clip(nd.gaussian_filter(self.d, 1.5) * 2, 0, 1); py, px = np.gradient(psi); self.u += py * self.stir * live * dt * 10; self.v -= px * self.stir * live * dt * 10
        self.v += self.up * np.clip(self.d, 0, 1.5) * dt
        wz = np.gradient(self.v, axis=1) - np.gradient(self.u, axis=0); gy, gx = np.gradient(np.abs(wz)); m = np.hypot(gx, gy) + 1e-4; self.u += self.curl * gy / m * wz * dt; self.v -= self.curl * gx / m * wz * dt
        U, V = np.fft.fft2(self.u), np.fft.fft2(self.v); q = (self.kx * U + self.ky * V) / self.k2; self.u = np.fft.ifft2(U - self.kx * q).real; self.v = np.fft.ifft2(V - self.ky * q).real
        if self.floor is not None: g = self.floor; self.v[g:] = np.minimum(self.v[g:], 0); self.v[g - 2:g] = np.minimum(self.v[g - 2:g], 0) + np.maximum(self.v[g - 2:g], 0) * 0.3
        k = math.exp(-self.drag * dt); u, v = self.back(self.u, dt) * k, self.back(self.v, dt) * k; self.d = self.carry(self.d, dt) * math.exp(-self.thin * dt); self.u, self.v = u, v
        if self.floor is not None: self.d[self.floor + 2:] *= 0.0
        self.t += dt

    def blow(self, x, y, r, soot, vx=0.0, vy=0.0, ragged=0.5):
        w = np.exp(-(((self.x - x) ** 2 + (self.y - y) ** 2) / (r * r))); s = np.clip(w * (1 + ragged * self.grain) , 0, 1.4); self.d = np.maximum(self.d, s * soot); self.u += (vx - self.u) * w; self.v += (vy - self.v) * w

    def wind(self, x, y):
        i, j = int(np.clip(y, 0, self.h - 1)), int(np.clip(x, 0, self.w - 1)); return self.u[i, j], self.v[i, j]


def paint(f, air, rim=RIM, bite=0.0, alpha=None, tones=(0.16, 0.34, 0.62)):
    """The soot in flat tones: lit from the upper left, black in its heart. bite (0..1) eats it away from its thin places."""
    n = 0.10 * air.grain * (1 + bite * 2); d = air.d + n * np.clip(air.d * 3, 0, 1) - bite * 0.55 * (0.6 + 0.4 * air.noise[0]); lo, a, b = tones; on = (d > lo) & (air.d > lo * 0.7); s = nd.gaussian_filter(air.d, 0.9)
    lit = s - nd.shift(s, (2.0, 2.0), order=1); hem = on & ~nd.binary_erosion(on)
    f.put(on, SOOT); f.put(on & (d > b), VOID); f.put(on & (lit > 0.09), COAL); f.put(on & (lit > 0.19), DUSK); f.put(on & (d < a) & (lit <= 0.09), COAL)
    up = hem & (lit > 0.04); f.put(up, rim); f.put(on & (d < lo + 0.05) & ~up & (air.grain > 0.9), ASH)
    return on


def _local(f, x, y, ang): c, s = math.cos(ang), math.sin(ang); dx, dy = f.x - x, f.y - y; return dx * c + dy * s, -dx * s + dy * c


def face(f, x, y, size, ang, scream=1.0, dim=0, long=1.25, only=None, flip=1):
    """A dead face in the smoke, the crown towards `ang` (rad, 0 = right): a dried skull with skin left on it, brow over sunken sockets, hollow cheeks, the jaw torn open; its crown is lost in the smoke.
    dim 0..2 sinks it into the dark. size = half its height in cells."""
    u, v = _local(f, x, y, ang); u, v = u / size / (long * 0.86), v * flip / size; tone = lambda i: BONE[max(0, i - dim)]; dr = 0.42 * scream
    w = np.interp(u, (-1.15 - dr, -0.95 - dr, -0.55 - dr * 0.6, -0.22, 0.02, 0.3, 0.62, 0.86, 0.98), (0.0, 0.27, 0.36, 0.42, 0.66, 0.6, 0.6, 0.42, 0.0)); c = 0.10 * np.sin(u * 5 + flip); q = v - c * 0.5
    head = np.abs(q) < w
    if only is not None: head &= only
    lit = q < -0.10 * np.sign(1) ; f.put(nd.binary_dilation(head) & ~head & (only if only is not None else True), VOID)
    f.put(head, tone(1)); f.put(head & (q < -0.02) & (u > -0.2), tone(2)); f.put(head & (q < -0.26) & (np.abs(u - 0.02) < 0.16), tone(3)); f.put(head & (q < -0.1) & (q > -0.42) & (np.abs(u - 0.5) < 0.12), tone(3)); f.put(head & (q > w * 0.62), tone(0)); f.put(head & (u > 0.7), tone(0))
    for k in (-1, 1): f.put(head & (((u - 0.24) / 0.17) ** 2 + ((q - 0.27 * k) / 0.21) ** 2 < 1), VOID); f.put(head & (((u + 0.24) / 0.2) ** 2 + ((q - 0.40 * k) / 0.13) ** 2 < 1), tone(0))
    f.put(head & (np.abs(q) < 0.08) & (u < 0.03) & (u > -0.14), VOID); f.put(head & (u < -0.34) & (u > -0.80 - dr) & (np.abs(q) < 0.24), VOID)
    f.put(head & (u < -0.27) & (u > -0.40) & (np.abs(q) < 0.24) & (np.floor(q * size * 0.9) % 2 == 0), tone(2))


def arm(f, x, y, ang, length, bend=0.3, w=2.2, grip=0.0, dim=0, only=None, flip=1, claw=1.0, skin=0.0, seed=0):
    """The arm of a skeleton growing out of (x, y) along ang: the upper bone with its knob, two bones side by side in the forearm, the small bones of the wrist, a hand of five fingers with three
    joints each. grip 0 = fingers spread wide, 1 = clawed shut; flip -1 = the other hand; w = the thickness of the upper bone. The hand is always large enough to be read.
    claw: long pointed last joints, bones chipped and filthy. skin: dried flesh still on it, torn open over the bones, a rag of sleeve."""
    R = np.random.default_rng(seed + 1); dirt = R.uniform(0, 1, f.x.shape); meat = np.zeros(f.x.shape, bool)
    def flesh(x0, y0, x1, y1, w0, w1):
        d = max(1e-6, math.hypot(x1 - x0, y1 - y0)); k = np.clip(((f.x - x0) * (x1 - x0) + (f.y - y0) * (y1 - y0)) / d / d, 0, 1); meat[np.hypot(f.x - x0 - (x1 - x0) * k, f.y - y0 - (y1 - y0) * k) <= (w0 + (w1 - w0) * k) / 2 * (0.86 + 0.2 * np.sin(k * 9 + seed))] = True
    hand = max(11.0, length * 0.46) ; rest = length - hand * 0.45; T = np.full(f.x.shape, -1); L = np.zeros(f.x.shape)
    def bone(x0, y0, x1, y1, w0, w1, t, knob=0.0):
        d = max(1e-6, math.hypot(x1 - x0, y1 - y0)); ux, uy = (x1 - x0) / d, (y1 - y0) / d; a = ((f.x - x0) * ux + (f.y - y0) * uy); q = -(f.x - x0) * uy + (f.y - y0) * ux; k = np.clip(a / d, 0, 1); ww = (w0 + (w1 - w0) * k) / 2 * (0.82 + 0.18 * (2 * k - 1) ** 2)
        m = (np.hypot(a - np.clip(a, 0, d), q) <= ww)
        if knob: m |= (f.x - x0) ** 2 + (f.y - y0) ** 2 <= knob ** 2; m |= (f.x - x1) ** 2 + (f.y - y1) ** 2 <= (knob * 0.9) ** 2
        T[m] = t; side = (f.x - (x0 + x1) / 2) * -0.6 + (f.y - (y0 + y1) / 2) * -0.8; n = q * (-uy * -0.6 + ux * -0.8); L[m] = np.where(n > 0.25, 1, np.where(n < -0.45, -1, 0))[m]
    a1, a2 = ang + bend * flip, ang - bend * 0.8 * flip; ex, ey = x + 0.46 * rest * math.cos(a1), y + 0.46 * rest * math.sin(a1); hx, hy = ex + 0.54 * rest * math.cos(a2), ey + 0.54 * rest * math.sin(a2); nx, ny = -math.sin(a2), math.cos(a2); g = w * 0.42
    bone(x, y, ex, ey, w, w * 0.8, 1, w * 0.72)
    bone(ex + nx * g * 1.3, ey + ny * g * 1.3, hx + nx * g, hy + ny * g, w * 0.62, w * 0.55, 1); bone(ex - nx * g * 1.3, ey - ny * g * 1.3, hx - nx * g * 1.1, hy - ny * g * 1.1, w * 0.62, w * 0.6, 1)      # two bones, a dark slit between them
    th = a2 - 0.10 * flip; c, s_ = math.cos(th), math.sin(th); P = lambda u, v: (hx + u * c - v * flip * s_, hy + u * s_ + v * flip * c)
    bone(*P(0.2, -1.5), *P(0.2, 1.5), 2.0, 2.0, 0); pal = hand * 0.36
    fat = float(np.clip(hand / 9.0, 1.15, 2.3))                                              # as thick as the hand is large: bones, not twigs
    fan = (0.40 - 0.22 * grip); wide = hand * 0.105 + 0.62
    order = (3, 0, 2, 1)
    for k in order:                                                                          # four fingers: a bone in the palm and three beyond, each knuckle thicker than the bone
        v = k - 1.5; kn = P(pal * (1.0 if k in (1, 2) else 0.88), v * wide); bone(*P(1.0, v * 0.75), *kn, fat * 0.62, fat * 0.7, 1 if k in (1, 2) else 0)
    for k in order:
        v = k - 1.5; kn = P(pal * (1.0 if k in (1, 2) else 0.88), v * wide); ln = hand * (0.74, 0.86, 0.80, 0.62)[k]; u0, v0 = (pal * (1.0 if k in (1, 2) else 0.88)), v * wide; turn = v * fan; fold = 0.0
        for z, fr in enumerate((0.42, 0.31, 0.27 + 0.13 * claw)):
            fold += (0.12, 0.75, 0.70)[z] * grip + (0.0, 0.10, 0.12)[z]; short = math.cos(min(1.5, fold)); u1, v1 = u0 + fr * ln * math.cos(turn) * short, v0 + fr * ln * math.sin(turn) * (0.45 + 0.55 * short); a, b = P(u0, v0), P(u1, v1)
            bone(*a, *b, fat * (0.86, 0.74, 0.66)[z], fat * (0.74, 0.62, 0.62 if not claw else 0.40)[z], (2, 2, 3 if claw else 2)[z]); jr = fat * (0.62, 0.52, 0.44)[z]; m = (f.x - a[0]) ** 2 + (f.y - a[1]) ** 2 <= jr * jr; T[m] = 2 if z else 1; L[m] = 0; dot = (np.floor(f.x) == math.floor(a[0])) & (np.floor(f.y) == math.floor(a[1])); T[dot] = 3 if z < 2 else 2; u0, v0 = u1, v1
    tb = [(0.8, -1.4), (hand * 0.24, -wide * 2.1), (hand * 0.50, -wide * (3.0 - 0.9 * grip)), (hand * (0.72 + 0.08 * claw), -wide * (3.1 - 1.7 * grip))]
    for z in range(3): bone(*P(*tb[z]), *P(*tb[z + 1]), fat * (0.8, 0.8, 0.68)[z], fat * (0.76, 0.66, 0.6 - 0.2 * claw)[z], (1, 2, 3 if claw else 2)[z])
    if claw: chip = (dirt > 0.93) & (T >= 0) & nd.binary_dilation(T < 0) & (np.hypot(f.x - hx, f.y - hy) > hand * 0.35); T[chip] = -1; T[(dirt < 0.13) & (T > 0)] -= 1
    if skin:
        flesh(x, y, ex, ey, w * 2.0, w * 1.5); flesh(ex, ey, hx, hy, w * 1.9, w * 1.15); flesh(*P(-0.5, 0), *P(pal * 0.8, 0), w * 1.2, w * 1.7); hole = (nd.gaussian_filter(dirt, 1.4) > 0.535) & (T >= 0); m = meat & ~hole; T[m] = 0; q = (f.x - x) * -math.sin(ang) + (f.y - y) * math.cos(ang); L[m] = np.where(np.sin(q * 2.6 + 0.35 * ((f.x - x) * math.cos(ang) + (f.y - y) * math.sin(ang))) > 0.55, 1, 0)[m]
    on = T >= 0; ring = nd.binary_dilation(on, structure=np.ones((3, 3))) & ~on
    if only is not None: on &= only; ring &= only
    f.put(ring, VOID); lev = np.clip(T + L.astype(int), 0, 3)
    for q in range(4): f.put(on & (lev == q), BONE[max(0, q - dim)])
    return P(pal, 0)


class Blade:
    def __init__(self, rig_dir, w, h, px, py):
        self.rig = json.loads((Path(rig_dir) / "rig.json").read_text()); self.P = {p["name"]: p for p in self.rig["parts"]}; self.w, self.h, self.px, self.py = w, h, px, py

    def pose(self, clip, t):
        """t seconds from the blow of the clip."""
        a = self.rig["anims"][clip]; t += a["hit"]; o = {}
        for tr in a["tracks"]:
            ks = tr["keys"]; j = next((i for i in range(1, len(ks)) if t <= ks[i][0]), len(ks) - 1); p, q = ks[j - 1], ks[j]; k = max(0.0, min(1.0, (t - p[0]) / max(1e-6, q[0] - p[0]))); o[tr["part"]] = tuple(p[i] + (q[i] - p[i]) * k for i in (1, 2, 3, 4))
        return o

    def world(self, pose, n):
        dx, dy, rot, sx = pose.get(n, (0.0, 0.0, 0.0, 1.0))
        if n == "hand_front": sx = 1.0
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        if n == "": return np.array([[c * sx, -s, dx], [s * sx, c, dy], [0, 0, 1]])
        par = self.P[n]["parent"]; a, b = self.P[par]["pivot"] if par else (0.0, 0.0)
        return self.world(pose, par) @ np.array([[c * sx, -s, self.P[n]["pivot"][0] - a + dx], [s * sx, c, self.P[n]["pivot"][1] - b + dy], [0, 0, 1]])

    def at(self, pose, joint, loc):
        x, y, _ = self.world(pose, joint) @ (loc[0], loc[1], 1); g = self.rig["ground"]; return self.px + (x - g[0] - 10) / CELL, self.py + (y - g[1] - 2) / CELL

    def edge(self, clip, t):
        """(tip, middle of the edge, root) of the scythe's blade, in cells."""
        q = self.pose(clip, t); p = self.rig["fx_points"]; tip, mid = p["scythe_tip"][1], p["scythe_blade_mid"][1]; return self.at(q, "scythe", tip), self.at(q, "scythe", mid), self.at(q, "scythe", p["scythe_gem"][1])
