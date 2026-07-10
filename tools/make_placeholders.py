#!/usr/bin/env python3
"""Render placeholder film stills with exact per-pixel depth maps.

These stand in for the FILMS images on toreykohara.com (unreachable from
the build sandbox). Each scene is composed back-to-front from silhouette
layers, so the depth map is exact: white = near, black = far, matching
the convention of test/index.html and tools/generate_depth.py.

Usage: python3 tools/make_placeholders.py [outdir]   (default: test/img)
"""
import os
import sys

import cv2
import numpy as np

W, H = 1600, 900

# palette pulled from the site's editorial scheme
PAPER = (230, 239, 244)     # warm paper (BGR)
INK = (26, 24, 20)          # ink black
RED = (43, 32, 200)         # PMS-185-ish red
COBALT = (160, 82, 0)       # cobalt blue
MUSTARD = (32, 168, 216)    # mustard


def canvas(top, bottom):
    """Vertical gradient background."""
    t = np.linspace(0.0, 1.0, H)[:, None, None]
    img = (1 - t) * np.array(top, float) + t * np.array(bottom, float)
    return np.broadcast_to(img, (H, W, 3)).copy()


def haze(color, amount):
    """Blend a layer color toward paper to fake atmospheric distance."""
    c = np.array(color, float)
    p = np.array(PAPER, float)
    return tuple((c * (1 - amount) + p * amount).astype(int).tolist())


