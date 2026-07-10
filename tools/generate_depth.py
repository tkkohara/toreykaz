#!/usr/bin/env python3
"""Precompute depth maps for the /test parallax page.

For every image in test/img/ (jpg/png/webp) without a matching
<name>.depth.png, run Depth Anything V2 small (quantized ONNX) and write
one. The /test page uses these directly and skips in-browser inference.

Run this on a machine with open internet (it fetches the ~50 MB model
from Hugging Face on first use):

    pip install onnxruntime opencv-python-headless numpy
    python3 tools/generate_depth.py [image_dir]

Convention: depth PNGs are grayscale, white = near, black = far —
the same convention test/index.html and make_placeholders.py use.
"""
import os
import sys
import urllib.request

import cv2
import numpy as np
import onnxruntime as ort

MODEL_URL = ("https://huggingface.co/onnx-community/depth-anything-v2-small/"
             "resolve/main/onnx/model_quantized.onnx")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "depth_anything_v2_small_q.onnx")
SIZE = 518
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)


def get_session():
    if not os.path.exists(MODEL_PATH):
        print(f"downloading model -> {MODEL_PATH}")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    return ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])


def depth_for(session, path):
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError(f"unreadable image: {path}")
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    inp = cv2.resize(rgb, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    inp = ((inp - MEAN) / STD).transpose(2, 0, 1)[None]
    out = session.run(None, {session.get_inputs()[0].name: inp})[0]
    d = np.squeeze(out).astype(np.float32)          # high = near
    d = (d - d.min()) / (d.ptp() or 1.0)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = cv2.GaussianBlur(d, (9, 9), 0)              # soften edges for parallax
    return (np.clip(d, 0, 1) * 255).astype(np.uint8)


def main():
    img_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "..", "test", "img")
    exts = (".jpg", ".jpeg", ".png", ".webp")
    todo = [f for f in sorted(os.listdir(img_dir))
            if f.lower().endswith(exts)
            and not f.endswith(".depth.png")
            and not os.path.exists(os.path.join(
                img_dir, os.path.splitext(f)[0] + ".depth.png"))]
    if not todo:
        print("nothing to do — every image already has a .depth.png")
        return
    session = get_session()
    for f in todo:
        src = os.path.join(img_dir, f)
        dst = os.path.join(img_dir, os.path.splitext(f)[0] + ".depth.png")
        cv2.imwrite(dst, depth_for(session, src))
        print(f"{f} -> {os.path.basename(dst)}")


if __name__ == "__main__":
    main()
