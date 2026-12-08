#!/usr/bin/env python3
"""CertRoute — which vaccine certificates does your route need?
Static build, fleet pattern. Colour #C62828. Checked 8 December 2026.
Facts from WHO/IHR, Saudi MoH pilgrim requirements, Pakistan NIMS/NADRA
notices and destination health ministries."""
import json, os, re

BASE = "https://certroute.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "8 December 2026"
DISCLAIMER = ("CertRoute gives general information from official health and border sources, "
              "checked on the date shown. It is not medical or legal advice. Vaccination decisions "
              "belong with your doctor; entry decisions belong to the border authority.")

NAV = [("Route checker", "/"), ("Yellow fever", "/yellow-fever-matrix/"), ("Polio & Pakistan", "/polio-leaving-pakistan/"),
       ("Umrah & Hajj", "/umrah-hajj-certificates/"), ("Validity", "/validity-windows/"), ("About", "/about/")]


def head(title, desc, path, ld_extra="", noindex=False):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"CertRoute","url":"' + BASE + '/"}')
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ''
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<meta name="msvalidate.01" content="1E87C6B7FD19545AFC1FB12AB9DDC39A">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-D4XEZLD08K"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', 'G-D4XEZLD08K');
</script>
<meta property="og:type" content="website">
<meta property="og:site_name" content="CertRoute">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="/assets/logo.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<meta name="theme-color" content="#C62828">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<header class="site-head">
  <a class="brand" href="/"><img class="brand-mark" src="/assets/logo.svg" alt="" width="38" height="38">Cert<span>Route</span></a>
  <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
</header>
<main>
<div class="ad-slot leader-slot" data-slot="page-top"></div>
"""


SISTERS = [
    ("Arrival Atlas", "A", "#0066FF", "https://arrival-atlas.pages.dev", "Digital arrival forms for every country, with your personal filing window"),
    ("ETA Atlas", "E", "#FFD500", "https://eta-atlas.pages.dev", "Every electronic travel authorisation (ETIAS, ETA, ESTA) checked for your trip"),
    ("Travel Rules Wire", "T", "#00695C", "https://travel-rules-wire.pages.dev", "Travel rule changes, logged and dated as they happen"),
]


def sisters():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}">'
        f'<span class="sister-mark">{m}</span><span class="sister-body"><strong>{n}</strong>'
        f'<span>{d}</span></span><span class="sister-go">Open →</span></a>'
        for n, m, c, u, d in SISTERS)
    return f"""<section class="sisters wrap">
  <p class="eyebrow">Related</p>
  <h2>Related sites</h2>
  <div class="sister-grid">{cards}</div>
</section>
"""



# ------------------------------------------------------------ fleet directory
# "All our websites" — the complete live fleet (FLEET_DIRECTORY_SPEC, 5 Dec 2026).
# Live since 5 Dec 2026: excluded from its own directory; all other 45 fleet sites listed.
DIRECTORY = [('Study & Scholarships',
  [('ScholarPath', 'https://web.scholarpath.workers.dev', 'Scholarships for Pakistani students'),
   ('Scholarship Deadline Wire',
    'https://scholarship-deadline-wire.pages.dev',
    'Verified scholarship deadlines, dated'),
   ('Meritwala', 'https://meritwala.pages.dev', 'MDCAT merit calculator'),
   ('GradeHisab', 'https://gradehisab.pages.dev', 'GPA & CGPA calculator'),
   ('Typing Test Hub', 'https://typingtesthub.pages.dev', 'Typing speed test & courses'),
   ('FundsProof', 'https://fundsproof.pages.dev', 'Proof-of-funds calculator for visas')]),
 ('Travel & Visas',
  [('ETA Atlas', 'https://eta-atlas.pages.dev', 'ETA, ESTA & ETIAS checker'),
   ('Arrival Atlas', 'https://arrival-atlas.pages.dev', 'Digital arrival forms guide'),
   ('Travel Rules Wire', 'https://travel-rules-wire.pages.dev', 'Travel rules, dated changes'),
   ('Descent Atlas', 'https://citizenship-atlas.pages.dev', 'Citizenship by descent checker'),
   ('Work-Abroad Finder', 'https://work-abroad-finder.pages.dev', 'Work abroad by passport & age'),
   ('UAE Fines Hub', 'https://uae-fines-hub.pages.dev', 'UAE fines & overstay costs'),
   ('Gulf Settlement Wire',
    'https://gulf-settlement-wire.pages.dev',
    'Gulf gratuity & settlement rights'),
   ('PaperChain', 'https://paperchain.pages.dev', 'Apostille & attestation chain builder'),
   ('CanIPackIt', 'https://canipackit.pages.dev', 'Food & customs packing checker'),
   ('Family Rights Atlas',
    'https://family-rights-atlas.pages.dev',
    'Spouse & dependant rights abroad')]),
 ('Creator Tools',
  [('CreatorFlow', 'https://creatorsflow-ai.pages.dev', 'Free tools for YouTubers'),
   ('SubtitleFlow', 'https://subtitleflow-ai.pages.dev', 'Subtitle tools & converters'),
   ('Creator Money Wire', 'https://creator-money-wire.pages.dev', 'YouTube pay & policy news'),
   ('YT Earnings', 'https://yt-earnings.pages.dev', 'YouTube money calculator'),
   ('PriceMyDeal', 'https://pricemydeal.pages.dev', 'Brand-deal price calculator'),
   ('CutMint', 'https://cutmint.pages.dev', 'Auto video editor in your browser'),
   ('SoundMint', 'https://soundmint-b7t.pages.dev', 'Beat maker & voice studio'),
   ('ToonMint', 'https://toonmint.pages.dev', 'Cartoon & animation maker'),
   ('PhotoMint', 'https://photomint.pages.dev', 'Photo editor & ID photos'),
   ('GuestMint', 'https://guestmint.pages.dev', 'Record podcast guests remotely'),
   ('ClipMint', 'https://clipmint-580.pages.dev', 'Shorts clipping & captions service')]),
 ('Money & Pakistan Tools',
  [('PakCalc', 'https://pakcalc.pages.dev', 'Pakistan income tax calculator'),
   ('BijliHisab', 'https://bijlihisab.pages.dev', 'Electricity bill calculator'),
   ('PhoneHisab', 'https://phonehisab.pages.dev', 'Mobile PTA tax calculator')]),
 ('Everyday Tools',
  [('Data File Workbench', 'https://datafileworkbench.pages.dev', 'Convert & clean data files'),
   ('PDF Tools Hub', 'https://pdftoolshub.pages.dev', 'PDF tools in your browser'),
   ('Image Tools Hub', 'https://imagetoolshub-38j.pages.dev', 'Image tools in your browser'),
   ('Text Tools Hub', 'https://texttoolshub.pages.dev', 'Word counter & text tools'),
   ('DraftMint', 'https://draftmint.pages.dev', 'Writing tools & word finder'),
   ('Datemint', 'https://datemint.pages.dev', 'Age & date calculators'),
   ('Qraftly', 'https://qraftly.pages.dev', 'QR code maker'),
   ('PehchanPhoto', 'https://pehchanphoto.pages.dev', 'ID photo maker')]),
 ('Fun & Entertainment',
  [('Playpocket', 'https://playpocket.pages.dev', '200 free browser games'),
   ('Dreamland', 'https://dreamlandhd.pages.dev', 'Free legal movies & anime'),
   ('Dreamland Audio', 'https://dreamland-audio.pages.dev', 'Free audiobooks read aloud'),
   ('AniMint', 'https://animint.pages.dev', 'Anime charts, seasons & manga'),
   ('Anime Watch-Order Wire',
    'https://anime-watch-order-wire.pages.dev',
    'Anime watch orders & filler skips'),
   ('Whirlpop', 'https://whirlpop.pages.dev', 'Spin wheel & name picker'),
   ('PartyMint', 'https://partymint.pages.dev', 'Multiplayer party games on phones')]),
 ('Hub', [('WebMint', 'https://webmintpk.pages.dev', 'All our sites in one hub')])]


def directory():
    def esc(s):
        return s.replace("&", "&amp;")
    groups = ""
    for gname, entries in DIRECTORY:
        links = "".join(
            f'<li><a href="{u}"><strong>{esc(n)}</strong> — {esc(l)}</a></li>'
            for n, u, l in entries)
        groups += f'<div class="fleet-group"><h3>{esc(gname)}</h3><ul>{links}</ul></div>'
    return ('<section class="fleet-dir" id="all-our-websites">\n'
            '  <p class="eyebrow">The fleet</p>\n'
            '  <h2>All our websites</h2>\n'
            '  <p class="small">Every free tool and guide in the WebMint fleet — one family, no sign-ups.</p>\n'
            f'  <div class="fleet-grid">{groups}</div>\n'
            '</section>\n')
def foot():
    return f"""<div class="ad-slot" data-slot="page-bottom"></div>
