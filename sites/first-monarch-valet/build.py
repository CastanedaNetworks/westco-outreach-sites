#!/usr/bin/env python3
"""
First Monarch Valet static site builder.

Run:  python3 build.py
Out:  dist/     -> the production site (upload this folder to the new host)
      preview/  -> same pages with relative links, for opening locally

All wording comes from the client's current site (firstmonarchvalet.com, Dec 2026).
Anything marked PENDING depends on an answer from the client. Change it in CONFIG
below and run the script again; every page updates.
"""
import json, os, shutil, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")

# --------------------------------------------------------------------------
# CONFIG (edit here)
# --------------------------------------------------------------------------
CONFIG = {
    "site_url": "https://firstmonarchvalet.com",
    "name": "First Monarch Valet",
    # Official number, confirmed by the client 2026-12-03 (his Google profile must match).
    "phone_display": "(805) 410-3997",
    "phone_tel": "+18054103997",
    "email": "info.firstmonarchvalet@gmail.com",
    "instagram": "https://www.instagram.com/firstmonarchvalet/",
    # Yelp listing still uses the old business name; kept in the footer as on his site, left out of schema.
    "yelp": "https://www.yelp.com/biz/first-class-valet-attendants-simi-valley-3",
    # Google review link from his current /review page.
    "google_review": "https://maps.app.goo.gl/MWGVZ89cDf1ZteUs7",
    # Contact form: same destinations his current site uses.
    "make_webhook": "https://hook.us2.make.com/jp81bnbqy34y5wbx4r0a79onqerbbyya",
    # Backup copy of every quote request, emailed through SES (lambda/quote_mailer.py, us-west-2).
    "quote_mailer": "https://wgori5g524mv2sgnkkdc22hlye0nhftz.lambda-url.us-west-2.on.aws/",
    # GA4 property 567160833 (CastanedaNetworks account). Key events: generate_lead, click_to_call.
    "ga_id": "G-75J2S08S3C",
    # IndexNow key (Bing, Yandex, etc.); served at /<key>.txt. Ping after deploys: see deploy.sh.
    "indexnow_key": "53052f8122d74e449f986fa8d693299d",
    "supabase_url": "https://inlmkdmladajhlrprfse.supabase.co",
    "supabase_anon_key": "",  # PENDING: paste the public anon key from the current site build before launch (see README)
    "footer_area": "LA County, Orange County, San Diego & Las Vegas",
    "hours_note": "Mon-Sun, 24/7",
    "office_hours": "Office: Monday - Friday, 9:00 AM - 6:00 PM",
}

# Fonts are self-hosted from src/fonts (latin subsets of the Google Fonts variable files).

# --------------------------------------------------------------------------
# CONTENT (his wording)
# --------------------------------------------------------------------------
PHOTOS = {
    "golf":     ("team-01-private-event-golf-cart", "First Monarch Valet private event valet station with golf cart shuttle", 1052, 774),
    "entrance": ("team-02-private-event-entrance", "Private event complimentary valet sign and umbrella at a residence", 600, 784),
    "eastangel":("team-03-the-east-angel-event", "First Monarch Valet station at an event at The East Angel", 598, 784),
    "gated":    ("team-04-gated-estate-valet", "Valet attendant at a gated estate private event", 604, 784),
    "attend":   ("team-05-valet-attendants", "Two First Monarch Valet attendants in uniform at the valet stand", 614, 784),
    "evening":  ("team-06-evening-residential-event", "Evening residential event with valet-parked luxury vehicles", 598, 784),
    "lot":      ("team-07-corporate-lot-valet", "First Monarch Valet attendants managing a large event parking lot", 602, 784),
    "quince":   ("team-08-quinceanera-red-carpet", "Valet service at a quinceañera with red carpet arrival", 596, 784),
    "estate":   ("team-09-estate-red-carpet-arrival", "Valet team at an estate entrance with red carpet arrival", 598, 784),
}

FEATURES = [
    ("Fully Insured", "Your vehicle is protected with comprehensive insurance coverage"),
    ("Professional Staff", "Trained and vetted professionals handle your vehicle with care"),
    ("24/7 Availability", "Available around the clock for your convenience"),
    ("Premium Service", "Luxury treatment for you and your vehicle"),
]

APART = [
    ("True Luxury Experience", "Every interaction is refined, from the initial greeting to the final vehicle return."),
    ("Professionally Trained Staff", "Well-presented attendants focused on customer service and vehicle care."),
    ("Strategic Parking Planning", "Behind-the-scenes coordination that eliminates congestion and delays."),
    ("Consistently Exceptional", "The same level of care and professionalism at every event, regardless of scale."),
]

SERVICES = [
    {"key": "corporate", "slug": "corporate-event-valet", "name": "Corporate Events", "page": True,
     "h1": "Corporate Event Valet Parking",
     "title": "Corporate Event Valet Parking in Southern California",
     "meta": "Professional valet parking for corporate functions across Southern California. Uniformed staff, meet & greet service and real-time tracking. Get a quote.",
     "desc": "Professional valet services for corporate functions, ensuring your guests and clients receive the VIP treatment they deserve.",
     "bullets": ["Professional uniformed staff", "Luxury vehicle handling", "Meet & greet service", "Real-time tracking"],
     "photos": ["lot", "attend"], "form": "corporate"},
    {"key": "private", "slug": "wedding-private-event-valet", "name": "Weddings & Private Events", "page": True,
     "h1": "Wedding & Private Event Valet",
     "title": "Wedding & Private Event Valet Service in Southern California",
     "meta": "Valet service for weddings, galas and private parties across Southern California. Custom event planning, discreet service and flexible scheduling.",
     "desc": "Make your special occasions truly memorable with our attentive valet service for weddings, galas, and private parties.",
     "bullets": ["Custom event planning", "Discreet service", "Flexible scheduling", "Guest list management"],
     "photos": ["estate", "gated"], "form": "wedding"},
    {"key": "hotel", "slug": "hotel-restaurant-valet", "name": "Hotel & Restaurant", "page": True,
     "h1": "Hotel & Restaurant Valet Service",
     "title": "Hotel & Restaurant Valet Service in Southern California",
     "meta": "Ongoing valet service for hotels and restaurants in Southern California. Long-term contracts, a dedicated team, branded uniforms and 24/7 availability.",
     "desc": "Enhance your establishment's prestige with our ongoing valet services that create lasting first impressions.",
     "bullets": ["Long-term contracts", "Dedicated team", "Branded uniforms", "24/7 availability"],
     "photos": ["attend", "eastangel"], "form": "hotel"},
    {"key": "parking", "slug": "parking-management", "name": "Parking Management", "page": True,
     "h1": "Parking Management Services",
     "title": "Parking Management for Residential & Commercial Properties",
     "meta": "Parking management for residential complexes, commercial properties and multi-tenant facilities in Southern California. Permits, guest parking, enforcement.",
     "desc": "Comprehensive parking solutions for residential complexes, commercial properties, and multi-tenant facilities.",
     "bullets": ["Resident permit systems", "Guest parking coordination", "Enforcement & monitoring", "Monthly management contracts"],
     "photos": ["lot", "golf"], "form": "parking"},
    {"key": "special", "slug": "special-occasion-valet", "name": "Special Occasions", "page": True,
     "h1": "Valet for Birthdays, Quinceañeras & Special Occasions",
     "title": "Special Occasion Valet: Birthdays, Anniversaries & Holiday Events",
     "meta": "Personalized valet service for birthday parties, anniversaries, holiday events and celebrations across Southern California. Custom packages available.",
     "desc": "From intimate gatherings to grand celebrations, we provide personalized valet services tailored to your unique needs.",
     "bullets": ["Birthday parties", "Anniversaries", "Holiday events", "Custom packages"],
     "photos": ["quince", "evening"], "form": "private"},
    {"key": "luxury", "slug": None, "name": "Luxury Vehicle Care", "page": False,
     "desc": "Specialized handling for high-end and exotic vehicles with trained professionals who understand premium automobile care.",
     "bullets": ["Exotic car expertise", "Climate-controlled parking", "Enhanced insurance", "White-glove service"]},
    {"key": "concierge", "slug": None, "name": "Concierge Services", "page": False,
     "desc": "Go beyond parking with our comprehensive concierge services designed to handle every detail of your guest experience.",
     "bullets": ["Guest coordination", "Arrival management", "VIP treatment", "Custom requests"]},
]

