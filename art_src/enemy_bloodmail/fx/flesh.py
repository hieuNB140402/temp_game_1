"""Muscle and sinew of blood: tapered strands laid over each other in depth and lit from the hero's side and from a furnace in the chest, cut to a few flat tones. Cells, x right, y down, z to the viewer."""
import math

import numpy as np

TONES = [(12, 6, 11), (30, 10, 18), (54, 14, 24), (88, 20, 28), (134, 26, 32), (190, 40, 38), (232, 74, 50), (255, 150, 100)]


class Flesh:
    def __init__(self, sh):
        self.f = sh; self.z = np.full((sh.h, sh.w), -99.0); self.n = np.zeros((sh.h, sh.w, 3)); self.id = np.zeros((sh.h, sh.w), int); self.k = 0; self.wet = np.zeros((sh.h, sh.w))
    def strand(self, pts, rad, wet=0.0, flat=1.0, tag=None):
        """a strand through points (x, y, z) with a radius at each; flat < 1 makes it a band"""
        if tag is None: self.k += 1; tag = self.k
        f = self.f
        for (p, q), (r0, r1) in zip(zip(pts, pts[1:]), zip(rad, rad[1:])):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = dx * dx + dy * dy; u = np.clip(((f.X - p[0]) * dx + (f.Y - p[1]) * dy) / L, 0, 1) if L > 1e-6 else np.zeros_like(f.X)
            ax, ay = f.X - p[0] - dx * u, f.Y - p[1] - dy * u; r = r0 + (r1 - r0) * u
            d2 = ax * ax + ay * ay; on = d2 < np.maximum(r, 0.52) ** 2; nz = np.sqrt(np.clip(1 - d2 / np.maximum(r, 0.52) ** 2, 0, 1)); z = p[2] + (q[2] - p[2]) * u + nz * r * flat; b = on & (z > self.z)
            self.z[b] = z[b]; self.id[b] = tag; self.wet[b] = wet; R = np.maximum(r, 0.52); N = np.stack([ax / R, ay / R, nz], -1)
            self.n[b] = N[b]
        return tag
    def paint(self, a, fire=None, heat=0.0, seed=3):
        """fire: (x, y, reach) of the furnace; it lights what faces it"""
        m = self.id > 0; n = self.n; L = np.array([-0.62, -0.62, 0.48]); v = np.clip(n @ L, 0, 1) * 4.2 + np.clip(n @ np.array([0.85, -0.2, 0.1]), 0, 1) ** 2 * 1.3 + 0.35 + self.wet
        if fire:
            gx, gy = fire[0] - self.f.X, fire[1] - self.f.Y; g = np.hypot(gx, gy) + 1e-6; v += np.clip((n[..., 0] * gx + n[..., 1] * gy) / g + 0.25, 0, 1) * np.clip(1 - g / fire[2], 0, 1) * (4.0 + heat)
        v += np.clip((n @ L) - 0.93, 0, 1) * 34                                                          # wet: a small hard light
        p = np.pad(self.id, 1); pz = np.pad(self.z, 1, constant_values=-99.0); fold = np.zeros_like(m)
        for sy, sx in ((0, 1), (2, 1), (1, 0), (1, 2)): q = p[sy:sy + self.f.h, sx:sx + self.f.w]; qz = pz[sy:sy + self.f.h, sx:sx + self.f.w]; fold |= (q != self.id) & (q > 0) & (qz > self.z + 0.25)
        v[fold] = np.minimum(v[fold] * 0.35, 1.0); T = np.array(TONES, np.uint8); a[m, :3] = T[np.clip(v, 0, 7).astype(int)][m]; a[m, 3] = 255
        return m
