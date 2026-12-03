# First Monarch Valet website (static rebuild)

Plain HTML pages Google can read, built from the client's own content and photos.

- `build.py` — the whole site: settings, wording and page templates. Edit, then run `python3 build.py`.
- `dist/` — the production site. Upload this folder.
- `preview/` — the same pages with relative links; open `preview/index.html` in a browser.
- `src/` — logo, photos, icons; `src/ASSET-SOURCES.txt` maps each to the original on his site.
- `PENDING.md` — what still needs an answer or setup before launch.

## Deploy (when approved)
1. Give the existing Bolt app its own address and put it in `_redirects` in place of BOLT_APP_ORIGIN (see PENDING.md item 7). Test a ticket link and /admin through it.
2. Create a new Netlify site (not the existing Bolt one) and drag in `dist/`.
3. Check the Netlify preview URL: every page, the form, /ticket/... and /admin proxying.
4. Point firstmonarchvalet.com at the new site in GoDaddy DNS.
5. Verify the domain in Google Search Console and submit https://firstmonarchvalet.com/sitemap.xml.
6. Update both Google Business Profiles' website links if needed.