# PENDING: client to confirm which regions/cities to target. These are the areas his current site lists.
AREAS = [
    {"slug": "los-angeles-county", "name": "Los Angeles County", "short": "Los Angeles", "detail": "Full Coverage",
     "cities": ["Diamond Bar", "Pasadena", "Pomona", "West Covina", "Walnut", "Beverly Hills", "West Hollywood", "Santa Monica"], "photo": "eastangel",
     # PENDING: confirm Diamond Bar is his base (it is the city on his Google profile).
     "note": "First Monarch Valet is based in Diamond Bar, so events across the San Gabriel Valley, from Pasadena to Pomona, are close to home. We cover the Westside, Beverly Hills and the rest of Los Angeles County just the same."},
    {"slug": "orange-county", "name": "Orange County", "short": "Orange County", "detail": "Full Coverage",
     "cities": ["Newport Beach", "Irvine", "Laguna Beach"], "photo": "estate"},
    {"slug": "inland-empire", "name": "Riverside & San Bernardino Counties", "short": "the Inland Empire", "detail": "Full Coverage",
     "cities": ["Riverside County", "San Bernardino County"], "photo": "gated", "tname": "the Inland Empire"},
    {"slug": "san-diego", "name": "San Diego", "short": "San Diego", "detail": "City & Surrounding",
     "cities": ["San Diego and surrounding areas"], "photo": "attend"},
    {"slug": "palm-springs-coachella-valley", "name": "Palm Springs & Coachella Valley", "short": "the Coachella Valley", "detail": "Desert Cities",
     "cities": ["Palm Springs", "Palm Desert", "Rancho Mirage", "La Quinta", "Indio", "Coachella"], "photo": "golf", "tname": "Palm Springs & Palm Desert"},
    {"slug": "las-vegas", "name": "Las Vegas", "short": "Las Vegas", "detail": "Nevada Coverage",
     "cities": ["Las Vegas, Nevada"], "photo": "quince"},
]

TESTIMONIALS = [
    ("Martin Diaz", "Absolutely outstanding service from start to finish. The valet attendants were incredibly professional, efficient, and friendly. My car was handled with the utmost care, and the process of dropping off and picking up was seamless and quick."),
    ("Rudy Lopez", "Came through last minute with a professional setup. We will definitely be using their services again."),
    ("Anwer Siddiqi", "Great experience using their services. Everything was done very professionally. We will definitely use them again."),
    ("Brooke Ahana Bailey", "So friendly and so professional. Thank you so much!"),
    ("Tony Merino", "Great valet service! Frances was amazing. Will definitely hire again in the future."),
    ("Julie Nakahara", "Alfredo and his team are reliable, professional, helpful, and friendly. Best valet company I've worked with."),
    ("Rodolfo Landeros", "They're the best. Really friendly and great service."),
    ("Luis Delacruz", "Best service for business meetings."),
    ("Vivian Ruvalcaba", "Quick and efficient service. They handled everything perfectly."),
    ("Freddy M.", "Best customer service."),
    ("Joey Chavez", "Super trustworthy, dependable, and affordable. Highly recommended."),
    ("Javier Abundis", "Quick, organized, and professional. Made arrival and departure smooth with no hassle. Great overall experience."),
]

PARTNERS = ["Morton's The Steakhouse", "Rose Bowl Game", "The Palm Restaurant", "Lawd Golf", "Picazo Events", "Fogo de Chão"]

# Answers use only facts from his own site. PENDING: add pricing and insurance amounts when he provides them.
FAQS = [
    ("What areas do you serve?",
     "All of Southern California: Los Angeles County, Orange County, Riverside and San Bernardino Counties, San Diego, and Palm Springs and the Coachella Valley. We also work events in Las Vegas."),
    ("What kinds of events do you work?",
     "Corporate events, weddings, galas, quinceañeras, birthday parties, anniversaries, holiday events and private parties. We also provide ongoing valet for hotels and restaurants, and parking management for residential and commercial properties."),
    ("Can you valet at a private home?",
     "Yes. Many of our events are at private residences and gated estates. We plan where cars will be parked ahead of time so the street and driveway stay clear."),
    ("Are your valet attendants insured?",
     "Yes. First Monarch Valet is fully insured and bonded, and every attendant goes through a background check and vehicle handling training."),
    ("Are you available on weekends and late nights?",
     "Yes. Valet service is available 24/7, including weekends and holidays. Our office is open Monday to Friday, 9 AM to 6 PM."),
    ("Do you offer ongoing valet for restaurants and hotels?",
     "Yes. We offer long-term contracts with a dedicated team and branded uniforms for hotels, restaurants and venues."),
    ("How do I get a quote?",
     "Send the quote form with your date, location and expected guest count, or call us. We respond within 24 hours."),
]


SERVED_LINE = ("We proudly serve Los Angeles County, Orange County, San Diego, Riverside County, San Bernardino County, "
               "Diamond Bar, Pasadena, Palm Springs, Palm Desert, Rancho Mirage, La Quinta, Indio, Coachella, Beverly Hills, West Hollywood, "
               "Santa Monica, Newport Beach, Irvine, Laguna Beach, and surrounding areas.")

# --------------------------------------------------------------------------
# HELPERS
# --------------------------------------------------------------------------
e = html.escape
C = CONFIG


class Ctx:
    def __init__(self, path, preview):
        self.path = path            # e.g. "/services/corporate-event-valet/"
        self.preview = preview

    def L(self, target):
        """Link to a site path. Production: clean absolute URL. Preview: relative file path."""
        if not self.preview or target.startswith(("http", "tel:", "mailto:", "#")):
            return target
        frag = ""
        if "#" in target:
            target, frag = target.split("#", 1); frag = "#" + frag
        depth = len([p for p in self.path.strip("/").split("/") if p])
        up = "../" * depth
        t = target.lstrip("/")
        if t == "" or t.endswith("/"):
            t += "index.html"
        return (up + t) + frag

    def A(self, asset):
        """Static asset path (img/..., css/...)."""
        if not self.preview:
            return "/" + asset
        depth = len([p for p in self.path.strip("/").split("/") if p])
        return "../" * depth + asset


def pic(ctx, key, cls="", eager=False, sizes="(max-width: 700px) 100vw, 33vw"):
    f, alt, w, h = PHOTOS[key]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/webp" srcset="{ctx.A("img/" + f + ".webp")}">'
            f'<img src="{ctx.A("img/" + f + ".jpg")}" alt="{e(alt)}" width="{w}" height="{h}" class="{cls}" {load}></picture>')


def phone_link(cls="", label=None):
    return f'<a class="{cls}" href="tel:{C["phone_tel"]}" data-pending="phone">{e(label or C["phone_display"])}</a>'


BIZ_ID = C["site_url"] + "/#business"


