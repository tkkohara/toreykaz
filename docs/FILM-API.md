# FILM API — handoff spec for building pages in this repo

Everything an agent (or person) needs to build a new page — e.g. a hidden
page — that renders Torey Kohara's FILMS stills as 3D images with movement.
No other context from any prior session is required. Read this top to
bottom before writing code.

- Repo: `tkkohara/toreykaz`, branch `claude/toreykohara-films-3d-trellis-xyfvkz`
- Working reference implementation: **`test/index.html`** (deployed target:
  `toreykohara.com/test`). It is self-contained; view it over HTTP, not `file://`.
- Owner contact/authorship for commits: Torey Kohara.

---

## 1. What exists

```
test/
  index.html            reference page: film cards with 3D movement
  vendor/               self-hosted three.js (no CDN needed for 3D)
    three.module.min.js
    loaders/GLTFLoader.js
    utils/BufferGeometryUtils.js
  img/
    film-01.jpg …       film stills (currently generated placeholders)
    film-01.depth.png …  depth maps, one per still
    film-01.glb         textured 3D relief mesh (demo 3D asset)
tools/
  generate_depth.py     image -> depth map (Depth Anything V2 small, ONNX)
  depth_to_glb.py       image + depth map -> textured relief .glb
  make_placeholders.py  regenerates the placeholder stills + exact depths
README.md               shorter overview of the same system
```

The four current stills are **placeholders** (procedurally generated).
The real FILMS images from toreykohara.com were unreachable from the build
sandbox (see §7). Swap them without code changes beyond the manifest.

## 2. The film manifest ("the API")

Every page is driven by one JS array, `FILMS`, at the top of the page's
`<script>`. Entry schema:

```js
{
  no:    '01',                      // display index (string, shown in red)
  title: 'Film Title',              // display title
  src:   'img/film-01.jpg',         // the still (any aspect; 16:9 displayed)
  depth: 'img/film-01.depth.png',   // OPTIONAL precomputed depth map
  glb:   'img/film-01.glb',         // OPTIONAL true-3D asset (e.g. TRELLIS)
}
```

Resolution order per entry (implemented in `test/index.html`, keep it):

1. **`glb` present** → three.js turntable card: idle swing
   (±~0.3 rad sine), pointer/gyro tilt, hemisphere + directional light,
   camera auto-framed from the asset's bounding sphere.
   *On load failure* → falls through to path 2/3 using `src`.
2. **`depth` present** → WebGL depth-parallax card: fragment shader offsets
   UVs by `(depth - 0.5) * uOffset`; offset = pointer parallax
   (`PARALLAX = 0.035`) + idle Lissajous drift (`IDLE_AMP = 0.011`);
   overscan `ZOOM = 1.08` hides displaced edges; cover-fit handles aspect.
3. **neither** → depth is computed **in the visitor's browser**:
   `onnxruntime-web` (jsdelivr CDN) + quantized Depth Anything V2 small
   (~50 MB, Hugging Face CDN, browser-cached). Constants `ORT_URL`,
   `ORT_WASM`, `MODEL_URL`, `MODEL_SIZE = 518` sit above the shader code.
   *On model failure* → procedural gradient depth + console warning; the
   card still renders and moves.

All movement respects `prefers-reduced-motion` (idle + pointer response
disabled). Cards pause when offscreen (IntersectionObserver) and when the
tab is hidden.

## 3. Asset conventions

**Stills** (`img/*.jpg`): any resolution ≥ ~1600 px wide looks right.

**Depth maps** (`<stem>.depth.png`): grayscale, same aspect as the still,
**white = near, black = far**. Every producer and consumer in this repo
uses that convention — keep it. Slight Gaussian blur (~9 px) on depth edges
is intentional: it prevents tearing in the parallax shader.

**GLB assets** (`<stem>.glb`): standard glTF binary, Y-up, any size — the
viewer auto-centers and auto-frames. TRELLIS Space extractions work as-is.
Keep files ≲ 25 MB for page weight.