def ridge_mask(y_base, roughness, seed, sharp=140):
    """Boolean mask of a horizontal silhouette ridge across the frame."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, np.pi * 2, W)
    y = np.full(W, float(y_base))
    for octave in range(1, 6):
        y += (roughness / octave) * np.sin(
            x * octave * rng.uniform(0.7, 1.6) + rng.uniform(0, 9)
        )
    y += rng.normal(0, roughness * 0.02, W)
    y = cv2.GaussianBlur(y.reshape(1, -1), (sharp | 1, 1), 0).ravel()
    rows = np.arange(H)[:, None]
    return rows >= y[None, :]


def paint(img, depth, mask, color, z):
    img[mask] = color
    depth[mask] = z


def grain_and_save(img, depth, name, outdir, seed):
    rng = np.random.default_rng(seed)
    g = rng.normal(0, 5.5, (H, W, 1))
    img = np.clip(img + g, 0, 255).astype(np.uint8)
    # gentle vignette, filmic
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1 - 0.18 * np.clip(r - 0.55, 0, None) ** 2, 0, 1)[..., None]
    img = (img * v).astype(np.uint8)
    # slight blur on depth edges avoids tearing in the parallax shader
    d8 = (np.clip(depth, 0, 1) * 255).astype(np.uint8)
    d8 = cv2.GaussianBlur(d8, (9, 9), 0)
    cv2.imwrite(os.path.join(outdir, f"{name}.jpg"), img,
                [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(os.path.join(outdir, f"{name}.depth.png"), d8)
    print(f"wrote {name}.jpg + {name}.depth.png")


def scene_dunes(outdir):
    img = canvas(haze(MUSTARD, 0.75), haze(MUSTARD, 0.35))
    depth = np.zeros((H, W), float)
    # sun
    cv2.circle(img, (int(W * 0.62), int(H * 0.30)), 95, RED, -1)
    layers = [
        (0.48, 26, 11, 0.18), (0.58, 34, 22, 0.36),
        (0.68, 40, 33, 0.55), (0.80, 48, 44, 0.75), (0.92, 60, 55, 0.93),
    ]
    for base, rough, seed, z in layers:
        m = ridge_mask(H * base, rough, seed)
        paint(img, depth, m, haze(INK, (1 - z) * 0.75), z)
    grain_and_save(img, depth, "film-01", outdir, 1)


def scene_ridge(outdir):
    img = canvas(haze(COBALT, 0.8), haze(COBALT, 0.45))
    depth = np.zeros((H, W), float)
    cv2.circle(img, (int(W * 0.24), int(H * 0.22)), 60, PAPER, -1)
    layers = [
        (0.42, 70, 101, 0.15), (0.52, 85, 102, 0.33),
        (0.64, 95, 103, 0.52), (0.78, 105, 104, 0.72), (0.94, 90, 105, 0.92),
    ]
    for base, rough, seed, z in layers:
        m = ridge_mask(H * base, rough, seed, sharp=60)
        paint(img, depth, m, haze((70, 45, 25), (1 - z) * 0.8), z)
    grain_and_save(img, depth, "film-02", outdir, 2)


def scene_corridor(outdir):
    """One-point perspective corridor with true 1/z depth."""
    img = canvas(haze(INK, 0.9), haze(INK, 0.85))
    depth = np.zeros((H, W), float)
    cx, cy = W // 2, int(H * 0.52)
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - cx) / (W / 2)
    dy = (yy - cy) / (H / 2)
    ad, aY = np.abs(dx), np.abs(dy)
    wall = ad >= aY          # side walls vs floor/ceiling
    t = np.maximum(ad, aY)   # 0 at vanishing point -> 1 at frame edge
    z = np.clip(t, 0.02, 1.0)
    depth[:] = z
    shade_wall = (np.array(haze(INK, 0.25), float)[None, None, :]
                  * (0.45 + 0.55 * z[..., None]))
    shade_floor = (np.array(haze(INK, 0.5), float)[None, None, :]
                   * (0.35 + 0.65 * z[..., None]))
    img = np.where(wall[..., None], shade_wall, shade_floor)
    # light slots on the right wall, spaced in perspective
    for k in range(1, 7):
        tz = k / 7.0
        x0 = int(cx + tz * (W - cx) * 0.96)
        y0 = int(cy - tz * cy * 0.72)
        y1 = int(cy + tz * (H - cy) * 0.55)
        cv2.rectangle(img, (x0, y0), (min(x0 + int(10 + 26 * tz), W - 1), y1),
                      MUSTARD, -1)
    # red door at the vanishing point (far)
    dw, dh = 46, 84
    cv2.rectangle(img, (cx - dw // 2, cy - dh), (cx + dw // 2, cy), RED, -1)
    depth[cy - dh:cy, cx - dw // 2:cx + dw // 2] = 0.02
    grain_and_save(img, depth, "film-03", outdir, 3)


def scene_breakers(outdir):
    img = canvas(haze(RED, 0.82), haze(RED, 0.55))
    depth = np.zeros((H, W), float)
    cv2.circle(img, (int(W * 0.5), int(H * 0.34)), 110, haze(RED, 0.2), -1)
    # sea bands from horizon forward
    horizon = int(H * 0.45)
    m = np.zeros((H, W), bool)
    m[horizon:] = True
    paint(img, depth, m, haze(COBALT, 0.55), 0.12)
    bands = [(0.52, 0.30, 106), (0.62, 0.48, 107), (0.74, 0.68, 108),
             (0.88, 0.90, 109)]
    for base, z, seed in bands:
        mb = ridge_mask(H * base, 14, seed, sharp=40)
        paint(img, depth, mb, haze(COBALT, (1 - z) * 0.5), z)
    # foreground rocks
    for rx, rz, seed in ((0.16, 0.97, 110), (0.86, 0.94, 111)):
        rng = np.random.default_rng(seed)
        pts = np.array([[int(W * rx + rng.uniform(-1, 1) * 150),
                         int(H * 0.98 - abs(rng.normal(0, 1)) * 150)]
                        for _ in range(9)] +
                       [[int(W * rx - 190), H], [int(W * rx + 190), H]])
        hull = cv2.convexHull(pts)
        mr = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(mr, hull, 1)
        paint(img, depth, mr.astype(bool), INK, rz)
    grain_and_save(img, depth, "film-04", outdir, 4)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "test", "img")
    os.makedirs(out, exist_ok=True)
    scene_dunes(out)
    scene_ridge(out)
    scene_corridor(out)
    scene_breakers(out)