def business_schema(full=False):
    d = {
        "@type": "LocalBusiness",
        "@id": BIZ_ID,
        "name": C["name"],
        "url": C["site_url"] + "/",
        "telephone": C["phone_tel"],
        "email": C["email"],
        "logo": C["site_url"] + "/img/logo-first-monarch-valet.png",
        "image": C["site_url"] + "/img/og-image.jpg",
        "description": "Luxury valet parking and parking management for events, venues, hotels, restaurants and private clients across Southern California and Las Vegas.",
        "areaServed": [{"@type": "AdministrativeArea", "name": n} for n in
                       ["Los Angeles County, CA", "Orange County, CA", "Riverside County, CA", "San Bernardino County, CA",
                        "San Diego, CA", "Palm Springs, CA", "Coachella Valley, CA", "Las Vegas, NV"]],
        "sameAs": [C["instagram"]],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
                                       "opens": "00:00", "closes": "23:59"}],
    }
    if full:
        d["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Valet parking services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "description": s["desc"]}} for s in SERVICES]}
    # City only, matching his Google profile (Diamond Bar). No street address: PENDING whether customers visit it.
    d["address"] = {"@type": "PostalAddress", "addressLocality": "Diamond Bar", "addressRegion": "CA",
                    "postalCode": "91765", "addressCountry": "US"}
    return d


def breadcrumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": C["site_url"] + p} for i, (n, p) in enumerate(items)]}


CSS = r"""
@font-face{font-family:Inter;src:url(../fonts/inter-latin.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Cormorant Garamond";src:url(../fonts/cormorant-garamond-latin.woff2) format("woff2");font-weight:300 700;font-display:swap}
@font-face{font-family:"Inter Fallback";src:local("Arial"),local("ArialMT");size-adjust:107.24%;ascent-override:90.33%;descent-override:22.49%;line-gap-override:0%}
@font-face{font-family:"Cormorant Fallback";src:local("Times New Roman"),local("TimesNewRomanPSMT");size-adjust:95.24%;ascent-override:97.02%;descent-override:30.13%;line-gap-override:0%}
:root{color-scheme:dark;--bg:#000;--bg2:#0b0b0b;--panel:#111;--line:rgba(212,175,55,.22);--gold:#D4AF37;--gold2:#e9cf74;--text:#f3f1ea;--muted:#b9b4a6;--serif:"Cormorant Garamond","Cormorant Fallback",Georgia,"Times New Roman",serif;--sans:Inter,"Inter Fallback",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--max:1160px}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 var(--sans);-webkit-font-smoothing:antialiased}
img{max-width:100%;height:auto;display:block}a{color:var(--gold)}a:hover{color:var(--gold2)}
.wrap{max-width:var(--max);margin:0 auto;padding-left:max(20px,env(safe-area-inset-left,0px));padding-right:max(20px,env(safe-area-inset-right,0px))}
.previewbar{background:var(--gold);color:#000;text-align:center;font-size:13px;font-weight:600;padding:8px 16px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:#fff;color:#000;padding:8px 12px;z-index:99}
header.site{position:sticky;top:0;z-index:40;background:rgba(0,0,0,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:72px}
.brand img{height:54px;width:auto}
.menu{display:flex;align-items:center;gap:26px;list-style:none;margin:0;padding:0}
.menu a{color:var(--text);text-decoration:none;font-size:15px;letter-spacing:.02em}.menu a:hover,.menu a[aria-current=page]{color:var(--gold)}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--gold);color:#000!important;text-decoration:none;font-weight:600;padding:12px 24px;border-radius:999px;border:1px solid var(--gold);transition:.2s}
.btn:hover{background:#fff;border-color:#fff}
.btn.ghost{background:transparent;color:var(--gold)!important}.btn.ghost:hover{background:var(--gold);color:#000!important}
.menu .btn{padding:9px 18px;font-size:14px}
.navtoggle{display:none;background:none;border:1px solid var(--line);color:var(--text);border-radius:8px;padding:8px 12px;font-size:15px}
@media(max-width:900px){.navtoggle{display:block}.menu{display:none;position:absolute;left:0;right:0;top:72px;background:#000;flex-direction:column;align-items:flex-start;padding:16px 20px 24px;border-bottom:1px solid var(--line);gap:16px}.menu.open{display:flex}}
h1,h2,h3{font-family:var(--serif);font-weight:600;line-height:1.15;margin:0 0 .5em;letter-spacing:.01em}
h1{font-size:clamp(2.3rem,5vw,3.8rem)}h2{font-size:clamp(1.9rem,3.6vw,2.7rem)}h3{font-size:1.45rem}
.gold{color:var(--gold)}.eyebrow{text-transform:uppercase;letter-spacing:.18em;font-size:12px;color:var(--gold);font-weight:600;margin:0 0 10px}
.lead{font-size:1.15rem;color:var(--muted);max-width:720px}
section{padding:80px 0}section.alt{background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.center{text-align:center}.center .lead{margin-left:auto;margin-right:auto}
.hero{position:relative;min-height:78vh;display:flex;align-items:center;overflow:hidden;padding:90px 0}
.hero .bgimg,.hero .bgimg img,.hero .bgimg video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.hero .bgimg video{object-position:center 72%}
@media(min-width:900px){.hero .bgimg::before{content:"";position:absolute;inset:-40px;background:url(../img/hero-drone-poster.jpg) center 70%/cover;filter:blur(28px) brightness(.55)}
.hero .bgimg video{z-index:3;inset:auto;top:50%;right:max(20px,calc((100% - 1160px)/2 + 20px));transform:translateY(-50%);height:min(86%,640px);width:auto;aspect-ratio:492/960;object-position:center;border-radius:18px;border:1px solid var(--line);box-shadow:0 24px 60px rgba(0,0,0,.6)}
.hero .wrap>*{max-width:min(620px,58%)}
.hero .vidtoggle{right:max(32px,calc((100% - 1160px)/2 + 32px));bottom:calc((100% - min(86%,640px))/2 + 12px)}}
.vidtoggle{position:absolute;z-index:4;right:16px;bottom:16px;background:rgba(0,0,0,.6);color:var(--text);border:1px solid var(--line);border-radius:999px;padding:6px 14px;font:500 13px var(--sans);cursor:pointer}.vidtoggle:hover{border-color:var(--gold);color:var(--gold)}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.82))}
.hero .wrap{position:relative;z-index:2}
.hero .logo{width:min(440px,80vw);margin:0 0 18px}
.hero p.tag{font-size:1.25rem;max-width:640px;color:#e8e4d8}
.ctas{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.pagehead{padding:70px 0 50px;border-bottom:1px solid var(--line);background:radial-gradient(ellipse at top,rgba(212,175,55,.10),transparent 60%)}
.crumbs{font-size:13px;color:var(--muted);margin-bottom:14px}.crumbs a{color:var(--muted)}
.grid{display:grid;gap:22px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}
@media(max-width:900px){.g3,.g4{grid-template-columns:repeat(2,1fr)}}@media(max-width:620px){.g2,.g3,.g4{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:26px}
.card h3{margin-top:0}.card p{color:var(--muted);margin:0 0 .6em}
.card a.more{text-decoration:none;font-weight:600;font-size:15px}
ul.ticks{list-style:none;padding:0;margin:12px 0 0}ul.ticks li{padding-left:22px;position:relative;margin:6px 0;color:var(--text)}ul.ticks li::before{content:"";position:absolute;left:0;top:.62em;width:9px;height:9px;border-radius:50%;background:var(--gold)}
.split{display:grid;grid-template-columns:1.1fr .9fr;gap:44px;align-items:center}@media(max-width:860px){.split{grid-template-columns:1fr}}
.photos{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.photos img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:14px;border:1px solid var(--line)}
@media(max-width:620px){.photos{grid-template-columns:repeat(2,1fr)}}
.photo2{display:grid;grid-template-columns:1fr 1fr;gap:14px}.photo2 img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:14px;border:1px solid var(--line)}
.statement{font-family:var(--serif);font-size:clamp(1.4rem,2.6vw,1.9rem);line-height:1.45;color:#e8e4d8;max-width:820px;margin:0 auto}
.statement em{color:var(--gold);font-style:normal}
.partners{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;align-items:center}
.partners div{background:#0e0e0e;border:1px solid var(--line);border-radius:14px;padding:18px;display:flex;align-items:center;justify-content:center;height:120px}
.partners img{max-height:84px;width:auto;object-fit:contain}
@media(max-width:900px){.partners{grid-template-columns:repeat(3,1fr)}}
.areas a{display:block;text-decoration:none;color:var(--text)}.areas .card:hover{border-color:var(--gold)}
.areas small{display:block;color:var(--gold);letter-spacing:.08em;text-transform:uppercase;font-size:12px;margin-top:4px}
.reviews{columns:3 280px;column-gap:22px}.review{break-inside:avoid;margin:0 0 22px}
.review .stars{color:var(--gold);letter-spacing:2px}.review blockquote{margin:8px 0 12px;color:#e8e4d8}.review cite{font-style:normal;color:var(--muted);font-size:14px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;text-align:center}.stats b{display:block;font-family:var(--serif);font-size:2.6rem;color:var(--gold);line-height:1}.stats span{color:var(--muted);font-size:14px}
@media(max-width:700px){.stats{grid-template-columns:repeat(2,1fr)}}
.num{font-family:var(--serif);color:var(--gold);font-size:1.6rem;margin-right:8px}
.cta{text-align:center;background:radial-gradient(ellipse at center,rgba(212,175,55,.14),transparent 65%)}
form .row{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:620px){form .row{grid-template-columns:1fr}}
label{display:block;font-size:14px;color:var(--muted);margin:0 0 6px}
input,select,textarea{width:100%;background:#0d0d0d;border:1px solid #2b2b2b;color:var(--text);border-radius:10px;padding:12px 14px;font:inherit;margin-bottom:16px}
input:focus,select:focus,textarea:focus{outline:2px solid var(--gold);border-color:transparent}
.formnote{font-size:14px;color:var(--muted)}.formmsg{margin-top:12px;font-weight:600}
.info dt{color:var(--gold);font-weight:600;margin-top:16px}.info dd{margin:2px 0 0;color:var(--text)}.info dd small{display:block;color:var(--muted)}
footer.site{border-top:1px solid var(--line);padding:54px 0 30px;background:#050505;font-size:15px}
.fgrid{display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;gap:30px}@media(max-width:860px){.fgrid{grid-template-columns:1fr 1fr}}@media(max-width:520px){.fgrid{grid-template-columns:1fr}}
footer h3{font-family:var(--sans);font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin-bottom:12px}
footer ul{list-style:none;padding:0;margin:0}footer li{margin:7px 0}footer a{color:var(--text);text-decoration:none}footer a:hover{color:var(--gold)}
footer p{color:var(--muted)}.legal{border-top:1px solid #1d1d1d;margin-top:34px;padding-top:18px;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;color:var(--muted);font-size:13px}.legal a{color:var(--muted)}
.legaldoc{max-width:760px}.legaldoc h2{font-size:1.6rem;margin-top:1.6em}.legaldoc p{color:#e0dccf}
.callbar{display:none}@media(max-width:700px){.callbar{display:flex;position:fixed;bottom:0;left:0;right:0;z-index:50;gap:10px;padding:10px 12px;background:rgba(0,0,0,.94);border-top:1px solid var(--line)}.callbar a{flex:1;justify-content:center}body{padding-bottom:70px}}
"""

JS = r"""
document.addEventListener('DOMContentLoaded',function(){
  var v=document.querySelector('.hero video');
  var vb=document.querySelector('.vidtoggle');
  function vset(){if(vb){var p=v.paused;vb.textContent=p?'Play':'Pause';vb.setAttribute('aria-label',(p?'Play':'Pause')+' background video')}}
  if(v){
    // Muted inline autoplay. If the phone still blocks it (e.g. iPhone Low Power Mode),
    // start it on the first tap anywhere, unless the visitor paused it on purpose.
    var userPaused=false;v.muted=true;
    function go(){if(!userPaused&&v.paused){var q=v.play();if(q&&q.catch)q.catch(function(){})}}
    go();v.addEventListener('canplay',go,{once:true});
    ['touchend','click','keydown'].forEach(function(ev){document.addEventListener(ev,function h(e){if(vb&&e.target===vb)return;go();document.removeEventListener(ev,h)},{passive:true})});
    if(vb){vb.addEventListener('click',function(){if(v.paused){userPaused=false;v.play()}else{userPaused=true;v.pause()}});v.addEventListener('play',vset);v.addEventListener('pause',vset);vset()}
  }
  var t=document.querySelector('.navtoggle'),m=document.getElementById('menu');
  if(t&&m){t.addEventListener('click',function(){var o=m.classList.toggle('open');t.setAttribute('aria-expanded',o)})}
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="tel:"]');if(a&&window.gtag)gtag('event','click_to_call',{page_path:location.pathname})});
  var f=document.getElementById('quote-form');if(!f)return;
  var p=new URLSearchParams(location.search).get('type');if(p){var s=f.querySelector('[name=eventType]');if(s)s.value=p}
  f.addEventListener('submit',async function(ev){
    ev.preventDefault();var msg=document.getElementById('formmsg'),btn=f.querySelector('button');
    var d=Object.fromEntries(new FormData(f).entries());
    if(f.dataset.preview==='1'){msg.textContent='Preview only: this form is not connected yet, nothing was sent.';return}
    var trap=d.company_website;delete d.company_website;
    if(trap){f.reset();msg.textContent="Thank you! We'll be in touch shortly.";return}
    btn.disabled=true;btn.textContent='Sending...';
    // Sent to every destination at once; the visitor sees success if any of them got it.
    var cfg=window.FMV_FORM||{},json={'Content-Type':'application/json'},sends=[];
    function ok(r){if(!r.ok)throw new Error(r.status);return r}
    if(cfg.webhook)sends.push(fetch(cfg.webhook,{method:'POST',headers:json,body:JSON.stringify(d)}).then(ok));
    if(cfg.mailer)sends.push(fetch(cfg.mailer,{method:'POST',headers:json,body:JSON.stringify(Object.assign({page:location.pathname},d))}).then(ok));
    if(cfg.supabaseUrl&&cfg.supabaseKey)sends.push(fetch(cfg.supabaseUrl+'/rest/v1/contact_inquiries',{method:'POST',headers:{'Content-Type':'application/json',apikey:cfg.supabaseKey,Authorization:'Bearer '+cfg.supabaseKey,Prefer:'return=minimal'},
      body:JSON.stringify([{name:d.name,email:d.email,phone:d.phone,event_type:d.eventType,event_date:d.eventDate||null,message:d.message}])}).then(ok));
    var res=await Promise.allSettled(sends);
    if(res.some(function(x){return x.status==='fulfilled'})){
      f.reset();msg.textContent="Thank you! We'll be in touch shortly.";
      if(window.gtag)gtag('event','generate_lead',{form_type:d.eventType||'unknown',page_path:location.pathname});
    }else{msg.textContent='Something went wrong. Please try again or call us directly.'}
    btn.disabled=false;btn.textContent='Send Message';
  });
});
"""


PREVIEW_BANNER = '<div class="previewbar" role="note">Preview of the proposed new First Monarch Valet website. Not the live site; the quote form is switched off.</div>\n'


def head(ctx, title, meta, schema_nodes, og_img="img/og-image.jpg"):
    canon = C["site_url"] + ctx.path
    graph = {"@context": "https://schema.org", "@graph": schema_nodes}
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#000000">{'\n<meta name="robots" content="noindex, nofollow">' if ctx.preview else ""}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{C['name']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{C['site_url']}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{ctx.A('favicon.ico')}" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{ctx.A('img/favicon-32.png')}">
<link rel="apple-touch-icon" href="{ctx.A('img/apple-touch-icon.png')}">
<link rel="preload" href="{ctx.A('fonts/inter-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{ctx.A('fonts/cormorant-garamond-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ctx.A('css/site.css')}?v={ASSET_VER}">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>{"" if ctx.preview else GA_TAG}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
""" + (PREVIEW_BANNER if ctx.preview else "")


def header(ctx, current):
    items = [("Home", "/"), ("Services", "/services/"), ("Service Areas", "/service-areas/"), ("About", "/about/"), ("Contact", "/contact/")]
    lis = "".join(
        f'<li><a href="{ctx.L(p)}"{" aria-current=page" if p == current else ""}>{n}</a></li>' for n, p in items)
    return f"""<header class="site"><div class="wrap nav">
<a class="brand" href="{ctx.L('/')}" aria-label="First Monarch Valet home"><picture><source type="image/webp" srcset="{ctx.A('img/logo-first-monarch-valet-240.webp')}"><img src="{ctx.A('img/logo-first-monarch-valet-240.png')}" alt="First Monarch Valet" width="240" height="115"></picture></a>
<button class="navtoggle" aria-expanded="false" aria-controls="menu">Menu</button>
<ul class="menu" id="menu">{lis}<li><a class="btn" href="{ctx.L('/contact/')}">Book Now</a></li></ul>
</div></header>
<main id="main">
"""


def footer(ctx):
    svc = "".join(f'<li><a href="{ctx.L("/services/" + s["slug"] + "/")}">{e(s["name"])}</a></li>' for s in SERVICES if s["page"])
    ar = "".join(f'<li><a href="{ctx.L("/service-areas/" + a["slug"] + "/")}">{e(a["name"])}</a></li>' for a in AREAS)
    yr = date.today().year
    return f"""</main>
<footer class="site"><div class="wrap">
<div class="fgrid">
<div><picture><source type="image/webp" srcset="{ctx.A('img/logo-first-monarch-valet-480.webp')}"><img src="{ctx.A('img/logo-first-monarch-valet-480.png')}" alt="First Monarch Valet" width="200" height="96" loading="lazy" style="width:200px;margin-bottom:12px"></picture>
<p>Providing premium valet parking services with unmatched professionalism and attention to detail. Your vehicle is our priority.</p>
<p><a href="{C['instagram']}" rel="noopener">Instagram</a> &middot; <a href="{C['yelp']}" rel="noopener">Yelp</a></p></div>
<div><h3>Services</h3><ul>{svc}<li><a href="{ctx.L('/services/')}">All services</a></li></ul></div>
<div><h3>Service Areas</h3><ul>{ar}</ul></div>
<div><h3>Contact Info</h3><ul>
<li>{phone_link()}</li>
<li><a href="mailto:{C['email']}">{C['email']}</a></li>
<li>{e(C['footer_area'])}</li>
<li>Valet service available 24/7</li></ul></div>
</div>
<div class="legal"><span>&copy; {yr} First Monarch Valet. All rights reserved.</span>
<span><a href="{ctx.L('/privacy-policy/')}">Privacy Policy</a> &middot; <a href="{ctx.L('/terms-of-service/')}">Terms of Service</a></span></div>
</div></footer>
<div class="callbar">{phone_link("btn ghost", "Call")}<a class="btn" href="{ctx.L('/contact/')}">Get a Quote</a></div>
<script src="{ctx.A('js/site.js')}?v={ASSET_VER}" defer></script>
</body></html>
"""


def cta(ctx, title="Ready to Experience <span class=gold>Excellence?</span>",
        sub="For dependable luxury valet service or professional parking management in Southern California, contact us today for a personalized quote.",
        btn="Get Started"):
    return f"""<section class="cta"><div class="wrap">
<h2>{title}</h2><p class="lead" style="margin:0 auto 24px">{sub}</p>
<div class="ctas" style="justify-content:center"><a class="btn" href="{ctx.L('/contact/')}">{btn}</a>{phone_link("btn ghost", "Call " + C["phone_display"])}</div>
</div></section>"""


def reviews_block(items):
    out = []
    for n, t in items:
        out.append(f'<figure class="card review"><div class="stars" aria-label="5 out of 5 stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div><blockquote>&ldquo;{e(t)}&rdquo;</blockquote><cite>{e(n)}</cite></figure>')
    return '<div class="reviews">' + "".join(out) + "</div>"


def crumbs(ctx, items):
    parts = []
    for i, (n, p) in enumerate(items):
        parts.append(e(n) if i == len(items) - 1 else f'<a href="{ctx.L(p)}">{e(n)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"


def services_cards(ctx, exclude=None):
    cards = []
    for s in SERVICES:
        if s["key"] == exclude:
            continue
        link = f'<a class="more" href="{ctx.L("/services/" + s["slug"] + "/")}">Learn more &rarr;</a>' if s["page"] else \
               f'<a class="more" href="{ctx.L("/services/#" + s["key"])}">Learn more &rarr;</a>'
        cards.append(f'<div class="card"><h3>{e(s["name"])}</h3><p>{e(s["desc"])}</p>{link}</div>')
    return "".join(cards)


def area_cards(ctx):
    return "".join(
        f'<a href="{ctx.L("/service-areas/" + a["slug"] + "/")}"><div class="card"><h3 style="margin:0">{e(a["name"])}</h3><small>{e(a["detail"])}</small></div></a>'
        for a in AREAS)


GA_TAG = f"""
<script async src="https://www.googletagmanager.com/gtag/js?id={C['ga_id']}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{C['ga_id']}');</script>"""
import hashlib
ASSET_VER = hashlib.md5((CSS + JS).encode("utf-8")).hexdigest()[:8]


# --------------------------------------------------------------------------
# PAGES
# --------------------------------------------------------------------------
def page_home(ctx):
    title = "First Monarch Valet | Luxury Valet Parking in Southern California"
    meta = "Luxury valet parking for events, venues, hotels and private clients. Professional, insured and available 24/7 in LA County, Orange County, San Diego & Las Vegas."
    s = head(ctx, title, meta, [business_schema(full=True),
                                {"@type": "WebSite", "@id": C["site_url"] + "/#website", "url": C["site_url"] + "/", "name": C["name"], "publisher": {"@id": BIZ_ID}}, faq_schema()])
    s += header(ctx, "/")
    s += f"""<section class="hero"><div class="bgimg"><video autoplay muted loop playsinline preload="auto" poster="{ctx.A('img/hero-drone-poster.jpg')}" aria-hidden="true"><source src="{ctx.A('video/hero-drone-arrival.mp4')}" type="video/mp4"></video></div>
<button class="vidtoggle" type="button" aria-label="Pause background video">Pause</button><div class="wrap">
<picture><source type="image/webp" srcset="{ctx.A('img/logo-first-monarch-valet.webp')}"><img class="logo" src="{ctx.A('img/logo-first-monarch-valet.png')}" alt="" width="701" height="336"></picture>
<h1>Luxury Valet Parking in <span class="gold">Southern California</span></h1>
<p class="tag">Experience the pinnacle of luxury valet parking. Where every arrival and departure is an event in itself.</p>
<div class="ctas"><a class="btn" href="{ctx.L('/contact/')}">Book Now</a><a class="btn ghost" href="{ctx.L('/services/')}">Our Services</a></div>
</div></section>

<section class="center"><div class="wrap">
<h2>We don't just park cars. <span class="gold">We orchestrate arrivals.</span></h2>
<p class="lead">Every motion, every greeting, every handover, perfected with intention.</p>
<p class="statement">Our standard isn't speed; <em>it's excellence</em>. Our promise isn't convenience; <em>it's class</em>.
We exist for those who expect more, for those who see luxury as a way of life. Because true service isn't about showing up;
<em>it's about arriving with presence, precision, and pride</em>.</p>
<p class="eyebrow" style="margin-top:26px">We are First Monarch Valet. The Rolls-Royce of valet parking.</p>
</div></section>

<section class="alt"><div class="wrap">
<h2 class="center">Why Choose <span class="gold">First Monarch Valet</span></h2>
<div class="grid g4" style="margin-top:30px">{"".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in FEATURES)}</div>
</div></section>

<section><div class="wrap">
<p class="eyebrow">Our Services</p>
<h2>Valet solutions for <span class="gold">every occasion</span></h2>
<p class="lead">Comprehensive valet solutions tailored to meet the unique demands of every occasion.</p>
<div class="grid g3" style="margin-top:30px">{services_cards(ctx)}</div>
</div></section>

<section class="alt"><div class="wrap">
<h2>Our Team in <span class="gold">Action</span></h2>
<p class="lead">Professional, polished, and always ready to deliver exceptional service. From intimate gatherings to grand galas, First Monarch Valet delivers impeccable service that exceeds expectations. Let us handle the parking while you focus on making lasting impressions.</p>
<div class="photos" style="margin-top:28px">{"".join(pic(ctx, k) for k in ["golf", "entrance", "eastangel", "gated", "attend", "evening", "lot", "quince", "estate"])}</div>
<p style="margin-top:22px"><a class="btn ghost" href="{ctx.L('/about/')}">Learn More About Us</a></p>
</div></section>

<section><div class="wrap">
<h2 class="center">Trusted <span class="gold">Partners</span></h2>
<!-- PENDING: confirm with the client that each partner logo is a current client/venue he may show -->
<div class="partners" style="margin-top:28px">{"".join(f'<div><img src="{ctx.A(f"img/partners/partner-{i}.png")}" alt="{e(n)} logo" loading="lazy"></div>' for i, n in enumerate(PARTNERS, 1))}</div>
</div></section>

<section class="alt"><div class="wrap">
<p class="eyebrow">Our Service Area</p>
<h2>Valet service across <span class="gold">Southern California & Las Vegas</span></h2>
<p class="lead">First Monarch Valet proudly serves all of Southern California, delivering consistent, high-quality luxury valet service tailored to each location.</p>
<div class="grid g3 areas" style="margin-top:28px">{area_cards(ctx)}</div>
<p style="margin-top:22px;color:var(--muted)">Whether your event is in a busy metropolitan setting or a private desert venue, our team is fully prepared to deliver professional valet parking management across Southern California and beyond.</p>
</div></section>

<section><div class="wrap split">
<div>
<p class="eyebrow">About First Monarch Valet</p>
<h2>What Sets Us <span class="gold">Apart</span></h2>
<p class="lead">A premier luxury valet service delivering a high-end parking experience for events, businesses, and private clients across Southern California.</p>
<p>What sets First Monarch Valet apart is our commitment to delivering a true luxury experience. Every valet attendant is professionally trained, well-presented, and focused on customer service.</p>
<div class="grid g2" style="margin-top:20px">{"".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in APART)}</div>
</div>
<div class="photo2">{pic(ctx, "estate")}{pic(ctx, "quince")}</div>
</div></section>

<section class="alt"><div class="wrap">
<p class="eyebrow">Excellence Defined</p>
<h2>Why First Monarch Valet Leads <span class="gold">Southern California</span></h2>
<div class="grid g3" style="margin-top:26px">
<div class="card"><h3><span class="num">01</span>Southern California's Trusted Luxury Valet Experience</h3><p>First Monarch Valet is a premier valet company serving Southern California with a focus on luxury presentation, professional attendants, and seamless parking operations.</p></div>
<div class="card"><h3><span class="num">02</span>Service Areas We Proudly Cover</h3><p>{e(SERVED_LINE)}</p></div>
<div class="card"><h3><span class="num">03</span>What Clients Consistently Say</h3><p>Clients consistently describe First Monarch Valet as professional, punctual, polished, and easy to work with. Many highlight the smooth arrival experience, the appearance and courtesy of the attendants, and the way our team helps elevate the atmosphere of the entire event.</p></div>
</div></div></section>

<section><div class="wrap">
<p class="eyebrow">Testimonials</p>
<h2>What Clients Are <span class="gold">Saying</span></h2>
<div style="margin-top:28px">{reviews_block(TESTIMONIALS)}</div>
<p><a href="{C['google_review']}" rel="noopener">Leave us a Google review &rarr;</a></p>
</div></section>
"""
    s += faq_section(ctx)
    s += cta(ctx)
    s += footer(ctx)
    return s


def page_services(ctx):
    title = "Valet Parking Services | First Monarch Valet"
    meta = "Corporate event valet, wedding and private event valet, hotel and restaurant valet, parking management, luxury vehicle care and concierge services in Southern California."
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("Services", "/services/")])]
    s = head(ctx, title, meta, nodes) + header(ctx, "/services/")
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("Services", "/services/")])}
<h1>Our <span class="gold">Services</span></h1>
<p class="lead">Comprehensive valet solutions tailored to meet the unique demands of every occasion.</p></div></section>
<section><div class="wrap grid g2">"""
    for sv in SERVICES:
        more = f'<p style="margin-top:14px"><a class="more" href="{ctx.L("/services/" + sv["slug"] + "/")}">{e(sv["name"])} details &rarr;</a></p>' if sv["page"] else ""
        s += f'<div class="card" id="{sv["key"]}"><h2 style="font-size:1.8rem">{e(sv["name"])}</h2><p>{e(sv["desc"])}</p><ul class="ticks">{"".join(f"<li>{e(b)}</li>" for b in sv["bullets"])}</ul>{more}</div>'
    s += f"""</div></section>