## 4. Tools (run from repo root)

```bash
pip install onnxruntime opencv-python-headless numpy trimesh pillow

# depth for every img lacking one (downloads ~50MB model from HF on first run)
python3 tools/generate_depth.py [test/img]

# textured relief GLB from a still + its depth map
python3 tools/depth_to_glb.py test/img/film-01.jpg  # -> test/img/film-01.glb

# regenerate the placeholder stills (only if you need them again)
python3 tools/make_placeholders.py
```

`generate_depth.py` needs open internet (Hugging Face). In a locked-down
sandbox it will fail — rely on in-browser depth (path 3) instead, which runs
on the *visitor's* machine.

## 5. Design language (match it on new pages)

- Paper `#f4efe6`, ink `#141816`, red `#c8202b`; cobalt and mustard as
  rare accents. Stage/canvas background near-black `#101210`.
- Helvetica/Arial, uppercase, tracked-out labels (11–12 px,
  `letter-spacing: .08–.14em`); heavy 3 px rules top/bottom, 1 px hairlines
  between; numbered sections with the number in red.
- One column, `max-width: 1100px`, 16:9 stages, generous vertical rhythm.
- Tone of microcopy: terse, editorial, lowercase-free.

## 6. Hidden-page checklist

- `<meta name="robots" content="noindex">` (test/index.html already has it).
- Don't link it from any public page; pick an unguessable path if it must
  stay quiet (e.g. `/test-<slug>/`), since noindex ≠ secret.
- Keep every asset path relative (`img/…`, `vendor/…`) so the folder works
  at any URL.
- **Deployment is manual**: this repo is not wired to the live domain.
  Copy the page folder (with `img/` and `vendor/`) to the host that serves
  toreykohara.com.

## 7. Environment gotchas (Claude cloud sandbox)

Learned the hard way in the session that built this; they will bite again:

- Network egress is allowlisted: GitHub + package registries (npm, PyPI)
  only. `toreykohara.com`, `huggingface.co`, `*.hf.space`, S3, GDrive,
  GitHub **release assets** and `github.io` are all refused (403 CONNECT).
  `raw.githubusercontent.com` and `git clone` of public repos DO work.
- No GPU. Microsoft TRELLIS (image→3D) cannot run here (needs CUDA,
  ~16 GB VRAM). Get real 3D assets from the TRELLIS demo on Hugging Face
  Spaces in a normal browser, then commit the `.glb` files.
- Verify pages with the preinstalled Chromium:
  Playwright `executable_path` `/opt/pw-browsers/chromium-1194/chrome-linux/chrome`
  (check the suffix with `ls /opt/pw-browsers`), serve the repo with
  `python3 -m http.server`, and intercept the CDN URLs with `page.route()`
  to test the in-browser depth path offline (serve `ort.min.js`/wasm from an
  `npm pack onnxruntime-web` and any tiny ONNX with input
  `pixel_values [1,3,518,518]` → output `predicted_depth [1,518,518]`).
- three.js canvases are WebGL2 with `preserveDrawingBuffer:false`:
  `readPixels` outside the render loop reads black. Compare element
  *screenshots* to assert rendering/movement.
- Git: work on branch `claude/toreykohara-films-3d-trellis-xyfvkz` (or the
  branch the session assigns); never push elsewhere.

## 8. Minimal recipe for a new page

1. Copy `test/index.html` to `<newpage>/index.html`; copy or re-point
   `vendor/` and `img/` (relative paths).
2. Edit the `FILMS` array (§2) — that is the whole content model.
3. Drop in stills; add `.depth.png` via §4 (or let browsers compute);
   add `.glb` for any film that has a TRELLIS asset.
4. Serve over HTTP and verify: 4 things per card — renders non-blank,
   moves idly without input, responds to pointer, status label reads
   `3d asset` / `precomputed depth` / `depth: computed in browser`.
5. Commit, push, deploy the folder manually (§6).
