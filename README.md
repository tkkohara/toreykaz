# toreykaz — Films & Scripts

A one-page portfolio site for Torey Kohara in the style of
[searchingforutopian.living](https://searchingforutopian.living/):
1960s-modernist editorial — warm paper, ink-black grotesque type, poppy-red /
cobalt / mustard accents, thick rules, numbered index, ticker marquees.

## What's here

- `index.html` — the entire site. Self-contained: no libraries, no build step.
  Only external dependency is Google Fonts (Archivo + Courier Prime), with
  system fallbacks.

## Sections

1. **The Films** — numbered index of the documentary and commercial years,
   plus a client grid and awards strip.
2. **The Scripts** — screenplay-cover cards (MV3 · Eluna City, features &
   pilots, the next one) with rubber-stamp status marks.
3. **The Short Version** — brief bio and quick facts.

## Editing

All copy is plain HTML in `index.html`. Film rows live in `#films .index`,
script covers in `#scripts .covers`, bio in `#about`.