<section class="alt"><div class="wrap"><h2>See Us in <span class="gold">Action</span></h2>
<div class="photos" style="grid-template-columns:repeat(4,1fr);margin-top:24px">{pic(ctx, "entrance")}{pic(ctx, "eastangel")}{pic(ctx, "estate")}{pic(ctx, "quince")}</div></div></section>
<section><div class="wrap center"><h2>Custom Solutions</h2><p class="lead" style="margin:0 auto 20px">Don't see exactly what you're looking for? We specialize in creating bespoke valet services tailored to your specific requirements.</p>
<a class="btn ghost" href="{ctx.L('/contact/')}">Contact us for a custom quote</a></div></section>"""
    s += faq_section(ctx)
    s += cta(ctx, "Ready to Book Our <span class=gold>Services?</span>", "Get in touch with our team to discuss your requirements and receive a personalized quote.", "Request a Quote")
    s += footer(ctx)
    return s


def page_service(ctx, sv):
    path = "/services/" + sv["slug"] + "/"
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("Services", "/services/"), (sv["name"], path)]),
             {"@type": "Service", "name": sv["h1"], "serviceType": sv["name"], "description": sv["desc"],
              "provider": {"@id": BIZ_ID}, "areaServed": [a["name"] for a in AREAS], "url": C["site_url"] + path}]
    s = head(ctx, sv["title"], sv["meta"], nodes) + header(ctx, "/services/")
    a, b = sv["photos"]
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("Services", "/services/"), (sv["name"], path)])}
<h1>{e(sv["h1"])}</h1><p class="lead">{e(sv["desc"])}</p>
<div class="ctas"><a class="btn" href="#quote">Request a Quote</a>{phone_link("btn ghost", "Call " + C["phone_display"])}</div></div></section>
<section><div class="wrap split"><div>
<h2>What's <span class="gold">included</span></h2>
<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in sv["bullets"])}</ul>
<h3 style="margin-top:30px">Precision behind the scenes</h3>
<p>Unlike many valet providers, First Monarch Valet focuses heavily on organization and efficiency. From strategic parking planning to on-site coordination, every aspect is carefully managed.</p>
<h3>Trusted by clients &amp; venues</h3>
<p>Business owners and venue operators consistently note that First Monarch Valet elevates their brand image by providing a luxury touch that enhances the guest experience.</p>
</div><div class="photo2">{pic(ctx, a)}{pic(ctx, b)}</div></div></section>
<section class="alt"><div class="wrap"><h2>Why Choose <span class="gold">First Monarch Valet</span></h2>
<div class="grid g4" style="margin-top:24px">{"".join(f'<div class="card"><h3>{x}</h3><p>{y}</p></div>' for x, y in FEATURES)}</div></div></section>
<section><div class="wrap"><h2>Where we <span class="gold">work</span></h2><p class="lead">{e(SERVED_LINE)}</p>
<div class="grid g3 areas" style="margin-top:24px">{area_cards(ctx)}</div></div></section>
<section class="alt"><div class="wrap"><h2>What Clients Are <span class="gold">Saying</span></h2><div style="margin-top:24px">{reviews_block(TESTIMONIALS[:6])}</div></div></section>
<section><div class="wrap"><h2>More <span class="gold">services</span></h2><div class="grid g3" style="margin-top:24px">{services_cards(ctx, exclude=sv["key"])}</div></div></section>
"""
    s += quote_section(ctx, f"Get a quote for <span class=gold>{e(sv['name'].lower())}</span>",
                       "Tell us the date, location and guest count and we'll put together a plan and a personalized quote.", sv["form"])
    s += footer(ctx)
    return s


