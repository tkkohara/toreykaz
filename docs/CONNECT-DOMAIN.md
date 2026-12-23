# Connecting your built site to the domain

Status of your DNS as of 2026-12-23, checked from this session:

- **toreykohara.com is already on Cloudflare.** It resolves to Cloudflare
  proxy IPs (104.21.35.213 / 172.67.179.227), which means its nameservers
  point at Cloudflare and **all DNS changes happen at dash.cloudflare.com
  → your domain → DNS**, not at your registrar.
- **api.film has no DNS records at all** (nothing to "forget" — it simply
  isn't connected anywhere). Steps for it are at the bottom in case you
  ever want it.

## Step 0 — decide the URL shape

| You want the site at | How it's done |
|---|---|
| `toreykohara.com` (whole domain) | DNS record(s) → your host. **Replaces the current site.** |
| `family.toreykohara.com` (subdomain) | One CNAME record. Current site stays untouched. Easiest. |
| `toreykohara.com/family` (a path) | **DNS cannot point a path.** Either upload the files to whatever hosts toreykohara.com today, or use a Cloudflare Worker route to proxy `/family/*` to the new host. |

## Step 1 — tell your host about the domain

In your hosting dashboard, add the custom domain first (this also tells
you the exact record values to use):

- **Vercel**: Project → Settings → Domains → add `toreykohara.com` or
  `family.toreykohara.com`.
- **Netlify**: Site configuration → Domain management → Add domain.
- **GitHub Pages**: Repo → Settings → Pages → Custom domain.
- **Cloudflare Pages** (easiest since you're already on Cloudflare —
  drag-and-drop the built folder at dash.cloudflare.com → Workers & Pages):
  Custom domains → add; it creates the DNS record for you automatically.
  **Done, skip Step 2.**

## Step 2 — add the record in Cloudflare DNS

dash.cloudflare.com → toreykohara.com → DNS → Records:

| Host | Subdomain (`family`) | Apex (`toreykohara.com`) |
|---|---|---|
| Vercel | CNAME `family` → `cname.vercel-dns.com` | CNAME `@` → `cname.vercel-dns.com` (Cloudflare allows CNAME at apex) |
| Netlify | CNAME `family` → `<yoursite>.netlify.app` | A `@` → `75.2.60.5` |
| GitHub Pages | CNAME `family` → `<username>.github.io` | A `@` → `185.199.108.153`, `.109.153`, `.110.153`, `.111.153` |
| Squarespace/Wix/other | use the values their "connect a domain" panel shows | same |

Replacing the current site at the apex? Delete/replace the existing A or
CNAME record for `@` — and note what it was first, so you can revert.

## Step 3 — the two Cloudflare gotchas

1. **Proxy status (orange vs. gray cloud).** While the host is issuing its
   SSL certificate, set the new record to **DNS only (gray cloud)**. Once
   the host shows the domain as verified/secured, you may switch the cloud
   back to Proxied if you want Cloudflare in front.
2. **SSL/TLS mode.** If the record is Proxied, set SSL/TLS → **Full
   (strict)** in Cloudflare. "Flexible" causes redirect loops with
   Vercel/Netlify/Pages.

Propagation on Cloudflare is minutes. Check with your host's dashboard
("domain verified") and by opening the URL in a private window.

## If the site should live at toreykohara.com/family (path)

1. Find out what hosts toreykohara.com today (whoever built/manages it —
   it's hidden behind Cloudflare's proxy so I can't see it from here).
   If it's a static host, upload the built site as a `family/` folder.
2. Or keep the new site on its own host and add a Cloudflare Worker route
   `toreykohara.com/family*` that fetches from it. More moving parts;
   only worth it if you can't touch the current host.

## api.film (only if you ever use it)

The domain has no DNS yet. At the registrar where you bought it:
either point its nameservers at Cloudflare (add it as a new site in your
Cloudflare account, free plan is fine) and then follow Steps 1–3 above,
or add the host's A/CNAME records directly in the registrar's own DNS
panel using the same values as the table in Step 2.
