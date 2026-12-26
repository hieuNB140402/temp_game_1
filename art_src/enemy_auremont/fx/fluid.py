"""Fire that flows: a small fluid simulation on the effect's own pixels (as Home's torches: art_src/ui_home/make_torch.py), its heat cut into the kit's flat tones."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter

from kit import FIRE, GOLD, LIGHT, RED, WINE

TONES = ((0.13, WINE), (0.25, RED), (0.42, FIRE), (0.64, GOLD), (0.86, LIGHT))


class Fluid:
    def __init__(self, w: int, h: int, seed: int = 1, cool: float = 1.4, lift: float = 60.0, curl: float = 9.0):
        self.w, self.h = w, h; self.u = np.zeros((h, w)); self.v = np.zeros((h, w)); self.q = np.zeros((h, w)); self.cool, self.lift, self.curl = cool, lift, curl; self.r = np.random.default_rng(seed)
        self.y, self.x = np.mgrid[0:h, 0:w].astype(float); kx, ky = np.fft.fftfreq(w) * 2 * np.pi, np.fft.fftfreq(h) * 2 * np.pi; self.kx, self.ky = np.meshgrid(kx, ky); self.k2 = self.kx ** 2 + self.ky ** 2; self.k2[0, 0] = 1
        e = np.minimum(np.minimum(self.x, w - 1 - self.x), np.minimum(self.y, h - 1 - self.y)); self.edge = np.clip(e / 16.0, 0, 1)      # everything has gone out before the border

    def step(self, dt: float, sink: np.ndarray = None) -> None:
        """sink: how fast the flow comes together at each cell (negative divergence)"""
        g = lambda f: (np.roll(f, -1, 1) - np.roll(f, 1, 1)) / 2; k = lambda f: (np.roll(f, -1, 0) - np.roll(f, 1, 0)) / 2
        w = g(self.v) - k(self.u); a = np.abs(w); nx, ny = g(a), k(a); l = np.hypot(nx, ny) + 1e-5
        self.u += dt * self.curl * (ny / l) * w; self.v -= dt * self.curl * (nx / l) * w; self.v -= dt * self.lift * self.q
        U, V = np.fft.fft2(self.u), np.fft.fft2(self.v); D = 1j * self.kx * U + 1j * self.ky * V + (0 if sink is None else np.fft.fft2(sink)); P = -D / self.k2; P[0, 0] = 0
        self.u, self.v = np.real(np.fft.ifft2(U - 1j * self.kx * P)), np.real(np.fft.ifft2(V - 1j * self.ky * P))
        at = [self.y - dt * self.v, self.x - dt * self.u]; f = lambda s: map_coordinates(s, at, order=1, mode="nearest")
        self.u, self.v, self.q = f(self.u) * self.edge ** 0.3, f(self.v) * self.edge ** 0.3, f(self.q); self.q = np.maximum(0, self.q * (1 - self.cool * dt) - 0.10 * dt) * (0.6 + 0.4 * self.edge)

    def paint(self, heat: np.ndarray = None) -> np.ndarray:
        q = self.q if heat is None else heat; a = np.zeros((self.h, self.w, 4), np.uint8); q = q * self.edge
        for lim, col in TONES: a[q > lim] = (*col, 255)
        return a


def drift(h: int, w: int, r, size: float) -> np.ndarray:
    n = gaussian_filter(r.standard_normal((h, w)), size, mode="wrap"); return n / n.std()
