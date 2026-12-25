"""The skin of Azkarn's moves: black char. Dense black plates of coal, cracks that still glow and go out, deep violet smoke where it wears away, and only the edge that cuts burns gold-white.
surf() lays a surface P(u, v) on the frame and gives each cell its u and v; char() paints it: v = 0 at the burning edge, 1 at the far one; age 0..1 wears it away from the far side."""
import math

import numpy as np

from kit import FIRE, GOLD, INK, LIGHT, RED, WINE, Frame

PITCH, PLATE, FACET, SMOKE, HAZE = (9, 7, 11), (24, 19, 28), (46, 37, 50), (52, 34, 68), (84, 58, 96)
TILE = 192


def _noise(n: int, seed: int) -> np.ndarray:
    r = np.random.default_rng(seed).random((n, n)); g = np.arange(TILE) * n / TILE; i = g.astype(int); u = g - i; u = u * u * (3 - 2 * u); j = (i + 1) % n
    a = r[np.ix_(i, i)] * (1 - u)[None] + r[np.ix_(i, j)] * u[None]; b = r[np.ix_(j, i)] * (1 - u)[None] + r[np.ix_(j, j)] * u[None]; return a * (1 - u)[:, None] + b * u[:, None]


def _plates(n: int, seed: int) -> tuple:
    """Broken plates: for each cell the tone of its plate and how far it is from a crack; long in x, like split coal."""
    r = np.random.default_rng(seed); px, py, tone = r.random(n) * TILE, r.random(n) * TILE, r.random(n); y, x = np.mgrid[0:TILE, 0:TILE]
    dx = np.abs(x[..., None] - px); dx = np.minimum(dx, TILE - dx) * 0.62; dy = np.abs(y[..., None] - py); dy = np.minimum(dy, TILE - dy); d = np.hypot(dx, dy); o = np.argsort(d, -1)[..., :2]
    a, b = np.take_along_axis(d, o, -1)[..., 0], np.take_along_axis(d, o, -1)[..., 1]; lit = np.take_along_axis(y[..., None] - py, o[..., :1], -1)[..., 0]
    return tone[o[..., 0]], b - a, lit


SOFT, FINE, (TONE, CRACK, LIT) = _noise(24, 3), _noise(64, 4), _plates(620, 5)
at = lambda tex, f, dx=0, dy=0: tex[(np.floor(f.y).astype(int) + dy) % TILE, (np.floor(f.x).astype(int) + dx) % TILE]


def surf(f: Frame, P, nu: int = 220, nv: int = 70) -> tuple:
    """P(u, v) -> (x, y), arrays; returns U, V (nan outside)."""
    h, w = f.x.shape; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); x, y = P(u, v); i, j = np.floor(np.broadcast_to(x, u.shape)).astype(int), np.floor(np.broadcast_to(y, u.shape)).astype(int)
    k = (i >= 0) & (j >= 0) & (i < w) & (j < h); U, V, N = np.zeros((h, w)), np.full((h, w), 9.0), np.zeros((h, w)); np.add.at(U, (j[k], i[k]), u[k]); np.add.at(N, (j[k], i[k]), 1); np.minimum.at(V, (j[k], i[k]), v[k])
    U = np.where(N > 0, U / np.maximum(N, 1), np.nan); V = np.where(N > 0, V, np.nan); return U, V


def char(f: Frame, V: np.ndarray, age: float, heat: float = 1.0, rim: float = 1.0, shift=(0, 0), wear: np.ndarray = None) -> None:
    """V as surf() gives it. rim: how broad the burning edge is; heat: how much the cracks still glow; wear: added to the wearing away, cell by cell."""
    m = ~np.isnan(V); v = np.where(m, V, 0.0); s, n = at(SOFT, f, *shift), at(FINE, f, *shift); e = v * 0.55 + age * 1.25 + (s - 0.5) * 0.62 + (n - 0.5) * 0.24 + (0 if wear is None else wear); m &= e < 1.0
    tone, crack, lit = at(TONE, f, *shift), at(CRACK, f, *shift), at(LIT, f, *shift)
    f.put(m, PITCH); f.put(m & (tone > 0.45), INK); f.put(m & (tone > 0.72), PLATE); f.put(m & (tone > 0.5) & (lit < -1.6) & (crack > 1.6), FACET)
    g = heat * (0.95 - 1.15 * v - age * 0.9) + (n - 0.5) * 0.7; c = m & (crack < 0.62); f.put(c, PITCH); f.put(c & (g > 0.30), WINE); f.put(c & (g > 0.72), RED); f.put(c & (g > 1.12), FIRE)
    f.put(m & (e > 0.86), SMOKE); f.put(m & (e > 0.95), HAZE)
    b = rim * max(0.0, 1 - age * 1.35) * (0.75 + 0.5 * s)
    for col, k in ((WINE, 0.20), (RED, 0.135), (FIRE, 0.088), (GOLD, 0.052), (LIGHT, 0.026)): f.put(m & (v < b * k), col)


def chip(f: Frame, x, y, ang, size, hot: float) -> None:
    """A splinter of coal: black, one lit facet, its broken edge still hot."""
    if size < 1.1: f.disc(x, y, 0.75, (LIGHT, GOLD, FIRE, RED, WINE)[min(4, int((1 - hot) * 5))] if hot > 0 else INK); return
    f.shard(x, y, ang, size, INK, FACET, GOLD if hot > 0.75 else FIRE if hot > 0.5 else RED if hot > 0.25 else WINE if hot > 0 else PLATE)


def smoke(f: Frame, x, y, r, u, seed) -> None:
    """A rag of violet smoke, u 0..1 its life: torn, never a ball."""
    a = np.arctan2(f.y - y, (f.x - x) * 0.62); d = np.hypot((f.x - x) * 0.62, f.y - y); n = at(SOFT, f, seed * 31, seed * 17 - int(u * 20)); q = d / max(0.5, r) + (n - 0.5) * 1.1 + u * 0.75 + 0.12 * np.sin(3 * a + seed)
    f.put(q < 0.60, SMOKE); f.put(q < 0.46, PLATE); f.put(q < 0.24, INK)