</main>
{sisters()}
<footer class="site-foot">
  <p><strong>CertRoute</strong> — the right certificates for the route you are actually flying. Rules checked {CHECKED}.</p>
  <p class="small">{DISCLAIMER}</p>
  <p class="small"><a href="/about/">About</a> · <a href="/privacy/">Privacy</a> · <a href="/#all-our-websites">All our websites</a> · <a href="https://araplhn.org/4/a59e08d38a721b832cd599c4eac21231" target="_blank" rel="sponsored noopener">Sponsored</a></p>
</footer>
<script src="/assets/js/ads.js" defer></script>
<script src="/assets/js/motion.js" defer></script>
</body>
</html>
"""



def breadcrumb_ld(title, path):
    label = title.split(" \u2014 ")[0].split(" | ")[0]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "CertRoute", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": label, "item": BASE + path}]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'

def page(title, desc, path, body, ld_extra=""):
    if path != "/":
        ld_extra = ld_extra + breadcrumb_ld(title, path)
        body = body.replace('<section class="hero">',
                            '<section class="hero"><p class="eyebrow">CertRoute guide</p>', 1)
    return head(title, desc, path, ld_extra) + body + (directory() if path == "/" else "") + foot()


TOOL_LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication",'
           '"name":"CertRoute certificate checker","applicationCategory":"HealthApplication","operatingSystem":"Any",'
           '"offers":{"@type":"Offer","price":"0"},"url":"' + BASE + '/"}</script>')

TOOL_HTML = """<section class="tool" id="checker">
  <p class="eyebrow">Route checker</p>
  <h2>The route checker</h2>
  <p>Tell it where you start, where you are going and why. It lists every certificate that route needs — with the validity window that makes it count.</p>
  <div class="tool-grid">
    <label>Flying from
      <select id="cr-origin"></select>
    </label>
    <label>Flying to
      <select id="cr-dest"></select>
    </label>
    <label>Trip type
      <select id="cr-trip"></select>
    </label>
    <label>Transit country, if any
      <select id="cr-transit"></select>
    </label>
    <label>Longest layover there
      <select id="cr-thours"><option value="short">Under 12 hours</option><option value="long">Over 12 hours</option></select>
    </label>
  </div>
  <p class="small">Flying direct? Leave the transit country empty.</p>
  <div id="cr-result" aria-live="polite"></div>
  <div class="tool-grid">
    <label>Traveller name (for the certificate wallet)
      <input type="text" id="cr-name" maxlength="60" placeholder="e.g. Amina" autocomplete="off">
    </label>
  </div>
  <p class="myroute-bar"><button type="button" class="btn" id="cr-save">Save this route to the wallet</button> <span id="cr-save-note" class="small" aria-live="polite"></span></p>
  <div id="cr-myroute"></div>
  <p class="small">Travelling as a family or group? Save one route per traveller — each keeps their own checklist in the certificate wallet above. Or <a href="/matrix/">browse the full route matrix</a> to see every origin × destination verdict at once.</p>
</section>
<script src="/assets/js/tool.js"></script>"""

FAQ_LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['
 '{"@type":"Question","name":"How long is a yellow fever certificate valid?","acceptedAnswer":{"@type":"Answer","text":"For life. Since the IHR amendment in force from 11 July 2016, the ICVP is valid for the life of the person vaccinated, starting 10 days after vaccination. Old certificates printed with a 10-year expiry are valid for life too."}},'
 '{"@type":"Question","name":"What polio certificate do I need to leave Pakistan?","acceptedAnswer":{"@type":"Answer","text":"A polio dose given 4 weeks to 12 months before departure, recorded on the NADRA-integrated certificate issued through NIMS for Rs 100. Since 14 September 2026 that integrated certificate has been mandatory for Hajj and Umrah pilgrims, starting at Karachi and extending to Peshawar, Islamabad and Lahore, and enforcement is expanding to other departures."}},'
 '{"@type":"Question","name":"Which vaccines does Saudi Arabia require for Umrah?","acceptedAnswer":{"@type":"Answer","text":"Meningococcal ACYW for every pilgrim, at least 10 days before arrival: conjugate (ACYW or pentavalent ACYWX) valid 5 years, polysaccharide valid 3 years. Pilgrims from listed polio countries also need a polio dose, and COVID-19 proof is required only for listed groups such as travellers over 65, pregnant women and people with specified chronic conditions (Saudi MoH Umrah 1447H, 2026)."}},'
 '{"@type":"Question","name":"Does Uganda still require a yellow fever certificate?","acceptedAnswer":{"@type":"Answer","text":"No. Uganda dropped its yellow fever certificate requirement on 2 October 2026."}},'
 '{"@type":"Question","name":"Can a layover create a yellow fever certificate requirement?","acceptedAnswer":{"@type":"Answer","text":"Yes. Many destinations count a transit of more than 12 hours in a yellow-fever-risk country as arriving from that country, so their certificate rule applies even if your origin is safe."}},'
 '{"@type":"Question","name":"Who must show COVID-19 proof for Umrah?","acceptedAnswer":{"@type":"Answer","text":"Only listed groups under the Saudi MoH Umrah 1447H (2026) requirements: pilgrims over 65, pregnant women, and people with specified chronic conditions. Accepted proof is one dose of an updated 2025-2026 vaccine, a completed primary series from 2021-2024, or laboratory-confirmed recovery during 2025."}}'
 ']}</script>')

PAGES = {}

PAGES["index.html"] = page(
    "CertRoute — Which Vaccine Certificates Does Your Trip Need?",
    "Route checker for yellow fever, polio and meningococcal certificates: origin × destination × trip type, with the validity windows and the 2026 rule changes (Uganda, Pakistan's NADRA certificate).",
    "/", f"""
<section class="hero-band on-deep">
  <div class="band-in">
  <p class="eyebrow">Vaccine certificates · Route checker</p>
  <h1>The right certificates <span>for your route.</span></h1>
  <p class="lede">A yellow fever certificate is not “for Africa” and a polio certificate is not “for Pakistanis” — each belongs to a specific route, with a specific validity window. One wrong date and the paper is worthless at the desk. Check your exact route.</p>
  <p class="small"><strong>Free — no sign-up, nothing leaves your device.</strong> The checker covers 16 origin options × 19 destinations × 7 trip types, plus the 12 route guides below, against rules checked 8 December 2026. Honest limit: it covers the certificates in its rule set — your airline and the destination’s health authority have the final word. Save a route and it becomes <a href="#checker">your own tick-off checklist</a> on this device — one per traveller in the certificate wallet. Prefer to browse? <a href="/matrix/">The full route matrix</a> shows every origin × destination verdict in one grid.</p>
  <div class="proof-row">
    <div class="stat"><span class="stat-n">16</span><span class="stat-l">origin options</span></div>
    <div class="stat"><span class="stat-n">19</span><span class="stat-l">destinations</span></div>
    <div class="stat"><span class="stat-n">7</span><span class="stat-l">trip types</span></div>
    <div class="stat"><span class="stat-n">12</span><span class="stat-l">route guides</span></div>
  </div>
  </div>
