# Connect toreykohara.com to this site

The site is this repo (`tkkohara/toreykaz`, branch
`claude/toreykohara-films-3d-trellis-xyfvkz`). It is not hosted anywhere
yet. Host it with GitHub Pages (free, serves this repo directly), then
point the domain at it. Two facts verified in advance:

- The repo is public with a root `index.html` (landing) and the 3D films
  page at `/test/` — ready to serve as-is.
- toreykohara.com's DNS is managed in **Cloudflare** (it resolves to
  Cloudflare proxy IPs), so the DNS edits below happen at
  dash.cloudflare.com, not at the registrar.

> Heads-up: step 2 repoints the domain — whatever toreykohara.com serves
> today stops being reachable there. Note the existing DNS records before
> deleting them so you can revert.

## 1. Turn on GitHub Pages (~3 clicks)

github.com/tkkohara/toreykaz → **Settings → Pages**:

1. Source: **Deploy from a branch**.
2. Branch: **claude/toreykohara-films-3d-trellis-xyfvkz**, folder **/ (root)** → Save.
3. Wait ~1 minute; the page shows "Your site is live at
   https://tkkohara.github.io/toreykaz/". Open it and check `/test/` works.
4. Still in Settings → Pages, set **Custom domain: toreykohara.com** →
   Save. (GitHub commits a `CNAME` file to the branch — that's expected.)

## 2. Add the DNS records in Cloudflare

dash.cloudflare.com → toreykohara.com → **DNS → Records**. Remove the
existing `A`/`AAAA`/`CNAME` records for `@` (and `www` if present), then add:

| Type | Name | Value | Proxy |
|------|------|-------|-------|
| A | @ | 185.199.108.153 | DNS only (gray) |
| A | @ | 185.199.109.153 | DNS only (gray) |
| A | @ | 185.199.110.153 | DNS only (gray) |
| A | @ | 185.199.111.153 | DNS only (gray) |
| CNAME | www | tkkohara.github.io | DNS only (gray) |

Keep them **DNS only** (gray cloud) until HTTPS works — GitHub can't issue
its certificate through Cloudflare's proxy.

## 3. Finish HTTPS

Back in GitHub Settings → Pages: when the custom domain shows a green
check, tick **Enforce HTTPS** (appears once the certificate is issued —
up to ~15 min). Done: the site is live at

- https://toreykohara.com — landing page
- https://toreykohara.com/test/ — the 3D films page (noindex, unlinked)

Optional afterwards: switch the Cloudflare records to Proxied (orange)
with SSL/TLS mode **Full (strict)** if you want Cloudflare's CDN in
front; plain DNS-only also works fine.

## 4. Optional hardening

- GitHub → Settings → Pages → **Verified domains**: verify toreykohara.com
  (one TXT record in Cloudflare) so nobody else can claim it on Pages.
- Later, to serve from the default branch instead of the long claude/…
  branch: merge this branch into the default one and flip the Pages
  branch selector.

## Troubleshooting

- "DNS check unsuccessful" in GitHub → records still Proxied (orange) or
  old records left behind; make them DNS only and wait a few minutes.
- Redirect loop → Cloudflare proxy on with SSL mode "Flexible"; use
  DNS-only, or Proxied + Full (strict).
- Root shows README or 404 → Pages folder must be **/ (root)** and the
  branch must contain `index.html` and `.nojekyll` (both are committed).
