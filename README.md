# toreykaz — The Story So Far

A standalone story page for toreykohara.com, styled after
[searchingforutopian.living](https://searchingforutopian.living/) —
retro-modernist editorial scroll: cream paper, ink-black grotesque type,
poppy-red accents, numbered chapters, ticker marquees.

## What's here

- `story/index.html` — the entire page. Self-contained: all CSS and JS are
  inline, the only external dependency is the Archivo font from Google Fonts.

## Deploying without touching the main site

Copy the `story/` folder into the web root of toreykohara.com so the page
lives at `toreykohara.com/story/`. Nothing else on the site is referenced or
modified — the page only links back to `/`.

## Editing the copy

All text lives in plain HTML in `story/index.html`, organized by chapter
(`#ch1` … `#ch6`). Change any wording freely; no build step required.