</section>
<div class="hero-overlap">
  <div class="checker-panel">
{TOOL_HTML}
  </div>
  <div class="route-panel">
    <p class="eyebrow">One real route, checked</p>
    <h3>Pakistan → Saudi Arabia, for Umrah</h3>
    <p class="rp-route">What the checker returns for this route — certificate by certificate.</p>
    <div class="rp-row"><span class="rp-tag req">Required</span><span class="rp-cert">Meningococcal ACYW</span><span class="rp-detail">For every Umrah pilgrim, at least 10 days before arrival. Conjugate valid 5 years; polysaccharide 3 years.</span></div>
    <div class="rp-row"><span class="rp-tag req">Required</span><span class="rp-cert">Polio (Pakistan exit rule)</span><span class="rp-detail">A dose 4 weeks to 12 months before departure, on the NADRA-integrated certificate.</span></div>
    <div class="rp-row"><span class="rp-tag req">Required</span><span class="rp-cert">Polio (Saudi arrival rule)</span><span class="rp-detail">At least one dose of bOPV or IPV before travel, whatever your age or previous vaccination status.</span></div>
    <div class="rp-row"><span class="rp-tag none">Not required</span><span class="rp-cert">Yellow fever</span><span class="rp-detail">This destination only requires one from travellers arriving from yellow-fever-risk countries.</span></div>
    <p><a href="/?origin=pakistan&amp;dest=saudi-arabia&amp;trip=umrah-hajj#checker">Open this route in the checker →</a></p>
  </div>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section class="band-tint">
  <div class="band-in">
  <p class="eyebrow">The certificates</p>
  <h2>The three certificates that decide boarding</h2>
  <div class="cards">
    <div class="card"><h3>Yellow fever</h3><p>Required by risk-country arrivals in most of Africa — and Uganda dropped its requirement in October 2026. <a href="/yellow-fever-matrix/">The matrix →</a></p></div>
    <div class="card"><h3>Polio — leaving Pakistan</h3><p>A dose 4 weeks–12 months before departure, on the NADRA-integrated certificate (Rs 100 via NIMS). Since 14 September 2026 it has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding. <a href="/polio-leaving-pakistan/">Pakistan rules →</a></p></div>
    <div class="card"><h3>Umrah & Hajj</h3><p>Meningococcal ACYW for every pilgrim, polio for affected-country travellers, both with strict windows. <a href="/umrah-hajj-certificates/">Pilgrim certificates →</a></p></div>
    <div class="card"><h3>The transit trap</h3><p>A 13-hour transit in the wrong airport can make you an “arrival from a risk country”. <a href="/transit-trap/">How it works →</a></p></div>
    <div class="card"><h3>Validity windows</h3><p>Yellow fever: life, from day 10. Polio: 4 weeks–12 months. Meningococcal: 3 or 5 years by type. <a href="/validity-windows/">All windows →</a></p></div>
    <div class="card"><h3>Airlines check first</h3><p>Your first certificate check is not the border — it is the check-in desk, and a refusal there ends the trip. <a href="/airlines-check-first/">How airline checks work →</a></p></div>
    <div class="card"><h3>Pakistan → UAE for work</h3><p>One certificate decides this route: Pakistan’s polio exit rule. <a href="/pakistan-to-uae-work/">The route →</a></p></div>
    <div class="card"><h3>Afghanistan → Pakistan</h3><p>Polio at both ends of the world’s last endemic corridor. <a href="/afghanistan-to-pakistan/">The route →</a></p></div>
    <div class="card"><h3>The yellow booklet</h3><p>Getting the ICVP — where, for how much, and why the printed certificate beats the app. <a href="/icvp-booklet/">Get the booklet →</a></p></div>
  </div>
  <p class="eyebrow">Rule changes</p>
  <h2>Changed recently</h2>
  <p>Uganda removed its yellow fever requirement on <strong>2 October 2026</strong>; Since <strong>14 September 2026</strong> the NADRA-integrated polio certificate has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding to other departures. Rules like these move quietly — the <a href="/country-change-log/">change log</a> tracks them, and every page here is dated.</p>
  </div>
</section>
<section>
  <p class="eyebrow">Questions</p>
  <h2>Certificate questions, answered from the official rules</h2>
  <h3>How long is a yellow fever certificate valid?</h3>
  <p>For life — starting 10 days after vaccination. The IHR amendment in force from 11 July 2016 made every ICVP valid for the life of the person vaccinated, including old certificates printed with a 10-year expiry.</p>
  <h3>What polio certificate do I need to leave Pakistan?</h3>
  <p>A dose given 4 weeks to 12 months before departure, on the NADRA-integrated certificate (Rs 100 via NIMS). Since 14 September 2026 that integrated certificate has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding to other departures. Print it — see <a href="/polio-leaving-pakistan/">the Pakistan page</a>.</p>
  <h3>Which certificates does Saudi Arabia require for Umrah?</h3>
  <p>Meningococcal ACYW for every pilgrim (conjugate or pentavalent ACYWX: 5 years; polysaccharide: 3 years; at least 10 days before arrival), a polio dose for pilgrims from listed countries, and COVID-19 proof only for listed groups. Full tables on the <a href="/umrah-hajj-certificates/">Umrah &amp; Hajj page</a>.</p>
  <h3>Does Uganda still require a yellow fever certificate?</h3>
  <p>No — Uganda dropped the requirement on 2 October 2026. Ghana and Nigeria still require one from <em>all</em> arrivals.</p>
  <h3>Can a layover create a requirement?</h3>
  <p>Yes — a transit over 12 hours in a risk country can make you an “arrival from a risk country”. See <a href="/transit-trap/">the transit trap</a>.</p>
  <h3>For health advice, see a clinic</h3>
  <p>CertRoute covers certificates checked at borders — border law, not medicine. Whether a vaccine is right for you is a question for a doctor or travel clinic.</p>
</section>
<section class="closing-band on-deep">
  <div class="band-in">
  <p class="eyebrow">Before you fly</p>
  <h2>The right certificates for your route.</h2>
  <p>Check the exact route — origin, destination, trip type — and save it as your own tick-off checklist before you book, vaccinate or fly.</p>
  <p><a class="btn-on-deep" href="#checker">Check your route</a></p>
  <p class="small">CertRoute gives general information from official health and border sources — it is not medical or legal advice. Your airline and the destination’s health authority have the final word.</p>
  </div>
</section>""", TOOL_LD + FAQ_LD)

PAGES["yellow-fever-matrix/index.html"] = page(
    "Yellow Fever Certificate Matrix — Who Requires It, From Whom",
    "The country-by-country matrix: which destinations require a yellow fever certificate from all arrivals, which only from risk-country arrivals, and Uganda's October 2026 removal.",
    "/yellow-fever-matrix/", """
