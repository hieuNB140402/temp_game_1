"""Reading the turnaround sheet (ref/turnaround_v3.png) with Blender's numpy: masks of the four views.

The sheet is 2688 x 1512. Views (full-size pixel columns): FRONT, 3/4, SIDE (facing right), BACK.
A pixel is the character when it is dark or a saturated orange/yellow (the cream paper, grid and floor shadow are not).
"""
import os

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref", "turnaround_v3.png")


def load_rgb(path=REF):
    img = bpy.data.images.load(path, check_existing=True)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1, :, :3]   # top-down rows
    return np.ascontiguousarray(a)


def save_png(arr, path):
    """arr: HxW (0..1) or HxWx3, top-down."""
    arr = np.asarray(arr, np.float32)
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, -1)
    h, w, _ = arr.shape
    rgba = np.concatenate([arr, np.ones((h, w, 1), np.float32)], -1)[::-1]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False, float_buffer=False)
    img.pixels.foreach_set(np.ascontiguousarray(rgba).ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)


def char_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    glow = (sat > 0.45) & (r > 0.55) & (r >= g) & (g > b)
    return (lum < 0.62) | glow, glow
