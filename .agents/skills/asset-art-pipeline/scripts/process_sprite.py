#!/usr/bin/env python3
"""Post-processor for Blade Pulse 2D sprites, item icons, and portrait backgrounds.

Uses only Pillow, numpy, and scipy (no external network downloads required):
- Auto-detects solid chroma/backdrop color from image corners.
- Performs flood-fill background removal from image borders so interior pixels
  matching similar hues are preserved.
- Applies edge despill + gentle alpha feathering to remove green/magenta fringes.
- Crops tightly to opaque content and places onto a uniform canvas:
  * mode=sprite: bottom-anchored (consistent foot-line across all 6 poses)
  * mode=icon: centered with uniform padding
  * mode=background: center-cropped cover resize to target WxH (opaque RGB/PNG)
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image
from scipy import ndimage


def parse_size(size_str: str) -> Tuple[int, int]:
    parts = size_str.lower().split("x")
    if len(parts) != 2:
        raise ValueError(f"Invalid size '{size_str}', expected WxH (e.g. 512x512)")
    return int(parts[0]), int(parts[1])


def parse_hex_color(hex_str: str) -> np.ndarray:
    s = hex_str.lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color '{hex_str}'")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.float32)


def detect_corner_color(rgb: np.ndarray) -> np.ndarray:
    h, w, _ = rgb.shape
    patch = max(2, min(h, w) // 40)
    corners = np.concatenate(
        [
            rgb[:patch, :patch].reshape(-1, 3),
            rgb[:patch, -patch:].reshape(-1, 3),
            rgb[-patch:, :patch].reshape(-1, 3),
            rgb[-patch:, -patch:].reshape(-1, 3),
        ],
        axis=0,
    )
    return np.median(corners, axis=0).astype(np.float32)


def remove_backdrop_rgba(
    img: Image.Image,
    key_color: str = "auto",
    tolerance: float = 55.0,
    feather: float = 22.0,
) -> Image.Image:
    rgba = np.array(img.convert("RGBA"), dtype=np.float32)
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3]

    # If image already has transparent corners, keep existing alpha.
    if alpha[0, 0] < 10 and alpha[0, -1] < 10 and alpha[-1, 0] < 10 and alpha[-1, -1] < 10:
        return img.convert("RGBA")

    bg_color = detect_corner_color(rgb) if key_color == "auto" else parse_hex_color(key_color)

    # Euclidean distance in RGB space from detected backdrop color.
    dist = np.linalg.norm(rgb - bg_color[None, None, :], axis=2)

    # Identify candidate background pixels and keep ONLY regions connected to image borders.
    candidate_bg = dist < (tolerance + feather)
    labeled, _ = ndimage.label(candidate_bg)
    border_labels = np.unique(
        np.concatenate(
            [
                labeled[0, :],
                labeled[-1, :],
                labeled[:, 0],
                labeled[:, -1],
            ]
        )
    )
    border_labels = border_labels[border_labels > 0]
    connected_bg = np.isin(labeled, border_labels)

    # Also catch enclosed pure chroma pockets (between arms/cloak/legs) without touching normal character colors.
    is_green_screen = bg_color[1] > bg_color[0] + 60 and bg_color[1] > bg_color[2] + 60
    is_magenta_screen = bg_color[0] > bg_color[1] + 60 and bg_color[2] > bg_color[1] + 60
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    if is_green_screen:
        pure_chroma = (g > np.maximum(r, b) + 52.0) & (dist < tolerance * 1.8)
        connected_bg = connected_bg | pure_chroma
    elif is_magenta_screen:
        pure_chroma = (r > g + 52.0) & (b > g + 52.0) & (dist < tolerance * 1.8)
        connected_bg = connected_bg | pure_chroma

    # Smooth alpha ramp across the feather zone inside background.
    new_alpha = np.full(dist.shape, 255.0, dtype=np.float32)
    hard_bg = connected_bg & (dist <= tolerance * 1.15)
    soft_bg = connected_bg & (dist > tolerance * 1.15) & (dist < tolerance * 1.15 + feather)
    new_alpha[hard_bg] = 0.0
    if feather > 0:
        new_alpha[soft_bg] = 255.0 * (dist[soft_bg] - tolerance * 1.15) / feather

    # Remove isolated 1-2px speckles outside the main silhouette.
    fg_mask = new_alpha > 20
    fg_mask = ndimage.binary_opening(fg_mask, iterations=1)
    new_alpha = np.where(fg_mask, new_alpha, 0.0)

    # Despill fringe pixels near the edge if backdrop is chroma-green or magenta.
    edge_band = ndimage.binary_dilation(new_alpha == 0, iterations=3) & (new_alpha > 0)
    if is_green_screen:
        limit = np.maximum(r, b) * 0.96
        rgb[:, :, 1] = np.where(edge_band & (g > limit), limit, g)
    elif is_magenta_screen:
        avg_g = g
        rgb[:, :, 0] = np.where(edge_band & (r > avg_g + 30) & (b > avg_g + 30), (r + avg_g) * 0.5, r)
        rgb[:, :, 2] = np.where(edge_band & (r > avg_g + 30) & (b > avg_g + 30), (b + avg_g) * 0.5, b)

    out = np.dstack([np.clip(rgb, 0, 255), np.clip(np.minimum(alpha, new_alpha), 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def crop_to_content(img: Image.Image, alpha_threshold: int = 12) -> Image.Image:
    arr = np.array(img)
    ys, xs = np.where(arr[:, :, 3] > alpha_threshold)
    if len(xs) == 0 or len(ys) == 0:
        return img
    return img.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def fit_sprite(img: Image.Image, target_size: Tuple[int, int], pad_bottom: int, pad_side: int = 24) -> Image.Image:
    tw, th = target_size
    cropped = crop_to_content(img)
    max_w = max(1, tw - pad_side * 2)
    max_h = max(1, th - pad_bottom - pad_side)
    scale = min(max_w / cropped.width, max_h / cropped.height)
    nw = max(1, int(round(cropped.width * scale)))
    nh = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    offset_x = (tw - nw) // 2
    offset_y = th - pad_bottom - nh
    canvas.paste(resized, (offset_x, offset_y), resized)
    return canvas


def fit_icon(img: Image.Image, target_size: Tuple[int, int], padding: int = 18) -> Image.Image:
    tw, th = target_size
    cropped = crop_to_content(img)
    max_w = max(1, tw - padding * 2)
    max_h = max(1, th - padding * 2)
    scale = min(max_w / cropped.width, max_h / cropped.height)
    nw = max(1, int(round(cropped.width * scale)))
    nh = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2), resized)
    return canvas


def fit_background(img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
    tw, th = target_size
    src = img.convert("RGB")
    scale = max(tw / src.width, th / src.height)
    nw = int(round(src.width * scale))
    nh = int(round(src.height * scale))
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return resized.crop((left, top, left + tw, top + th))


def process_file(src_path: Path, dst_path: Path, args: argparse.Namespace) -> None:
    size = parse_size(args.size)
    with Image.open(src_path) as img:
        if args.mode == "background":
            result = fit_background(img, size)
        else:
            rgba = remove_backdrop_rgba(img, args.key_color, args.tolerance, args.feather)
            if args.mode == "sprite":
                result = fit_sprite(rgba, size, pad_bottom=args.pad_bottom, pad_side=args.pad_side)
            else:
                result = fit_icon(rgba, size, padding=args.pad_side)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        result.save(dst_path.with_suffix(".png"), format="PNG", optimize=True)
        print(f"[OK] {src_path.name} -> {dst_path.with_suffix('.png')} ({size[0]}x{size[1]}, {args.mode})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Post-process Blade Pulse 2D art assets.")
    parser.add_argument("--input", required=True, help="Input image file or directory")
    parser.add_argument("--output", required=True, help="Output file or directory")
    parser.add_argument("--mode", choices=["sprite", "icon", "background"], default="sprite")
    parser.add_argument("--size", default="512x512", help="Target WxH, e.g. 512x512 or 1080x1920")
    parser.add_argument("--key-color", default="auto", help="'auto' or hex like '#00FF00'")
    parser.add_argument("--tolerance", type=float, default=55.0, help="Chroma key hard threshold (RGB distance)")
    parser.add_argument("--feather", type=float, default=22.0, help="Soft edge transition width")
    parser.add_argument("--pad-bottom", type=int, default=28, help="Bottom foot-anchor padding for sprite mode")
    parser.add_argument("--pad-side", type=int, default=20, help="Side/outer padding")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)
    valid_exts = {".png", ".jpg", ".jpeg", ".webp"}

    if in_path.is_file():
        target = out_path if out_path.suffix.lower() == ".png" else out_path / in_path.name
        process_file(in_path, target, args)
    elif in_path.is_dir():
        files = sorted(p for p in in_path.iterdir() if p.is_file() and p.suffix.lower() in valid_exts)
        if not files:
            raise SystemExit(f"No image files found in {in_path}")
        for f in files:
            process_file(f, out_path / f.name, args)
    else:
        raise SystemExit(f"Input path does not exist: {in_path}")


if __name__ == "__main__":
    main()