<section class="hero"><h1>The yellow fever matrix: <span>it depends where you start</span></h1>
<p class="lede">Almost no country asks every traveller for a yellow fever certificate. Almost every risk-adjacent country asks travellers arriving from a risk country. That single distinction is the whole matrix.</p></section>
<section>
<table>
<tr><th>Destination</th><th>Certificate required from</th></tr>
<tr><td>Nigeria · Ghana</td><td><strong>All arrivals</strong> (age 9 months+)</td></tr>
<tr><td>Ethiopia</td><td>Arrivals from risk countries</td></tr>
<tr><td>Kenya · Tanzania · Rwanda</td><td>Arrivals from risk countries</td></tr>
<tr><td>Zambia · Zimbabwe · Botswana · Namibia · South Africa</td><td>Arrivals from risk countries (incl. long transits)</td></tr>
<tr><td>Saudi Arabia · India · Pakistan</td><td>Arrivals from risk countries</td></tr>
<tr><td>Uganda</td><td><strong>Nobody — requirement dropped 2 October 2026</strong></td></tr>
<tr><td>Brazil</td><td>Nobody — vaccination recommended, certificate not required</td></tr>
<tr><td>UK · USA · UAE</td><td>Nobody</td></tr>
</table>
<h2>The certificate itself</h2>
<p>The International Certificate of Vaccination (the yellow booklet, ICVP) becomes valid <strong>10 days after vaccination</strong> and — since the IHR amendment in force from 11 July 2016 — is <strong>valid for the life of the person vaccinated</strong>. Old certificates with a 10-year expiry printed on them are still valid for life; an officer who says otherwise is reading the paper, not the rule. If your trip is in 6 days and you have never been vaccinated, no certificate can be valid in time — vaccinate anyway and expect the destination’s quarantine discretion, or move the trip.</p>
<p><a href="/">Check your route →</a></p>
</section>""")

PAGES["matrix/index.html"] = page(
    "Route Matrix — Every Origin × Destination Certificate Verdict",
    "Browse the full CertRoute grid: every origin × destination pair with its certificate verdict class for your trip type, each cell opening the checker pre-filled with that route.",
    "/matrix/", """
<section class="hero"><h1>The route matrix: <span>every pair, one grid</span></h1>
<p class="lede">The whole checker dataset, made visible. This grid covers <strong><span id="mx-n-origins">…</span> origins × <span id="mx-n-dests">…</span> destinations = <span id="mx-n-pairs">…</span> route pairs</strong>, and with all <span id="mx-n-trips">…</span> trip types the checker answers <strong><span id="mx-n-combos">…</span> verified combinations</strong>. Every cell is computed live from the same rules the checker itself uses — pick a cell and the checker opens pre-filled with that pair and recomputes the full verdict for you.</p>
<p class="small">Honest limit: the grid shows the certificates in CertRoute’s rule set — your airline and the destination’s health authority have the final word. Rules checked 8 December 2026.</p></section>
<section>
<div class="matrix-filters">
  <label>Trip type
    <select id="mx-trip"></select>
  </label>
  <label>Flying from
    <select id="mx-origin"></select>
  </label>
  <label>Flying to
    <select id="mx-dest"></select>
  </label>
  <label>Verdict
    <select id="mx-verdict">
      <option value="">All verdicts</option>
      <option value="required">Required</option>
      <option value="recommended">Recommended / carry it</option>
      <option value="none">Not required</option>
    </select>
  </label>
</div>
<p class="small" id="mx-shown" aria-live="polite"></p>
<div class="matrix-wrap" id="matrix-grid"></div>
<p class="small">A cell’s class is the strongest verdict the checker returns for that pair: “Required” if any certificate is required, “Recommended / carry it” if none is required but at least one is recommended, otherwise “Not required”. Open any cell for the certificate-by-certificate detail. Information, not medical or legal advice — your airline and the destination’s health authority have the final word.</p>
<p><a href="/">Open the route checker →</a></p>
</section>
<script src="/assets/js/tool.js"></script>
<script src="/assets/js/matrix.js"></script>""")

PAGES["polio-leaving-pakistan/index.html"] = page(
    "Polio Certificate for Leaving Pakistan — The 4-Week to 12-Month Rule",
    "Every traveller leaving Pakistan needs a polio dose 4 weeks to 12 months before departure, on the NADRA-integrated certificate (Rs 100 via NIMS). Since 14 September 2026 it has been mandatory for Hajj and Umrah pilgrims, with enforcement expanding.",
    "/polio-leaving-pakistan/", """
<section class="hero"><h1>Leaving Pakistan: <span>the polio dose is an exit rule</span></h1>
<p class="lede">Pakistan is one of the last two polio-endemic countries, so the certificate is checked on the way OUT — at the Pakistani airport, before your destination ever sees you.</p></section>
<section>
<h2>The rule</h2>
<ul>
<li><strong>Who:</strong> all travellers departing Pakistan internationally, any destination.</li>
<li><strong>What:</strong> one polio dose (OPV or IPV) given <strong>at least 4 weeks and at most 12 months</strong> before departure.</li>
<li><strong>Proof:</strong> the NADRA-integrated vaccination certificate, issued through NIMS for a fee of <strong>Rs 100</strong>. Since <strong>14 September 2026</strong>, a Border Health Services directive has made that integrated certificate mandatory for Hajj and Umrah pilgrims — starting at Karachi and extending to Peshawar, Islamabad and Lahore; Karachi’s deadline was extended to 25 September 2026, with manual certificates valid until then — and enforcement is expanding to other departures. The exit-dose rule itself (4 weeks–12 months) applies to all departures under the WHO recommendations.</li>
<li><strong>Carry the printout.</strong> App screens fail at counters; paper does not.</li>
</ul>
<h2>Where to get the dose</h2>
<p>District health facilities, designated vaccination centres and airport health counters issue the dose and the certificate. If your last dose was more than 12 months ago, you need a fresh one — the window is a window, and last year’s certificate has expired even though the card looks identical.</p>
<h2>The traps</h2>
<ul>
<li>Dose taken 2 weeks before flying: too recent — the 4-week floor is real.</li>
<li>Certificate without the NADRA integration: increasingly refused at check-in since September 2026.</li>
<li>Assuming children are exempt: the recommendation covers all travellers; check the current NIMS guidance for infants on your exact route.</li>
</ul>
<p><a href="/saudi-arrival-checks-pakistanis/">Flying to Saudi? The arrival side has its own polio rule →</a></p>
</section>""")

PAGES["polio-afghanistan-long-stay/index.html"] = page(
    "Polio, Afghanistan & Long Stays — The Other Endemic Country and the 4-Week Rule",
    "Afghanistan's exit vaccination rule, and the mirror-image trap: visitors who stay in Pakistan or Afghanistan over 4 weeks need a polio dose before they leave.",
    "/polio-afghanistan-long-stay/", """