def page_areas(ctx):
    title = "Valet Parking Service Areas | Southern California & Las Vegas"
    meta = "First Monarch Valet serves Los Angeles County, Orange County, Riverside and San Bernardino Counties, San Diego, Palm Springs and the Coachella Valley, and Las Vegas."
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("Service Areas", "/service-areas/")])]
    s = head(ctx, title, meta, nodes) + header(ctx, "/service-areas/")
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("Service Areas", "/service-areas/")])}
<h1>Our <span class="gold">Service Area</span></h1>
<p class="lead">First Monarch Valet proudly serves all of Southern California, delivering consistent, high-quality luxury valet service tailored to each location.</p></div></section>
<section><div class="wrap"><div class="grid g3 areas">{area_cards(ctx)}</div>
<p style="margin-top:26px">{e(SERVED_LINE)}</p>
<p style="color:var(--muted)">Whether your event is in a busy metropolitan setting or a private desert venue, our team is fully prepared to deliver professional valet parking management across Southern California and beyond.</p></div></section>"""
    s += cta(ctx)
    s += footer(ctx)
    return s


def page_area(ctx, ar):
    path = "/service-areas/" + ar["slug"] + "/"
    title = f"Valet Parking in {ar.get('tname', ar['name'])} | First Monarch Valet"
    cities = ", ".join(ar["cities"])
    meta = f"Luxury valet parking for events, weddings, hotels and restaurants in {ar['name']}. Professional, insured and available 24/7. Request a quote from First Monarch Valet."
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("Service Areas", "/service-areas/"), (ar["name"], path)]),
             {"@type": "Service", "name": f"Valet parking in {ar['name']}", "serviceType": "Valet parking", "provider": {"@id": BIZ_ID},
              "areaServed": ar["cities"] if len(ar["cities"]) > 1 else ar["name"], "url": C["site_url"] + path}]
    s = head(ctx, title, meta, nodes) + header(ctx, "/service-areas/")
    s += f"""<!-- PENDING: area page. Confirm with the client that this is a target area; add local venues/events served here when he provides them. -->
