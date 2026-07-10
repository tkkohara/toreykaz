# toreykohara.com — /test (FILMS in 3D)

`/test` renders the FILMS stills as **depth-parallax 3D images**: each still
gets a per-pixel depth map, and a WebGL shader shifts near pixels more than
far ones — with a slow idle drift plus cursor/gyro response, every image has
a bit of 3D movement.

```
test/
  index.html          the /test page (self-contained, no build step)
  img/
    film-0N.jpg           a film still
    film-0N.depth.png     its depth map (grayscale, white = near)
tools/
  generate_depth.py   precompute depth maps (Depth Anything V2 small, ONNX)
  make_placeholders.py  regenerates the current placeholder stills
```

## How depth works

For each entry in the `FILMS` list in `test/index.html`:

1. **Precomputed** — if `img/<name>.depth.png` exists, it is used directly.
2. **In the browser** — otherwise the page loads `onnxruntime-web` and a
   quantized **Depth Anything V2 small** model (~50 MB, cached by the
   browser) and computes the depth map client-side on first view.
3. **Fallback** — if the model can't load, a soft procedural depth keeps the
   card alive (with a console warning).

Both CDN URLs are constants at the top of the `<script>` in
`test/index.html` if you ever want to self-host the model.

## Swapping in the real FILMS images

The current four stills are **generated placeholders** (see “Build
constraints” below). To use the real ones:

1. Drop the real stills into `test/img/`.
2. Edit the `FILMS` array at the top of the script in `test/index.html`
   (`no`, `title`, `src`, optional `depth`).
3. Optionally precompute depth so visitors skip the in-browser model:
   `pip install onnxruntime opencv-python-headless numpy && python3 tools/generate_depth.py`
4. Deploy the `test/` folder to `toreykohara.com/test`.

## About TRELLIS

The original idea was Microsoft **TRELLIS** (image → full 3D asset). TRELLIS
needs a CUDA GPU with ~16 GB VRAM, so it can't run in this build sandbox —
depth-parallax gives the same felt result (stills with dimensional movement)
and runs anywhere. If you do want true 3D: run the stills through the
TRELLIS demo on Hugging Face Spaces, commit the resulting `.glb` files, and
the page can be extended with a `<model-viewer>` card per film.

## Build constraints (why placeholders)

This page was built in a sandbox whose network policy only allows
github.com and package registries. `toreykohara.com` itself (and every
model-weight host) was unreachable, so the live site could not be cloned and
the real FILMS images could not be fetched. Everything is structured so the
real images drop in with no code changes beyond the `FILMS` list.