<section class="hero"><h1>The other endemic country — <span>and the long-stay mirror rule</span></h1>
<p class="lede">Pakistan and Afghanistan are the world’s last two polio-endemic countries, linked by the same WHO temporary recommendations. And the rule has a mirror side that catches visitors by surprise.</p></section>
<section>
<h2>Leaving Afghanistan</h2>
<p>Travellers departing Afghanistan are required to show a polio dose given <strong>4 weeks to 12 months</strong> before departure; vaccination is also offered at border crossing points. Arrive at the border vaccinated, with a certificate — relying on the border post is a gamble on its stock and its queue.</p>
<h2>The mirror rule: long stays</h2>
<p>Anyone who stays in Pakistan or Afghanistan for <strong>more than 4 weeks</strong> needs a polio dose in the same 4-week-to-12-month window before they LEAVE — even if their home country is polio-free and they needed nothing to enter. The classic victim: the consultant, aid worker or visiting relative who discovers the rule at the departure gate in month three.</p>
<h2>Still in force — November 2026</h2>
<p>The WHO Polio IHR Emergency Committee’s 46th meeting (30 September 2026; statement published 13 November 2026) again concluded that international poliovirus spread remains a Public Health Emergency of International Concern and extended the temporary recommendations for a further three months — the exit-dose and long-stay rules on this page remain in force. The Committee records Afghanistan and Pakistan as a single epidemiological bloc, with all-age vaccination continuing at border crossing points between the two countries.</p>
<h2>Why the rule exists</h2>
<p>Exported poliovirus from the endemic reservoir has seeded outbreaks on three continents. The exit-dose system is the firewall: it makes every departing traveller a dead end for the virus. It will end when endemic transmission does — until then, it is a permanent feature of travel to and from both countries.</p>
<p><a href="/">Check your route →</a></p>
</section>""")

PAGES["umrah-hajj-certificates/index.html"] = page(
    "Umrah & Hajj Certificates — Meningococcal ACYW, Polio and the Windows",
    "Saudi pilgrim health requirements: meningococcal ACYW (conjugate 5 years / polysaccharide 3 years, 10+ days before arrival), polio for affected-state travellers, yellow fever from risk countries.",
    "/umrah-hajj-certificates/", """
<section class="hero"><h1>Umrah & Hajj: <span>two certificates, three windows</span></h1>
<p class="lede">Saudi Arabia’s pilgrim health rules are the most precise in travel medicine — and the most commonly failed on a technicality. Here they are exactly as the Saudi Ministry of Health publishes them.</p></section>
<section>
<h2>Meningococcal ACYW — every pilgrim</h2>
<ul>
<li>Required for every Umrah pilgrim, from every country (Saudi MoH, <em>Health Requirements for Umrah 1447H (2026)</em>).</li>
<li>Given <strong>at least 10 days before arrival</strong>.</li>
<li><strong>Conjugate vaccine</strong> — quadrivalent ACYW <em>or the pentavalent ACYWX conjugate</em>: certificate valid <strong>5 years</strong>. <strong>Polysaccharide:</strong> valid <strong>3 years</strong>. Certificate silent on the type? It is read as <strong>3 years</strong>.</li>
<li>The certificate must clearly show the vaccine name and the date given — the origin country’s health authority is instructed to make sure of it.</li>
</ul>
<h2>Polio — pilgrims from listed states (Saudi MoH 1447H tables)</h2>
<ul>
<li><strong>Table 2 — at least one dose of bOPV or IPV</strong>, whatever your age or previous vaccination status: Afghanistan, Pakistan, Mozambique, DR Congo and Guinea. The document recommends IPV within the previous 12 months (OPV within the previous 6 months), at least 4 weeks before arrival.</li>
<li><strong>Table 3 — at least one dose of IPV</strong> (a type-2-containing OPV certificate is accepted if IPV is unavailable): Angola, Benin, Burkina Faso, Cameroon, Central African Republic, Chad, Congo, DR Congo, Ethiopia, Guinea, Kenya, Liberia, Mali, Mauritania, Niger, Nigeria, Sierra Leone, Somalia, South Sudan, Tanzania, Indonesia, Palestine and Yemen.</li>
<li>Pakistani pilgrims: the Saudi rule sits ON TOP of Pakistan’s own exit rule — one dose can satisfy both if its date falls inside both windows.</li>
</ul>
<h2>COVID-19 — required only for listed groups</h2>
<p>The 1447H requirements ask for proof of COVID-19 vaccination or immunity <strong>only</strong> from pilgrims who are over 65, pregnant, or living with a listed chronic condition (chronic heart, respiratory or kidney disease, hereditary blood disorders, immunodeficiency, cancer, chronic neurological disease). Accepted proof: one dose of an updated 2025–2026 vaccine, a completed primary series from 2021–2024, or laboratory-confirmed recovery during 2025. Pilgrims outside those groups are not asked for COVID-19 proof.</p>
<h2>Hajj 2027 season — what is published so far</h2>
<p>The Saudi MoH pilgrim document is re-issued by Hijri year. The current published edition is the Umrah 1447H (2026) document used throughout this page; no separate 1448H edition had been published on the Ministry’s site when this page was checked on 8 December 2026. Treat the 1447H windows as the working rule and re-check before a Hajj-season trip — when a new edition appears, this page and the <a href="/country-change-log/">change log</a> will record it.</p>
<h2>Yellow fever — pilgrims from risk countries</h2>
<p>Arrivals from yellow-fever-risk countries need the ICVP, valid from 10 days after vaccination, for life.</p>
<h2>Recommended, not required</h2>
<p>Seasonal influenza — strongly recommended for pilgrims, especially older travellers and those with chronic conditions. Crowded rituals in winter are exactly the exposure it prevents.</p>
<p><a href="/saudi-arrival-checks-pakistanis/">The Pakistan-to-Saudi route, end to end →</a></p>
</section>""")

PAGES["saudi-arrival-checks-pakistanis/index.html"] = page(
    "Saudi Arrival Checks for Pakistanis — Both Ends of the Route",
    "A Pakistani pilgrim or worker faces two polio systems on one route: Pakistan's exit certificate and Saudi Arabia's arrival requirement. How the dates line up.",
    "/saudi-arrival-checks-pakistanis/", """
<section class="hero"><h1>Pakistan → Saudi Arabia: <span>checked at both ends</span></h1>
<p class="lede">No route in this guide is double-checked like this one. Pakistan verifies your polio dose on exit; Saudi Arabia verifies it again on arrival — against a slightly different window.</p></section>
<section>
<h2>The two windows</h2>
<table>
<tr><th></th><th>Pakistan exit</th><th>Saudi arrival</th></tr>
<tr><td>Dose timing</td><td>4 weeks – 12 months before departure</td><td>At least one dose before travel; recommended ≥4 weeks before arrival, IPV within 12 months / OPV within 6 months</td></tr>
<tr><td>Proof</td><td>NADRA-integrated certificate (NIMS, Rs 100)</td><td>Vaccination certificate / ICVP</td></tr>
<tr><td>Checked by</td><td>Pakistani airport health & airline desks</td><td>Saudi border health control</td></tr>
</table>
<h2>The one-dose solution</h2>
<p>A single <strong>IPV dose taken 4–8 weeks before departure</strong> satisfies both for most trips: it meets Pakistan’s hard window — the 4-week floor and the 12-month ceiling are requirements — and it also lands inside Saudi Arabia’s recommended window, because the Saudi timing is a recommendation in the MoH document, not a second hard rule. OPV takers should watch Saudi’s tighter recommended 6-month window. Take the dose, take the NADRA certificate, print two copies, and put one in each bag.</p>
<h2>Umrah on top</h2>
<p>Pilgrims add the meningococcal ACYW rule (10+ days before arrival; 3- or 5-year validity by vaccine type) — full details on the <a href="/umrah-hajj-certificates/">Umrah & Hajj page</a>. Workers and visitors skip meningococcal but keep both polio checks.</p>
<p><a href="/">Check another route →</a></p>
</section>""")

PAGES["validity-windows/index.html"] = page(
    "Vaccine Certificate Validity Windows — Every Rule on One Page",
    "Yellow fever: life from day 10. Polio: 4 weeks to 12 months (Saudi OPV: 6 months). Meningococcal: 3 or 5 years. The windows that make a certificate count.",
    "/validity-windows/", """