<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("Service Areas", "/service-areas/"), (ar["name"], path)])}
<h1>Valet Parking in <span class="gold">{e(ar["name"])}</span></h1>
<p class="lead">First Monarch Valet provides luxury valet parking and parking management in {e(ar["short"])}: {e(ar["detail"]).lower()}, with the same level of care and professionalism at every event, regardless of scale.</p>
<div class="ctas"><a class="btn" href="#quote">Request a Quote</a>{phone_link("btn ghost", "Call " + C["phone_display"])}</div></div></section>
<section><div class="wrap split"><div>
<h2>Areas we cover in <span class="gold">{e(ar["short"])}</span></h2>
{f'<p>{e(ar["note"])}</p>' if ar.get("note") else ""}<ul class="ticks">{"".join(f"<li>{e(c)}</li>" for c in ar["cities"])}</ul>
<p style="margin-top:20px">Whether your event is in a busy metropolitan setting or a private desert venue, our team is fully prepared to deliver professional valet parking management across Southern California and beyond.</p>
<h3 style="margin-top:26px">Services available</h3>
<ul class="ticks">{"".join(f'<li><a href="{ctx.L("/services/" + x["slug"] + "/") if x["page"] else ctx.L("/services/#" + x["key"])}">{e(x["name"])}</a></li>' for x in SERVICES)}</ul>
</div><div>{pic(ctx, ar["photo"], cls="", sizes="(max-width: 860px) 100vw, 45vw")}</div></div></section>
<section class="alt"><div class="wrap"><h2>Why Choose <span class="gold">First Monarch Valet</span></h2>
<div class="grid g4" style="margin-top:24px">{"".join(f'<div class="card"><h3>{x}</h3><p>{y}</p></div>' for x, y in FEATURES)}</div></div></section>
<section><div class="wrap"><h2>What Clients Are <span class="gold">Saying</span></h2><div style="margin-top:24px">{reviews_block(TESTIMONIALS[:6])}</div></div></section>
<section class="alt"><div class="wrap"><h2>Other <span class="gold">service areas</span></h2><div class="grid g3 areas" style="margin-top:24px">{area_cards(ctx)}</div></div></section>
"""
    s += quote_section(ctx, f"Get a quote in <span class=gold>{e(ar['short'])}</span>",
                       f"Planning an event in {ar['short']}? Tell us the date, venue and guest count and we'll send a personalized quote.")
    s += footer(ctx)
    return s


def page_about(ctx):
    title = "About First Monarch Valet | Luxury Valet Service"
    meta = "First Monarch Valet sets the standard for luxury valet services: professionally trained, insured and bonded attendants serving events and venues across Southern California."
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("About", "/about/")]),
             {"@type": "AboutPage", "url": C["site_url"] + "/about/", "about": {"@id": BIZ_ID}}]
    s = head(ctx, title, meta, nodes) + header(ctx, "/about/")
    stats = [("10+", "Years of Excellence"), ("500+", "Events Served"), ("50K+", "Vehicles Handled"), ("100%", "Client Satisfaction")]
    values = [("Excellence", "We set the highest standards in valet service and consistently exceed expectations."),
              ("Care", "Every vehicle is treated with the utmost respect and attention to detail."),
              ("Professionalism", "Our trained staff embodies courtesy, discretion, and expert service."),
              ("Reliability", "Count on us to deliver consistent, dependable service every single time.")]
    benefits = ["Fully insured and bonded professionals", "Comprehensive background checks for all staff", "Advanced vehicle handling training",
                "State-of-the-art vehicle tracking system", "Multilingual staff available", "Custom branding and uniform options",
                "24/7 emergency support", "Eco-friendly practices"]
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("About", "/about/")])}
<h1>About <span class="gold">First Monarch Valet</span></h1>
<p class="lead">Setting the standard for luxury valet services with unwavering commitment to excellence.</p></div></section>
<section><div class="wrap"><div class="photos">{pic(ctx, "attend")}{pic(ctx, "gated")}{pic(ctx, "estate")}</div>
<div class="stats" style="margin-top:40px">{"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in stats)}</div></div></section>
<section class="alt"><div class="wrap split"><div>
<h2>Our <span class="gold">Story</span></h2>
<p>Founded over a decade ago, First Monarch Valet was born from a simple yet powerful vision: to transform the valet parking experience into an art form. We recognized that the moment a guest arrives sets the tone for their entire experience.</p>
<p>What started as a small team of dedicated professionals has grown into the premier valet service provider, trusted by luxury hotels, prestigious event venues, and discerning clients across the region.</p>
<p>Today, we continue to raise the bar in the valet industry, combining traditional hospitality values with modern technology and innovative service solutions.</p>
</div><div class="photo2">{pic(ctx, "quince")}{pic(ctx, "eastangel")}</div></div></section>
<section><div class="wrap"><h2 class="center">Our <span class="gold">Values</span></h2>
<div class="grid g4" style="margin-top:26px">{"".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in values)}</div></div></section>
<section class="alt"><div class="wrap split"><div><h2>Why Choose <span class="gold">Us</span></h2>
<ul class="ticks">{"".join(f"<li>{e(b)}</li>" for b in benefits)}</ul></div>
<div class="photo2">{pic(ctx, "lot")}{pic(ctx, "entrance")}</div></div></section>
<section><div class="wrap"><div class="card"><h2>Continuously <span class="gold">Evolving</span></h2>
<p>We stay ahead through ongoing training, cutting-edge technology, and a commitment to innovation, setting industry standards, not just following them.</p></div></div></section>"""
    s += cta(ctx, "Experience the First Monarch <span class=gold>Difference</span>", "Let us show you why leading venues and discerning clients choose First Monarch Valet.", "Get in Touch")
    s += footer(ctx)
    return s


