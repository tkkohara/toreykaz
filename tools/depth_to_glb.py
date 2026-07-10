#!/usr/bin/env python3
"""Convert an image + depth map into a textured 3D relief GLB.

Builds a plane grid, displaces each vertex toward the camera by its depth
(white = near, matching the repo convention), textures it with the image,
and writes a .glb the /test page can show on a turntable card. A stand-in
for TRELLIS output until real image-to-3D assets are generated.

Usage:
    python3 tools/depth_to_glb.py test/img/film-01.jpg \
        [test/img/film-01.depth.png] [out.glb]

Depth defaults to <image>.depth.png; output defaults to <image>.glb.
"""
import os
import sys

import numpy as np
import trimesh
from PIL import Image

GRID_W = 220          # vertex columns (rows follow aspect ratio)
RELIEF = 0.22         # displacement as a fraction of mesh width


def build(image_path, depth_path, out_path):
    img = Image.open(image_path).convert('RGB')
    depth = np.asarray(
        Image.open(depth_path).convert('L').resize(img.size, Image.BILINEAR),
        dtype=np.float32) / 255.0

    aspect = img.height / img.width
    gw = GRID_W
    gh = max(2, int(round(gw * aspect)))
    d = np.asarray(Image.fromarray((depth * 255).astype(np.uint8))
                   .resize((gw, gh), Image.BILINEAR), np.float32) / 255.0

    xs = np.linspace(-0.5, 0.5, gw)
    ys = np.linspace(aspect / 2, -aspect / 2, gh)   # +y up, image top first
    xx, yy = np.meshgrid(xs, ys)
    zz = d * RELIEF
    verts = np.column_stack([xx.ravel(), yy.ravel(), zz.ravel()])

    idx = np.arange(gw * gh).reshape(gh, gw)
    a, b = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel()
    c, e = idx[1:, :-1].ravel(), idx[1:, 1:].ravel()
    faces = np.concatenate([np.column_stack([a, c, b]),
                            np.column_stack([b, c, e])])

    u = (xx.ravel() + 0.5)
    v = 1.0 - (yy.ravel() - ys[-1]) / (ys[0] - ys[-1])
    uv = np.column_stack([u, 1.0 - v])

    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    mesh.visual = trimesh.visual.TextureVisuals(
        uv=uv,
        material=trimesh.visual.material.PBRMaterial(
            baseColorTexture=img, metallicFactor=0.0, roughnessFactor=0.9))
    mesh.export(out_path)
    print(f"{out_path}: {len(verts)} verts, {len(faces)} tris, "
          f"{os.path.getsize(out_path)/1e6:.1f} MB")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    image = sys.argv[1]
    stem = os.path.splitext(image)[0]
    depth = sys.argv[2] if len(sys.argv) > 2 else stem + '.depth.png'
    out = sys.argv[3] if len(sys.argv) > 3 else stem + '.glb'
    build(image, depth, out)