<section class="hero"><h1>Validity windows: <span>a certificate is a date range</span></h1>
<p class="lede">Most certificate failures are not missing vaccines — they are right vaccines on wrong dates. Every window in this guide, on one page.</p></section>
<section>
<table>
<tr><th>Certificate</th><th>Becomes valid</th><th>Expires</th></tr>
<tr><td>Yellow fever (ICVP)</td><td>10 days after vaccination</td><td><strong>Never</strong> — valid for life (IHR amendment, in force 11 July 2016)</td></tr>
<tr><td>Polio — Pakistan/Afghanistan exit</td><td>4 weeks after the dose</td><td>12 months after the dose</td></tr>
<tr><td>Polio — Saudi arrival</td><td>4 weeks after the dose</td><td>IPV: 12 months · OPV: 6 months</td></tr>
<tr><td>Meningococcal ACYW — conjugate</td><td>10 days before arrival (must precede travel)</td><td>5 years</td></tr>
<tr><td>Meningococcal ACYWX — pentavalent conjugate</td><td>10 days before arrival</td><td>5 years (Saudi MoH Umrah 1447H, 2026)</td></tr>
<tr><td>COVID-19 proof — Umrah, listed groups only</td><td>Before arrival</td><td>Updated 2025–2026 dose · primary series 2021–2024 · or lab-confirmed recovery in 2025</td></tr>
<tr><td>Meningococcal ACYW — polysaccharide</td><td>10 days before arrival</td><td>3 years (also the default if the type is unstated)</td></tr>
</table>
<h2>Check your own dates</h2>
<p>Pick the certificate, enter the date on the certificate and the date you travel, and this checks the pair against the windows above.</p>
<div class="tool-grid">
  <label>Certificate
    <select id="dw-cert">
      <option value="yellow-fever">Yellow fever</option>
      <option value="polio-exit">Polio — Pakistan/Afghanistan exit</option>
      <option value="polio-saudi">Polio — Saudi arrival</option>
      <option value="meningococcal">Meningococcal ACYW</option>
    </select>
  </label>
  <label id="dw-opt-wrap">Vaccine type
    <select id="dw-opt"></select>
  </label>
  <label>Vaccination date
    <input type="date" id="dw-dose">
  </label>
  <label>Travel / arrival date
    <input type="date" id="dw-travel">
  </label>
</div>
<p><button type="button" class="btn" id="dw-go">Check my dates</button></p>
<div id="dw-result" aria-live="polite"></div>
<p class="small">Counted in whole days from the dates you enter, using the windows on this page. The Saudi polio window is a recommendation in the MoH document; the others are requirements.</p>
<script src="/assets/js/tool.js"></script>
<script>
(function () {
  var OPTS = {
    "meningococcal": [["conjugate", "Conjugate (ACYW / ACYWX)"], ["polysaccharide", "Polysaccharide"], ["unstated", "Type not stated on certificate"]],
    "polio-saudi": [["ipv", "IPV"], ["opv", "OPV / bOPV"]]
  };
  var cert = document.getElementById("dw-cert");
  var wrap = document.getElementById("dw-opt-wrap");
  var opt = document.getElementById("dw-opt");
  function rebuild() {
    var list = OPTS[cert.value] || null;
    opt.innerHTML = "";
    if (list) {
      wrap.style.display = "";
      list.forEach(function (pair) {
        var o = document.createElement("option");
        o.value = pair[0];
        o.textContent = pair[1];
        opt.appendChild(o);
      });
    } else {
      wrap.style.display = "none";
    }
  }
  cert.addEventListener("change", rebuild);
  rebuild();
  document.getElementById("dw-go").addEventListener("click", function () {
    var out = document.getElementById("dw-result");
    var dose = document.getElementById("dw-dose").value;
    var travel = document.getElementById("dw-travel").value;
    var fn = (window.CertRoute && window.CertRoute.doseWindow) || null;
    var res = fn ? fn(cert.value, dose, travel, opt.value) : null;
    if (!res) {
      out.innerHTML = '<div class="verdict"><p>Enter both dates first.</p></div>';
      return;
    }
    var status = (typeof res === "object") ? (res.status || res.kind || res.verdict || "") : "";
    var text = (typeof res === "object") ? (res.text || res.message || "") : String(res);
    var cls = (status === "too-early" || status === "too-old") ? "v-banned" : "v-allowed";
    out.innerHTML = "";
    var d = document.createElement("div");
    d.className = "verdict " + cls;
    d.textContent = text;
    out.appendChild(d);
  });
})();
</script>
<h2>Reading your own booklet</h2>
<ul>
<li>The date that matters is the <strong>vaccination date</strong>, not the certificate issue date.</li>
<li>An old yellow fever certificate stamped “valid 10 years” is valid for life — the 2016 amendment rewrote every existing certificate.</li>
<li>For meningococcal, if the vaccine type is not written, Saudi reads it as polysaccharide: ask the clinic to record the type.</li>
<li>Count windows from your <strong>arrival date</strong> at the destination, not your departure date — long routings shift the maths.</li>
</ul>
<p><a href="/">Check your route →</a></p>
</section>""")

PAGES["transit-trap/index.html"] = page(
    "The Transit Trap — How a Stopover Creates a Certificate Requirement",
    "Transiting over 12 hours through a yellow-fever-risk country can make you an 'arrival from a risk country' at your final destination — even from a safe origin.",
    "/transit-trap/", """
<section class="hero"><h1>The transit trap: <span>you never entered the country — its rules apply anyway</span></h1>
<p class="lede">Your origin is safe, your destination only asks risk-country arrivals for a yellow fever certificate — and you are refused boarding. The missing fact: your 14-hour transit sat in a risk country.</p></section>
<section>
<h2>How it works</h2>
<p>Many destinations count a transit of <strong>more than 12 hours</strong> in a risk country as arriving FROM that country. South Africa’s rule is the famous one; Kenya and others apply similar logic. The certificate requirement follows the transit, not your passport.</p>
<h2>The classic routings</h2>
<ul>
<li>South Asia → <strong>Addis Ababa (long layover)</strong> → South Africa or Southern Africa.</li>
<li>Europe → <strong>Nairobi (overnight)</strong> → Zambia, Zimbabwe or Botswana.</li>
<li>Any origin → <strong>São Paulo or Bogotá-region hubs</strong> → onward to a strict destination.</li>
</ul>
<h2>The defences</h2>
<ol>
<li>Tell the route checker your transit country and layover length — it applies the transit rules, including the destinations that count any transit, however short.</li>
<li>If the trip matters and the layover is long, get vaccinated at least 10 days out and carry the ICVP: it is valid for life and ends the argument forever.</li>
<li>Shorten the layover below 12 hours or reroute through a non-risk hub (Gulf hubs are the usual fix).</li>
<li>Never rely on “I stayed airside” — most rules count time, not immigration stamps.</li>
</ol>
<p><a href="/">Check your route, transit included →</a></p>
</section>""")

PAGES["country-change-log/index.html"] = page(
    "Certificate Rules Change Log — WHO Polio Extension Nov 2026, Saudi 1447H, Uganda 2026",
    "Dated log of certificate-rule changes: WHO polio extension (Nov 2026), Saudi 1447H Umrah rules, Uganda drops yellow fever, Pakistan's NADRA certificate.",
    "/country-change-log/", """
