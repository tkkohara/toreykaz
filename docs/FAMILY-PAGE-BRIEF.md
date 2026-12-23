# /family — build brief for a hidden page at toreykohara.com/family

A complete, standalone brief. An agent with only this repo and this file
should be able to build the page. Read `docs/FILM-API.md` for the deep
mechanics of the card engine; this brief says what to build and the rules.

- Repo: `tkkohara/toreykaz` — work on the session's assigned `claude/…`
  branch (do not push elsewhere).
- Deliverable: `family/index.html` (+ its assets), deployable by copying
  the folder to the host that serves toreykohara.com. Deployment is
  manual; this repo is not wired to the live domain.

## 1. What the page is

A quiet, hidden page of family photographs rendered as 3D images with a
bit of movement — the same depth-parallax treatment as the FILMS cards:
each photo gets per-pixel depth and a WebGL shader that shifts near pixels
more than far ones, with slow idle drift and cursor/tilt response.

It is personal, not a portfolio. One visitor at a time, probably on a
phone, probably family.

## 2. Hard requirements

1. **Completely separate page.** It must look and behave NOTHING like the
   main toreykohara.com site or the `/test` page. Do not reuse: the warm
   paper `#f4efe6` background, ink `#141816` + red `#c8202b` palette, the
   Helvetica all-caps letterspaced editorial system, 3px rules/hairlines,
   numbered-index headers, the 16:9 bordered "stage" cards, or the
   masthead/footer layout. If a design choice would make someone think
   "same site", change it.
2. **Reuse the invisible machinery, not the look.** The photo manifest
   (`FILMS`-style array — rename it `PHOTOS`), the parallax shader, the
   in-browser depth pipeline, and `test/vendor/` three.js may be reused
   freely — they carry no visual identity. Copy code out of
   `test/index.html`; do not link `/family` to `/test` or share CSS.
3. **Hidden.** `<meta name="robots" content="noindex">`; no links to or
   from any other page on the domain; no analytics, no share buttons, no
   external fonts or trackers that leak the URL via referrer (vendored
   assets and relative paths only — the existing `vendor/` copy pattern).
   Do NOT add a robots.txt rule (it would advertise the path). noindex ≠
   secret: anyone with the URL can see it.
4. **Private photos stay in the repo only if the owner puts them there.**
   Build with 2–4 neutral placeholder images (reuse `tools/make_placeholders.py`
   output or generate new ones); leave the manifest trivially editable so
   real family photos drop in later. Never fetch images from anywhere.

## 3. Suggested direction (agent's call within rule 1)

Opposite temperature to the main site: near-black or very dark ground,
soft warm grays, no red; lowercase or sentence case; a serif or humanist
face via system stack (e.g. Georgia/Charter); no rules or numbering —
just photographs floating with generous dark space; captions small and
quiet, maybe a first name and a year. Single column, full-bleed-ish
images (not 16:9 crops — honor each photo's own aspect ratio; portrait
orientation must look right on a phone). Motion even gentler than /test:
roughly half the parallax and idle amplitude (`PARALLAX ≈ 0.02`,
`IDLE_AMP ≈ 0.006`). Respect `prefers-reduced-motion`.

## 4. How the photos get depth (already solved — don't reinvent)

Per manifest entry, in priority order (engine in `test/index.html` §2–3 of
`docs/FILM-API.md`):

1. `depth: '<stem>.depth.png'` present (grayscale, **white = near**) →
   used directly. Precompute with `python3 tools/generate_depth.py family/img`
   on a machine with open internet.
2. No depth file → computed in the visitor's browser (onnxruntime-web +
   Depth Anything V2 small from CDNs; constants at the top of the script).
   This is the expected path for family snapshots — it needs nothing but
   the JPG. First view costs a ~50 MB cached model download; fine here.
3. Model unreachable → procedural fallback keeps the photo visible and
   gently moving.

Family photos of people work well with Depth Anything — faces and figures
separate cleanly from backgrounds. `glb` entries are supported too but are
not expected on this page.

## 5. Build steps

1. `mkdir family` ; create `family/index.html` by copying the script
   machinery from `test/index.html` and writing entirely new markup/CSS
   per §2–3. Copy `test/vendor/` → `family/vendor/` only if you keep GLB
   support; otherwise drop the module script and importmap entirely
   (smaller and simpler — recommended).
2. Manifest: `PHOTOS = [{title:'…', src:'img/01.jpg', depth:'img/01.depth.png'?}, …]`
   with placeholder images in `family/img/`.
3. Keep every path relative so the folder works at any URL.
4. Verify headless (recipe in `docs/FILM-API.md` §7): serve repo root with
   `python3 -m http.server`, Playwright on the preinstalled Chromium
   (`/opt/pw-browsers/chromium-*/chrome-linux/chrome`), assert per card:
   renders non-blank, idles without input, responds to pointer, and the
   no-depth entry reaches "computed in browser" when the CDNs are stubbed
   via `page.route()` (tiny ONNX: in `pixel_values [1,3,518,518]`, out
   `predicted_depth [1,518,518]`). Also screenshot at a phone viewport
   (390×844) — this page's primary audience is mobile.
5. Commit + push the assigned `claude/…` branch.

## 6. Definition of done

- [ ] `family/index.html` + assets exist, all paths relative
- [ ] Shares zero visual identity with toreykohara.com / `/test` (rule 1 list)
- [ ] noindex, unlinked, no external requests except the two depth CDNs
- [ ] Placeholder photos in place; real-photo swap = drop files + edit `PHOTOS`
- [ ] Headless checks pass on desktop and 390×844; reduced-motion honored
- [ ] Pushed; deploy note stated in the final report (manual copy to host)
