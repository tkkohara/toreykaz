# toreykohara.com — /test (FILMS in 3D)

`/test` renders the FILMS stills as **depth-parallax 3D images**: each still
gets a per-pixel depth map, and a WebGL shader shifts near pixels more than
far ones — with a slow idle drift plus cursor/gyro response, every image has
a bit of 3D movement.

```
test/
  index.html          the /test page (no build step, no CDN needed for 3D)
  vendor/             self-hosted three.js + GLTFLoader
  img/
    film-0N.jpg           a film still
    film-0N.depth.png     its depth map (grayscale, white = near)
    film-0N.glb           optional true-3D asset (e.g. TRELLIS output)
tools/
  generate_depth.py   precompute depth maps (Depth Anything V2 small, ONNX)
  depth_to_glb.py     image + depth map -> textured 3D relief .glb
  make_placeholders.py  regenerates the current placeholder stills
```

## How each film card works

For each entry in the `FILMS` list in `test/index.html`, in priority order:

1. **3D asset** — if the entry has `glb`, the asset renders on a slow
   turntable (idle swing + pointer/gyro tilt) via self-hosted three.js.
   Film 01 currently demos this with a relief mesh built from its depth map.
2. **Precomputed depth** — if `img/<name>.depth.png` exists, the WebGL
   depth-parallax shader uses it directly.
3. **In the browser** — otherwise the page loads `onnxruntime-web` and a
   quantized **Depth Anything V2 small** model (~50 MB, cached by the
   browser) and computes the depth map client-side on first view.
4. **Fallback** — a failed `.glb` falls back to the parallax card; a failed
   model load falls back to procedural depth (with console warnings).

## Getting real TRELLIS 3D assets

On any machine with a normal browser (no GPU needed on your side):

1. Open the TRELLIS demo on Hugging Face Spaces
   (huggingface.co/spaces/trellis-community/TRELLIS or microsoft's official
   space) — free, sign-in may be required for GPU quota.
2. Upload a film still, generate, and download the **GLB** extraction.
3. Save it as `test/img/film-0N.glb`, add `glb:'img/film-0N.glb'` to that
   film's entry in `test/index.html`, commit, push. Nothing else changes.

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