<section class="hero"><h1>The change log: <span>certificate rules move quietly</span></h1>
<p class="lede">Nobody announces these changes to travellers. They surface as a refused boarding pass. This log records every change we verify, with its date.</p></section>
<section>
<table>
<tr><th>Date</th><th>Change</th></tr>
<tr><td>13 Nov 2026</td><td><strong>WHO</strong> publishes the statement of the 46th Polio IHR Emergency Committee (meeting 30 Sep 2026): polio remains a Public Health Emergency of International Concern and the temporary recommendations — including the 4-week-to-12-month exit dose for Pakistan and Afghanistan — are extended for a further three months.</td></tr>
<tr><td>2026 (1447H edition)</td><td><strong>Saudi Arabia (MoH)</strong> Umrah health requirements for 1447H: the pentavalent meningococcal ACYWX conjugate is accepted alongside ACYW (5-year validity); polio is set out in two tables — bOPV/IPV for Afghanistan, Pakistan, Mozambique, DR Congo and Guinea, IPV for a 23-country Table 3 list; COVID-19 proof is required only for listed groups (over 65, pregnant, specified chronic conditions).</td></tr>
<tr><td>2 Oct 2026</td><td><strong>Uganda</strong> drops its yellow fever certificate requirement for arriving travellers (NCIC notice).</td></tr>
<tr><td>14 Sep 2026</td><td><strong>Pakistan</strong> begins enforcing the NADRA-integrated polio certificate, starting with Karachi and Umrah traffic; Karachi’s deadline was extended to 25 September 2026, with manual certificates valid until then, and enforcement extended to Peshawar, Islamabad and Lahore.</td></tr>
<tr><td>11 Jul 2016</td><td><strong>Worldwide (IHR amendment):</strong> yellow fever certificates become valid for the life of the traveller; all existing certificates are extended automatically.</td></tr>
</table>
<h2>How to use a change log</h2>
<p>Before any trip that needs a certificate, check the log’s latest entries against your departure date — a rule that changed last month will not be in the guidebook, the agent’s script or last year’s blog post. It will be in force at the desk. We re-verify this site’s rules on a rolling basis and date every page.</p>
<p><a href="/">Check your route →</a></p>
</section>""")

PAGES["icvp-booklet/index.html"] = page(
    "Getting the ICVP Yellow Booklet — Where, How and What It Must Show",
    "The International Certificate of Vaccination or Prophylaxis: where to get vaccinated and certified, what a valid entry looks like, and replacing a lost booklet.",
    "/icvp-booklet/", """
<section class="hero"><h1>The yellow booklet: <span>small card, strict format</span></h1>
<p class="lede">The ICVP — the yellow card or booklet — is the only format border health officers are required to accept for yellow fever. A vaccination record on plain paper, however official it looks, is not the same document.</p></section>
<section>
<h2>Where to get it</h2>
<ul>
<li><strong>Yellow fever</strong> can only be certified by designated yellow fever vaccination centres — the vaccine and the stamp live together. In Pakistan, government-designated centres and major hospitals run these clinics.</li>
<li><strong>Polio</strong> in Pakistan is certified through the NIMS/NADRA-integrated system (fee Rs 100).</li>
<li><strong>Meningococcal</strong> for pilgrims is recorded on the ICVP or the pilgrim health card by the administering clinic — ask for the vaccine TYPE to be written.</li>
</ul>
<h2>What a valid entry shows</h2>
<ul>
<li>Your name exactly as in your passport, vaccine name and manufacturer, batch number, date, and the centre’s official stamp and clinician signature.</li>
<li>For yellow fever: the entry that makes the certificate live 10 days later — and for life.</li>
</ul>
<h2>Lost booklet</h2>
<p>The issuing centre keeps records and can re-issue. Without records, the honest route is re-vaccination: yellow fever and meningococcal can be re-given safely in the usual case — your doctor decides. Photograph every page of the new booklet the day you get it; a photo does not replace the original at the desk, but it makes replacement a paperwork exercise instead of a medical one.</p>
<p><a href="/">Check your route →</a></p>
</section>""")


PAGES["airlines-check-first/index.html"] = page(
    "Airlines Check Before the Border Does — Certificate Checks at Check-In",
    "Your first certificate check is the airline desk, not the border: Pakistan's NADRA-integrated certificate checks since September 2026 and a printable pre-flight checklist.",
    "/airlines-check-first/", """
<section class="hero"><h1>Airlines check <span>before the border does</span></h1>
<p class="lede">Travellers picture a border officer asking for their certificates. In practice the first — and usually decisive — check happens at the airline check-in desk, before boarding. A refusal there ends the trip, whatever the destination would have decided.</p></section>
<section>
<h2>Why airlines check</h2>
<p>Carriers are fined and made to fly refused passengers back, so they verify travel documents — including the certificates a destination legally requires — before issuing a boarding pass. The WHO temporary recommendations make the same point from the other end: states infected with poliovirus should restrict, at the point of departure, the travel of any resident lacking documentation of appropriate polio vaccination, at every point of departure and by every means of transport.</p>
<h2>What has actually happened in 2026</h2>
<ul>
<li><strong>Pakistan, from 14 September 2026:</strong> a Border Health Services directive, announced to passengers through airlines (PIA), made the NADRA-integrated vaccination certificate mandatory for Hajj and Umrah pilgrims. Enforcement began at Karachi — whose deadline was extended to 25 September 2026, with manual certificates valid until then — and extended to Peshawar, Islamabad and Lahore, and is expanding to other departures.</li>
<li><strong>Umrah meningitis:</strong> the September 2026 Border Health Services directive covered the pilgrim vaccines, including the meningococcal entry on the NADRA-integrated certificate, and was announced to passengers through airlines (PIA) — so the Saudi meningococcal rule can be checked in Pakistan, before departure, not only on arrival in the Kingdom.</li>
<li><strong>Saudi Arabia’s instruction to origin countries:</strong> the MoH Umrah 1447H document directs health authorities in the pilgrim’s country of origin to ensure vaccination is inside its validity period and that the vaccine name and date are clearly written on the certificate — a paperwork standard set for the desk that checks it first.</li>
</ul>
<h2>The printable pre-flight checklist</h2>
<ol>
<li>Run your exact route through the <a href="/">checker</a> — origin, destination, trip type, and any transit over 12 hours.</li>
<li>Count every window from your <strong>arrival date</strong>: yellow fever live from day 10; polio dose 4 weeks–12 months old; meningococcal at least 10 days old and inside its 3- or 5-year validity.</li>
<li>Check the certificate itself: name exactly as in the passport, vaccine name and type written (meningococcal type decides 3 vs 5 years), date, stamp and signature.</li>
<li>Leaving Pakistan: download the NADRA-integrated certificate from NIMS and <strong>print two copies</strong> — one with your passport, one in a second bag.</li>
<li>Photograph every page. A photo will not board you, but it turns a lost booklet into a paperwork problem instead of a medical one.</li>
<li>Arrive early enough to use the airport health counter if a record is missing — arguing at the gate has never issued a certificate.</li>
</ol>
<p>For health advice — whether a vaccine is right for you — see a clinic. This page is about the paperwork the desk will ask for.</p>
<p><a href="/">Check your route →</a></p>
</section>""")

PAGES["pakistan-to-uae-work/index.html"] = page(
    "Pakistan to UAE for Work — The Certificates on This Route",
    "The Pakistan → UAE work route, certificate by certificate: Pakistan's polio exit rule and NADRA certificate decide boarding; no yellow fever certificate is required from a Pakistan origin.",
    "/pakistan-to-uae-work/", """
