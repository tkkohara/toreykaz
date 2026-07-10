# toreykaz — The Story So Far

A standalone, scroll-driven 3D story page for toreykohara.com. Scrolling spins
a glowing central spine; each vertebra is a chapter of the story — films first,
then scripts.

## What's here

- `story/index.html` — the entire page. Self-contained: CSS 3D + canvas, no
  libraries, no build step. The only external dependency is the Archivo font
  from Google Fonts (falls back to system sans if unavailable).

## Deploying without touching the main site

Copy the `story/` folder into the web root of toreykohara.com so the page
lives at `toreykohara.com/story/`. Nothing else on the site is referenced or
modified — the page only links back to `/`.

## Editing the copy

All story text lives in the `CHAPTERS` array near the top of the script in
`story/index.html` — one entry per vertebra (card title, role, quip, and the
narration paragraph). Edit freely; no build step required.

## Debug / deep links

Append `#t=3` (any number, fractional ok) to pin the spine at a chapter
without scrolling — useful for screenshots and QA.