FORM_OPTS = [("", "Select an event type"), ("corporate", "Corporate Event"), ("wedding", "Wedding"), ("private", "Private Party"),
             ("hotel", "Hotel/Restaurant"), ("parking", "Parking Management"), ("other", "Other")]


def quote_form(ctx, preset=""):
    prev = ' data-preview="1"' if ctx.preview else ""
    cfg = json.dumps({"webhook": C["make_webhook"], "mailer": C["quote_mailer"], "supabaseUrl": C["supabase_url"] if C["supabase_anon_key"] else "", "supabaseKey": C["supabase_anon_key"]})
    opts = "".join(f'<option value="{v}"{" selected" if v == preset and v else ""}>{n}</option>' for v, n in FORM_OPTS)
    return f"""<form id="quote-form"{prev}>
<div class="row"><div><label for="f-name">Name</label><input id="f-name" name="name" placeholder="Your full name" required autocomplete="name"></div>
<div><label for="f-email">Email</label><input id="f-email" name="email" type="email" placeholder="your.email@example.com" required autocomplete="email"></div></div>
<div class="row"><div><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
<div><label for="f-type">Event Type</label><select id="f-type" name="eventType" required>{opts}</select></div></div>
<label for="f-date">Event Date</label><input id="f-date" name="eventDate" type="date">
<label for="f-msg">Message</label><textarea id="f-msg" name="message" rows="4" placeholder="Tell us about your event and requirements..."></textarea>
<div style="position:absolute;left:-5000px" aria-hidden="true"><label for="f-cw">Leave this empty</label><input id="f-cw" name="company_website" tabindex="-1" autocomplete="off"></div>
<button class="btn" type="submit">Send Message</button>
<div class="formmsg" id="formmsg" role="status" aria-live="polite"></div>
</form><script>window.FMV_FORM={cfg};</script>"""


def quote_section(ctx, heading, sub, preset=""):
    return f"""<section class="cta" id="quote"><div class="wrap split" style="align-items:start;text-align:left">
<div><h2>{heading}</h2><p class="lead">{sub}</p>
<p>Prefer to talk? {phone_link()} &middot; available 24/7. We respond to every request within 24 hours.</p></div>
<div class="card"><h3 style="margin-top:0">Request a Quote</h3>{quote_form(ctx, preset)}</div>
</div></section>"""


def faq_section(ctx, items=FAQS):
    qa = "".join(f'<div class="card"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in items)
    return f"""<section><div class="wrap"><p class="eyebrow">FAQ</p><h2>Frequently Asked <span class="gold">Questions</span></h2>
<div class="grid g2" style="margin-top:26px">{qa}</div></div></section>"""


def faq_schema(items=FAQS):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def page_contact(ctx):
    title = "Contact First Monarch Valet | Request a Valet Quote"
    meta = "Request a quote for valet parking at your event, venue, hotel or restaurant. Call or email First Monarch Valet. Valet service available 24/7 across Southern California."
    nodes = [business_schema(), breadcrumbs([("Home", "/"), ("Contact", "/contact/")]),
             {"@type": "ContactPage", "url": C["site_url"] + "/contact/", "about": {"@id": BIZ_ID}}]
    s = head(ctx, title, meta, nodes) + header(ctx, "/contact/")
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), ("Contact", "/contact/")])}
<h1>Contact <span class="gold">Us</span></h1>
<p class="lead">Ready to elevate your event with first-class valet service? Get in touch with us today.</p></div></section>
<section><div class="wrap split" style="align-items:start">
<div class="card"><h2 style="font-size:1.9rem">Request a Quote</h2>
{quote_form(ctx)}</div>
<div><h2 style="font-size:1.9rem">Get in <span class="gold">Touch</span></h2>
<dl class="info">
<dt>Phone</dt><dd>{phone_link()}<small>{e(C['hours_note'])}</small></dd>
<dt>Email</dt><dd><a href="mailto:{C['email']}">{C['email']}</a><small>We'll respond within 24 hours</small></dd>
<dt>Service Area</dt><dd>All of LA County, Orange County, San Diego &amp; Las Vegas<small>Premium service across Southern California &amp; Nevada</small></dd>
<dt>Office Hours</dt><dd>Our valet service is available 24/7<small>{e(C['office_hours'])}</small></dd>
<dt>Instagram</dt><dd><a href="{C['instagram']}" rel="noopener">@firstmonarchvalet</a></dd>
</dl>
<div style="margin-top:24px">{pic(ctx, "attend")}</div></div>
</div></section>
"""
    s += footer(ctx)
    return s


def page_404(ctx):
    s = head(ctx, "Page not found | First Monarch Valet", "The page you were looking for could not be found.", [business_schema()])
    s = s.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"')
    s += header(ctx, "")
    s += f"""<section class="pagehead center"><div class="wrap"><h1>Page not <span class="gold">found</span></h1>
