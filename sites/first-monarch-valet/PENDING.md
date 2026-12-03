# Open items before launch

Each item is marked in the code with PENDING. Change it in the CONFIG / AREAS section of build.py and run `python3 build.py`.

## Needs the client's answer
1. **Main phone number.** The site uses (805) 410-3997, the number on his current website. His main Google profile shows a different number. Pick one and use it everywhere (site, both Google profiles, Yelp).
2. **Target cities.** Area pages are built for the six regions his site lists today. Confirm or trim, and give any local venues/events he has worked in each, so the pages get unique local detail.
3. **DTLA location.** The second Google profile (W 8th St, Los Angeles) is not mentioned on the site. If it is real, add a Downtown LA page and its address; if not, it should be removed or merged.
4. **Public address.** Schema has no street address. Add one only if he wants it shown.
5. **Partner logos.** Morton's, Rose Bowl Game, Palm Restaurant, Lawd Golf, Picazo Events, Fogo de Chão are shown as "Trusted Partners", as on his current site. Confirm he may still show them.
6. **Stats and history.** "10+ years", "500+ events", "50K+ vehicles", "100% satisfaction" and "founded over a decade ago" are copied from his About page. Confirm they are accurate.

7a. **Diamond Bar.** The LA County page, the schema (city only) and the GBP description draft say he is based in Diamond Bar, the city on his Google profile. Confirm; and whether customers ever visit 1687 Cliffbranch Dr (if not, hide it on Google and set a service area).
7b. **FAQ numbers.** The FAQ avoids prices and insurance amounts. Ask for a typical price range and his coverage amount; competitors publish both.

## Needs setup (Louis)
7. **Ticket / SMS / admin app.** The current domain also runs his valet ticket app (customer SMS ticket links, admin and employee logins, SMS consent and legal pages). Before the domain moves, give that app its own address (for example app.firstmonarchvalet.com) and put it in place of BOLT_APP_ORIGIN in `_redirects` (and in build.py), so those links keep working.
8. **Contact form key.** Paste the public Supabase anon key from the current site build into `supabase_anon_key` in build.py so quote requests also land in his existing inquiries table. Without it, the form still sends to his Make.com webhook.
9. **Original photos.** Run `tools/fetch-original-assets.sh` to swap the screen captures for his original files.

## Not carried over
- Service-area map image. (The drone hero video was restored on 2026-12-03; ask him for the original full-resolution file, since the web copy is only 492px wide.)
- Review and SMS screenshot pages stay on the app (proxied).
- Spanish version (his site has one; can be added as /es/ pages later).
- Privacy policy lists info@firstmonarchvalet.com, which is not his working address.
- Yelp listing is still under the old business name.