<section class="hero"><h1>Pakistan → UAE for work: <span>one certificate decides it</span></h1>
<p class="lede">Workers on this route ask about a shelf of vaccines. The certificate that is actually checked is one: the polio dose Pakistan requires on the way out.</p></section>
<section>
<h2>Required: the Pakistan polio exit rule</h2>
<ul>
<li>One polio dose (OPV or IPV) given <strong>4 weeks to 12 months before departure</strong> — it applies to every international departure from Pakistan, workers included, whatever the destination.</li>
<li>Proof is the <strong>NADRA-integrated certificate</strong> from NIMS (fee Rs 100), checked by the airline before boarding; since 14 September 2026 the integrated certificate has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding to other departures — see <a href="/airlines-check-first/">how airline checks work</a>.</li>
<li>Full steps: <a href="/polio-leaving-pakistan/">Polio certificate for leaving Pakistan</a>.</li>
</ul>
<h2>Not required on this route</h2>
<ul>
<li><strong>Yellow fever:</strong> the UAE requires a certificate only from arrivals from yellow-fever-risk countries. Pakistan is not a risk country, so a direct Pakistan → UAE routing needs none. A routing with a transit over 12 hours in a risk country can change that — read <a href="/transit-trap/">the transit trap</a>.</li>
<li><strong>Meningococcal ACYW:</strong> a pilgrim requirement. It applies to Umrah and Hajj travel to Saudi Arabia, not to UAE work travel.</li>
</ul>
<h2>Staying, then flying home — and back</h2>
<p>The polio window is 12 months. A worker who took the dose just before leaving Pakistan and returns a year later for the next contract will usually need a fresh dose inside the window before that next departure. Keep the NIMS record current rather than re-starting at the airport.</p>
<p><a href="/">Check another route →</a></p>
</section>""")

PAGES["afghanistan-to-pakistan/index.html"] = page(
    "Afghanistan to Pakistan — Polio Rules at Both Ends of the Corridor",
    "The Afghanistan → Pakistan route: Afghanistan's polio exit dose, vaccination at border crossing points, and the long-stay rule that applies before leaving Pakistan again.",
    "/afghanistan-to-pakistan/", """
<section class="hero"><h1>Afghanistan → Pakistan: <span>the last endemic corridor</span></h1>
<p class="lede">Afghanistan and Pakistan are the world’s last two polio-endemic countries, and the WHO treats them as a single epidemiological bloc. Travel between them is vaccinated travel.</p></section>
<section>
<h2>Leaving Afghanistan</h2>
<ul>
<li>Travellers departing Afghanistan should show a polio dose given <strong>4 weeks to 12 months before departure</strong> under the WHO temporary recommendations — extended again on 13 November 2026 after the 46th Polio IHR Emergency Committee.</li>
<li>All-age vaccination continues at <strong>border crossing points</strong> between Afghanistan and Pakistan — but arrive vaccinated, with a certificate; the border post is a backstop, not a plan.</li>
</ul>
<h2>Entering Pakistan</h2>
<ul>
<li><strong>Yellow fever:</strong> Pakistan requires a certificate only from arrivals from yellow-fever-risk countries. Afghanistan is not a risk country, so this route needs none.</li>
<li><strong>Polio on entry:</strong> vaccination is checked and offered at border points; carry your ICVP if you have one.</li>
</ul>
<h2>The rule that catches people later</h2>
<p>Anyone who stays in Pakistan for <strong>more than 4 weeks</strong> needs a polio dose in the same 4-week-to-12-month window before they LEAVE Pakistan — including travellers who entered from Afghanistan and visitors from polio-free countries alike. If your stay will pass four weeks, note the dose date the week you arrive. Detail: <a href="/polio-afghanistan-long-stay/">Polio, Afghanistan &amp; long stays</a>.</p>
<p><a href="/">Check another route →</a></p>
</section>""")

PAGES["about/index.html"] = page(
    "About CertRoute — Sources and Method",
    "CertRoute checks vaccine-certificate rules route by route from WHO/IHR sources, Saudi MoH pilgrim requirements and national health notices — dated on every page.",
    "/about/", f"""
<section class="hero"><h1>About <span>CertRoute</span></h1></section>
<section>
<p>CertRoute exists because certificate rules are published route-blind: a ministry announces “yellow fever required” and a thousand travellers from safe countries vaccinate needlessly, while the one routing that needed it — the long transit — goes unmentioned. We organise the rules the way travel actually happens: origin, destination, trip type.</p>
<h2>Sources</h2>
<p>WHO’s International Health Regulations and country lists, the Saudi Ministry of Health’s pilgrim requirements, Pakistan’s NIMS/NADRA notices, and destination health ministries’ published entry rules. Checked {CHECKED}, re-checked on a rolling basis, with a public change log.</p>
<h2>Honest limits</h2>
<p>Airlines apply these rules at check-in through their own systems and sometimes read them more strictly than the destination does — a carrier’s refusal is final for that flight whatever this site says. Where a rule is in transition (Uganda’s 2026 change is the current example), we show the new rule and its date so you can quote it.</p>
<p>{DISCLAIMER}</p>
</section>""")

PAGES["privacy/index.html"] = page(
    "Privacy — CertRoute",
    "CertRoute privacy: the checker runs in your browser — no account, no health details uploaded. Google Analytics counts visits; Adsterra serves the ads.",
    "/privacy/", """
<section class="hero"><h1>Privacy</h1></section>
<section>
<p>The route checker runs entirely in your browser: the route you pick never leaves your device. We do not ask for names, passport details or vaccination records, and there is no account to create. If you use the certificate wallet, the traveller labels, routes and tick-box progress you save are stored only in your own browser’s local storage on this device — they are never sent to us or anyone else, and you can remove any traveller at any time. We do not collect, sell or share personal information. This site shows ads served by Adsterra; ad partners may use cookies to show and measure ads. We use Google Analytics (GA4) to count visits and see which pages are used — aggregate statistics only; the routes you check and the wallet entries you save are not sent to it. Sponsored tab: the first checklist download in a visit may open a sponsor’s page in a new tab — the download itself always starts first and is never blocked by it.</p>
</section>""")

PAGES["404.html"] = head("Page not found — CertRoute", "That page is not here.", "/404.html", noindex=True) + """
<section class="hero"><h1>404 — <span>wrong route</span></h1>
<p class="lede">That page does not exist. The checker does:</p>
<p><a class="btn" href="/">Open the route checker</a></p></section>""" + foot()


def build():
    _titles = {}
    for _rel, _h in PAGES.items():
        _m = re.search(r"<title>(.*?)</title>", _h)
        _titles[_rel] = _m.group(1) if _m else _rel
    _order = [_r for _r in PAGES if _r not in ("index.html", "404.html")]
    for rel, html in PAGES.items():
        if rel not in ("index.html", "404.html"):
            _idx = _order.index(rel)
            _picks = [_order[(_idx + _k) % len(_order)] for _k in range(1, len(_order))][:5]
            _links = "".join(
                f'<li><a href="/{_pp.replace("index.html", "")}">{_titles[_pp].split(" \u2014 ")[0].split(" | ")[0]}</a></li>'
                for _pp in _picks)
            _block = f'<section><h2>Related pages</h2><ul class="notes">{_links}</ul></section>\n'
            html = html.replace('<div class="ad-slot" data-slot="page-bottom"></div>',
                                _block + '<div class="ad-slot" data-slot="page-bottom"></div>', 1)
        # Motion wiring (Phase 2, 8 Dec 2026): reveal-on-scroll markers for
        # motion.js — transform/opacity only, fully off under reduced-motion.
        for _old, _new in [
            ('<div class="card">', '<div class="card" data-reveal>'),
            ('<div class="route-panel">', '<div class="route-panel" data-reveal>'),
            ('<section class="hero">', '<section class="hero" data-reveal>'),
            ('<section class="band-tint">', '<section class="band-tint" data-reveal>'),
            ('<section class="closing-band on-deep">', '<section class="closing-band on-deep" data-reveal>'),
            ('<div class="fleet-group">', '<div class="fleet-group" data-reveal>'),
            ('<a class="sister-card"', '<a class="sister-card" data-reveal'),
        ]:
            html = html.replace(_old, _new)
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    urls = [BASE + ("/" if rel == "index.html" else "/" + rel.replace("index.html", "")) for rel in PAGES if rel != "404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc></url>" for u in sorted(urls)]
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"CertRoute built: {len(PAGES)} pages (incl. 404)")


if __name__ == "__main__":
    build()