<p class="lead" style="margin:0 auto 22px">The page you were looking for has moved. Here are some places to start.</p>
<div class="ctas" style="justify-content:center"><a class="btn" href="{ctx.L('/')}">Home</a><a class="btn ghost" href="{ctx.L('/services/')}">Services</a><a class="btn ghost" href="{ctx.L('/contact/')}">Contact</a></div></div></section>"""
    s += footer(ctx)
    return s


# Legal pages. Wording is from his current Privacy Policy and Terms (July 2026), trimmed to the
# website and the valet service itself. The SMS ticket / payment-link sections belong to his
# ticket app, which he is not using yet; put them back when the app goes live.
LEGAL_UPDATED = "December 3, 2026"
PRIVACY = [
    ("1. Introduction", [
        'First Monarch Valet ("we," "us," or "our") is committed to protecting the privacy and personal information of our customers. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you use this website or our valet parking services.',
        "By using our website or services, you consent to the practices described in this Policy."]),
    ("2. Information We Collect", [
        "When you request a quote or contact us, we collect the information you choose to give us: your name, email address, phone number, event type, event date, and any details you include in your message.",
        "When you use our valet service, we may collect your name, phone number, and vehicle information (make, model, color, and license plate number) to provide the service.",
        "Like most websites, our hosting provider may record basic technical information such as your IP address and browser type.",
        "We use Google Analytics to understand how visitors find and use this website, such as which pages are viewed and whether a quote request was sent. Google Analytics uses cookies and collects information like your approximate location, device and browser. It does not receive the contents of your quote request. You can opt out with Google's browser add-on at tools.google.com/dlpage/gaoptout."]),
    ("3. How We Use Your Information", [
        "To respond to your inquiry and prepare your quote.",
        "To provide, manage, and complete your valet parking service.",
        "To maintain accurate service records and comply with applicable legal obligations.",
        "To improve our service quality and operational efficiency."]),
    ("4. Sharing of Information", [
        "We do not sell, rent, or trade your personal information to third parties. We may share your information only in the following circumstances:",
        "Service Providers: We use trusted third-party providers (for example, the automation service that delivers website inquiries to our team, and our email provider) who handle your data solely on our behalf.",
        "Legal Requirements: We may disclose information when required by law, court order, or governmental authority.",
        "Business Transfers: In the event of a merger, acquisition, or sale of assets, your information may be transferred subject to the same privacy protections."]),
    ("5. Data Retention", [
        "We retain your personal information for as long as necessary to respond to you, fulfill the purposes outlined in this Policy, comply with our legal obligations, resolve disputes, and enforce our agreements."]),
    ("6. Data Security", [
        "We take reasonable measures to protect your personal information against unauthorized access, alteration, disclosure, or destruction. However, no transmission or storage method is 100% secure, and we cannot guarantee absolute security."]),
    ("7. Your Rights", [
        "Depending on your location, you may have the right to access the personal information we hold about you, to request correction of inaccurate information, and to request deletion of your data, subject to legal retention requirements. To exercise any of these rights, contact us using the information below."]),
    ("8. Children's Privacy", [
        "Our services are not directed to individuals under the age of 13. We do not knowingly collect personal information from children. If you believe we have inadvertently collected such information, please contact us immediately."]),
    ("9. Changes to This Policy", [
        'We may update this Privacy Policy from time to time to reflect changes in our practices or applicable law. We will post the updated policy with a revised "Last Updated" date. Continued use of our website or services after any modification constitutes your acceptance of the updated Policy.']),
]
TERMS = [
    ("1. Agreement to Terms", [
        'By using this website or the valet parking services provided by First Monarch Valet ("Company," "we," "us," or "our"), you ("Customer") agree to be bound by these Terms of Service. If you do not agree to these Terms, please do not use our services.']),
    ("2. Valet Parking Services", [
        "First Monarch Valet provides professional valet parking services at contracted venues and events. When you use our services:",
        "You agree to provide accurate information, including your name and vehicle details, at check-in.",
        "You acknowledge that First Monarch Valet employees will take temporary possession of your vehicle to park it in a designated area.",
        "You agree to pay any applicable valet fee before or upon retrieval of your vehicle.",
        "You agree not to leave any irreplaceable, high-value, or hazardous items in your vehicle."]),
    ("3. Vehicle Liability", [
        "First Monarch Valet takes reasonable care in handling all vehicles entrusted to us. However:",
        "We are not responsible for pre-existing damage to your vehicle. Our employees will note any visible pre-existing damage at check-in.",
        "We are not responsible for damage caused by Acts of God, weather, or events beyond our reasonable control.",
        "We are not liable for any personal belongings left in your vehicle. Remove all valuables before surrendering your keys.",
        "Our liability for any damage caused solely by our negligence is limited to the actual cash value of the damage, not to exceed reasonable repair costs."]),
    ("4. Payment", [
        "Valet fees are set by the venue or event and are non-negotiable. Payment is due prior to or at the time of vehicle retrieval. We accept major credit cards and other payment methods as displayed at the point of service."]),
    ("5. Ticket and Retrieval", [
        "A valet ticket will be issued at check-in. To retrieve your vehicle, present your ticket to a First Monarch Valet attendant. We will make every effort to retrieve your vehicle in a timely manner. Retrieval times may vary based on volume and parking configuration."]),
    ("6. Prohibited Uses", [
        "You agree not to provide false or misleading information at check-in, abandon your vehicle in our care for an unreasonable period without notice, or attempt to retrieve a vehicle without proper ticket verification."]),
    ("7. Intellectual Property", [
        "All branding, logos, content, and systems belonging to First Monarch Valet are protected intellectual property. You may not reproduce, distribute, or create derivative works without our express written permission."]),
    ("8. Dispute Resolution", [
        "Any disputes arising out of or relating to these Terms or our services shall first be addressed through good-faith negotiation. If unresolved, disputes shall be submitted to binding arbitration in accordance with applicable law. These Terms are governed by the laws of the state in which services are rendered, without regard to conflict of law principles."]),
    ("9. Limitation of Liability", [
        "To the fullest extent permitted by law, First Monarch Valet shall not be liable for any indirect, incidental, special, consequential, or punitive damages arising from your use of our services. Our total liability for any claim shall not exceed the amount paid by you for the valet service in question."]),
    ("10. Changes to These Terms", [
        'We reserve the right to update or modify these Terms at any time. Updated Terms will be posted with a revised "Last Updated" date. Your continued use of our services after any modification constitutes your acceptance of the updated Terms.']),
]


def page_legal(ctx, path, name, sections, meta):
    nodes = [business_schema(), breadcrumbs([("Home", "/"), (name, path)])]
    s = head(ctx, f"{name} | First Monarch Valet", meta, nodes) + header(ctx, "")
    s += f"""<section class="pagehead"><div class="wrap">{crumbs(ctx, [("Home", "/"), (name, path)])}
<h1>{e(name)}</h1><p class="lead">Last updated {LEGAL_UPDATED}</p></div></section>
<section><div class="wrap legaldoc">"""
    for h, paras in sections:
        s += f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in paras)
    n = len(sections) + 1
    s += f"""<h2>{n}. Contact Us</h2><p>Questions about this page? Contact First Monarch Valet at <a href="mailto:{C['email']}">{C['email']}</a> or {phone_link()}.</p>
</div></section>"""
    s += footer(ctx)
    return s


# --------------------------------------------------------------------------
# BUILD
# --------------------------------------------------------------------------
def pages():
    out = [("/", page_home), ("/services/", page_services), ("/service-areas/", page_areas),
           ("/about/", page_about), ("/contact/", page_contact),
           ("/privacy-policy/", lambda c: page_legal(c, "/privacy-policy/", "Privacy Policy", PRIVACY,
                "How First Monarch Valet collects, uses and protects the information you share through this website and our valet service.")),
           ("/terms-of-service/", lambda c: page_legal(c, "/terms-of-service/", "Terms of Service", TERMS,
                "Terms that apply to First Monarch Valet's valet parking services and this website."))]
    for sv in SERVICES:
        if sv["page"]:
            out.append(("/services/" + sv["slug"] + "/", lambda c, sv=sv: page_service(c, sv)))
    for ar in AREAS:
        out.append(("/service-areas/" + ar["slug"] + "/", lambda c, ar=ar: page_area(c, ar)))
    return out


def build(preview):
    out = os.path.join(HERE, "preview" if preview else "dist")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    shutil.copytree(os.path.join(SRC, "img"), os.path.join(out, "img"))
    shutil.copy(os.path.join(SRC, "favicon.ico"), out)
    shutil.copytree(os.path.join(SRC, "fonts"), os.path.join(out, "fonts"))
    shutil.copytree(os.path.join(SRC, "video"), os.path.join(out, "video"))
    os.makedirs(os.path.join(out, "css")); os.makedirs(os.path.join(out, "js"))
    open(os.path.join(out, "css", "site.css"), "w", encoding="utf-8").write(CSS.strip() + "\n")
    open(os.path.join(out, "js", "site.js"), "w", encoding="utf-8").write(JS.strip() + "\n")
    for path, fn in pages():
        ctx = Ctx(path, preview)
        d = os.path.join(out, path.strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(fn(ctx))
    open(os.path.join(out, "404.html"), "w", encoding="utf-8").write(page_404(Ctx("/", preview)))
    if preview:
        return out
    today = date.today().isoformat()
    urls = "".join(f"  <url><loc>{C['site_url']}{p}</loc><lastmod>{today}</lastmod></url>\n" for p, _ in pages())
    open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(os.path.join(out, C["indexnow_key"] + ".txt"), "w", encoding="utf-8").write(C["indexnow_key"])
    open(os.path.join(out, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {C['site_url']}/sitemap.xml\n")
    # Hosted on S3 + CloudFront (see deploy.sh). The firstmonarchvalet-router CloudFront function
    # handles /about -> /about/ and www -> bare domain, so no Netlify _redirects/_headers files.
    # His Bolt ticket app is not in use; when it is, give it its own subdomain (app.firstmonarchvalet.com).
    return out


if __name__ == "__main__":
    for pv in (False, True):
        print("built", build(pv))
