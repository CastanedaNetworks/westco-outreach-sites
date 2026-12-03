# First Monarch Valet website (static rebuild)

Plain HTML pages Google can read, built from the client's own content and photos.

- `build.py` — the whole site: settings, wording and page templates. Edit, then run `python3 build.py`.
- `dist/` — the production site. Upload this folder.
- `preview/` — the same pages with relative links; open `preview/index.html` in a browser.
- `src/` — logo, photos, icons; `src/ASSET-SOURCES.txt` maps each to the original on his site.
- `PENDING.md` — what still needs an answer or setup before launch.

## Hosting (live since 2026-12-03)
- S3 bucket `firstmonarchvalet-site` behind CloudFront `E3PQ6PZUHBT9MN`; DNS in Route 53 (nameservers switched at GoDaddy).
- CloudFront function `firstmonarchvalet-router`: www -> bare domain, `/about` -> `/about/`, `/about/` -> `/about/index.html`.
- To publish a change: edit `build.py`, then run `./deploy.sh` from this folder.
- Search Console: `sc-domain:firstmonarchvalet.com`, sitemap submitted.
- His Bolt ticket/SMS app is not in use. When he starts using it, give it its own subdomain (e.g. app.firstmonarchvalet.com) and add its SMS sections back to the Privacy and Terms pages.
