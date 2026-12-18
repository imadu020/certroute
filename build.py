#!/usr/bin/env python3
"""CertRoute — which vaccine certificates does your route need?
Static build, fleet pattern. Colour #C62828. Checked 11 December 2026.
Facts from WHO/IHR, Saudi MoH pilgrim requirements, Pakistan NIMS/NADRA
notices and destination health ministries."""
import json, os, re

BASE = "https://certroute.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "16 December 2026"
DISCLAIMER = ("CertRoute gives general information from official health and border sources, "
              "checked on the date shown. It is not medical or legal advice. Vaccination decisions "
              "belong with your doctor; entry decisions belong to the border authority.")

NAV = [("Route checker", "/"), ("Yellow fever", "/yellow-fever-matrix/"), ("Polio & Pakistan", "/polio-leaving-pakistan/"),
       ("Umrah & Hajj", "/umrah-hajj-certificates/"), ("Validity", "/validity-windows/"),
       ("Timeline planner", "/vaccination-timeline-planner/"), ("About", "/about/")]


def head(title, desc, path, ld_extra="", noindex=False):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"CertRoute","url":"' + BASE + '/",'
          '"publisher":{"@type":"Organization","name":"CertRoute","logo":{"@type":"ImageObject","url":"' + BASE + '/logo.png"}}}')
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
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:image:alt" content="CertRoute — vaccine certificate route checker">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#C62828">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=rounded18">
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

def faq_ld(pairs):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}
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
    "Vaccine Certificate Checker for Your Route | CertRoute",
    "Free checker: which yellow fever, polio and meningococcal (ACWY) certificates your route needs, the validity windows, and Pakistan's NADRA polio rule.",
    "/", f"""
<!-- fleet-search 17Dec -->
<div data-fleet-search style="max-width:760px;margin:14px auto;padding:0 14px;font-family:inherit">
<label style="display:block;font-weight:700;font-size:1.05rem;margin:0 0 6px">🔎 Find it fast</label>
<input type="search" data-fs-input placeholder="e.g. polio certificate, yellow fever, Umrah vaccine…" autocomplete="off" aria-label="Search this website"
 style="width:100%;min-height:56px;font-size:1.1rem;padding:12px 16px;border:3px solid #111;border-radius:14px;background:#fff;color:#111;box-sizing:border-box">
<div data-fs-results role="listbox" style="margin-top:8px"></div>
</div>
<script>
(function(){{var ITEMS=[["Home \u2014 start here", "/"], ["About", "/about/"], ["Afghanistan To Pakistan", "/afghanistan-to-pakistan/"], ["Airlines Check First", "/airlines-check-first/"], ["Country Change Log", "/country-change-log/"], ["How To Get Polio Certificate Pakistan", "/how-to-get-polio-certificate-pakistan/"], ["Icvp Booklet", "/icvp-booklet/"], ["Matrix", "/matrix/"], ["No Polio Certificate At Departure", "/no-polio-certificate-at-departure/"], ["Pakistan To Uae Work", "/pakistan-to-uae-work/"], ["Polio Afghanistan Long Stay", "/polio-afghanistan-long-stay/"], ["Polio Leaving Pakistan", "/polio-leaving-pakistan/"], ["Privacy", "/privacy/"], ["Saudi Arrival Checks Pakistanis", "/saudi-arrival-checks-pakistanis/"], ["Transit Trap", "/transit-trap/"], ["Umrah Hajj Certificates", "/umrah-hajj-certificates/"], ["Vaccination Timeline Planner", "/vaccination-timeline-planner/"], ["Validity Windows", "/validity-windows/"], ["Who Needs Polio Certificate Pakistan", "/who-needs-polio-certificate-pakistan/"], ["Yellow Fever Matrix", "/yellow-fever-matrix/"]],SYN={{"bijli": "electricity bill units wapda", "bill": "electricity units", "sona": "gold rate price", "chandi": "silver rate", "roza": "ramadan fasting iftar sehri", "ramzan": "ramadan", "tankhwa": "salary pay tax", "tankhah": "salary", "umar": "age calculator date birth", "tasveer": "photo image picture", "photo": "image picture", "video": "trim cut compress", "awaz": "audio sound voice", "gana": "song music audio", "kitab": "book pdf epub", "parhai": "study exam test quiz", "result": "board marks gazette", "naukri": "job work abroad visa", "visa": "eta esta travel passport", "safar": "travel visa eta", "paisa": "money calculator earnings", "qarz": "loan markup", "zakat": "zakat gold nisab", "mehndi": "henna design", "naam": "name meaning baby", "khana": "food cooking recipe time", "murgi": "chicken cooking", "anda": "egg cooking", "lafz": "word dictionary meaning", "jumla": "sentence text", "likhai": "text writing essay", "rang": "color colour contrast", "barcode": "qr code label", "type": "typing speed wpm keyboard", "gpa": "cgpa grade marks percentage", "marks": "grade percentage aggregate merit", "phone": "mobile pta tax imei", "mobile": "phone pta tax", "ghar": "home rent cost", "bacha": "baby name kids", "shadi": "wedding marriage party", "party": "game questions fun", "sawal": "question quiz test", "jawab": "answer solution", "mushkil": "problem help fix", "chota": "compress smaller resize reduce", "bara": "enlarge resize", "jorna": "merge combine join", "torna": "split separate", "badalna": "convert change", "tarjuma": "translate translation urdu english", "urdu": "translate translation", "english": "translate dictionary grammar", "subtitles": "srt vtt captions", "captions": "subtitles srt", "shorts": "youtube video clip reels", "youtube": "video earnings rpm subscribers", "dog": "dogs eat safe toxic food", "kutta": "dog eat", "planet": "exoplanet space star", "earthquake": "quake seismic", "sticker": "whatsapp figurinha", "figurinha": "sticker whatsapp", "crochet": "stitch pattern yarn hook", "knit": "crochet yarn pattern", "verb": "conjugation spanish french", "japanese": "kana hiragana katakana", "hiragana": "kana japanese", "wheel": "spin picker random name", "wishes": "good morning images greeting dua", "dua": "wishes greeting ramadan eid", "eid": "greeting wishes ramadan", "certificate": "vaccine polio travel document", "attestation": "apostille document chain embassy", "funds": "proof bank statement visa money", "scholarship": "deadline study abroad funding", "deadline": "scholarship date closing", "fine": "fines overstay visa uae penalty", "overstay": "fine visa uae", "gratuity": "settlement end service gulf", "passport": "photo size visa eta", "photo size": "passport id picture dimensions"}};
var box=document.querySelector('[data-fleet-search]');if(!box)return;
var inp=box.querySelector('[data-fs-input]'),res=box.querySelector('[data-fs-results]'),sel=-1,cur=[];
function norm(s){{return s.toLowerCase().replace(/[^a-z0-9 ]/g,' ').replace(/\\s+/g,' ').trim()}}
function expand(q){{var t=norm(q).split(' '),o=t.slice();t.forEach(function(w){{if(SYN[w])o=o.concat(SYN[w].split(' '))}});return o}}
function lev(a,b){{if(Math.abs(a.length-b.length)>2)return 9;var d=[];for(var i=0;i<=b.length;i++)d[i]=[i];for(var j=0;j<=a.length;j++)d[0][j]=j;for(i=1;i<=b.length;i++)for(j=1;j<=a.length;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[j-1]===b[i-1]?0:1));return d[b.length][a.length]}}
function score(it,toks){{var hay=norm(it[0]+' '+it[1].replace(/[-_/]/g,' ')),words=hay.split(' '),s=0;
 toks.forEach(function(t){{if(!t)return;if(hay.indexOf(t)>-1)s+=10;else if(words.some(function(w){{return lev(w,t)<=1}}))s+=6;else if(words.some(function(w){{return w.indexOf(t.slice(0,4))===0&&t.length>3}}))s+=4}});return s}}
function render(){{var q=inp.value.trim();sel=-1;
 if(q.length<2){{res.innerHTML='';cur=[];return}}
 var toks=expand(q);
 cur=ITEMS.map(function(it){{return[it,score(it,toks)]}}).filter(function(x){{return x[1]>0}}).sort(function(a,b){{return b[1]-a[1]}}).slice(0,8).map(function(x){{return x[0]}});
 if(!cur.length){{res.innerHTML='<p style="padding:12px;font-size:1rem">No match yet — try simpler words, like the thing you want to do.</p>';return}}
 res.innerHTML=cur.map(function(it,i){{return '<a role="option" data-i="'+i+'" href="'+it[1]+'" style="display:block;padding:14px 16px;margin:6px 0;background:#fff;color:#111;border:2px solid #111;border-radius:12px;font-size:1.05rem;font-weight:600;text-decoration:none">'+it[0]+'</a>'}}).join('')}}
inp.addEventListener('input',render);
inp.addEventListener('keydown',function(e){{var links=res.querySelectorAll('a');
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){{e.preventDefault();sel=Math.max(0,Math.min(links.length-1,sel+(e.key==='ArrowDown'?1:-1)));links.forEach(function(a,i){{a.style.outline=i===sel?'4px solid #f59e0b':'none'}})}}
 else if(e.key==='Enter'&&cur.length){{location.href=cur[Math.max(0,sel)][1]}}
 else if(e.key==='Escape'){{inp.value='';render()}}}});
}})();
</script>
<!-- /fleet-search -->
<section class="hero-band on-deep">
  <div class="band-in">
  <p class="eyebrow">Vaccine certificates · Route checker</p>
  <h1>The right certificates <span>for your route.</span></h1>
  <p class="lede">A yellow fever certificate is not “for Africa” and a polio certificate is not “for Pakistanis” — each belongs to a specific route, with a specific validity window. One wrong date and the paper is worthless at the desk. Check your exact route.</p>
  <p class="small"><strong>Free — no sign-up, nothing leaves your device.</strong> The checker covers 16 origin options × 19 destinations × 7 trip types, plus the 16 route guides below, against rules checked 16 December 2026. Honest limit: it covers the certificates in its rule set — your airline and the destination’s health authority have the final word. Save a route and it becomes <a href="#checker">your own tick-off checklist</a> on this device — one per traveller in the certificate wallet. Prefer to browse? <a href="/matrix/">The full route matrix</a> shows every origin × destination verdict in one grid.</p>
  <div class="proof-row">
    <div class="stat"><span class="stat-n">16</span><span class="stat-l">origin options</span></div>
    <div class="stat"><span class="stat-n">19</span><span class="stat-l">destinations</span></div>
    <div class="stat"><span class="stat-n">7</span><span class="stat-l">trip types</span></div>
    <div class="stat"><span class="stat-n">16</span><span class="stat-l">route guides</span></div>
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
    <div class="card"><h3>When should you vaccinate?</h3><p>Enter your travel date and get the exact dose window for every certificate — earliest and latest dates, and whether the window is still open. <a href="/vaccination-timeline-planner/">Plan your timeline →</a></p></div>
    <div class="card"><h3>Who needs a polio certificate?</h3><p>Resident, child, visitor staying under 4 weeks, domestic flight — pick your case and get a plain yes/no for leaving Pakistan, plus how long the certificate stays valid. <a href="/who-needs-polio-certificate-pakistan/">Check your case →</a></p></div>
    <div class="card"><h3>No polio certificate at departure?</h3><p>What happens at check-in without one, and why an airport dose cannot fix a 4-week rule. <a href="/no-polio-certificate-at-departure/">What happens →</a></p></div>
    <div class="card"><h3>Polio certificate, step by step</h3><p>How to get the NADRA/NIMS polio certificate in Pakistan: dose, CNIC record, Rs 100 fee, PDF download — and the children/B-Form rules. <a href="/how-to-get-polio-certificate-pakistan/">The steps →</a></p></div>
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
</section>
<section>
  <p class="eyebrow">Answer in 10 seconds</p>
  <h2>Answer in 10 seconds</h2>
  <h3>Is a polio vaccine needed to leave Pakistan?</h3>
  <p>Yes — a dose 4 weeks to 12 months before departure on the NADRA-integrated certificate, under the exit rule checked 16 December 2026. <a href="/who-needs-polio-certificate-pakistan/">Who exactly needs one →</a></p>
  <h3>What if I have no polio certificate on exit from Pakistan?</h3>
  <p>You risk being stopped at airline check-in, and a same-day dose cannot meet the 4-week rule. Get certified inside the window before travelling. <a href="/no-polio-certificate-at-departure/">What happens →</a></p>
  <h3>Which vaccines are required for Umrah?</h3>
  <p>Meningococcal ACYW at least 10 days before arrival for every pilgrim, plus polio rules for affected-country travellers. Check your route for the full list.</p>
</section>
""", TOOL_LD + FAQ_LD)

PAGES["yellow-fever-matrix/index.html"] = page(
    "Yellow Fever Certificate: Which Countries Require It?",
    "Which countries require a yellow fever certificate from all arrivals, which only from risk-country arrivals — and Uganda's October 2026 removal.",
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
<h2>Contested cell: Rwanda</h2>
<p>Many travel sites still list Rwanda as requiring a yellow fever certificate from <em>all</em> travellers. Rwanda’s own traveller guidance (Rwanda Biomedical Centre, re-checked 11 December 2026) says the opposite: no certificate for arrivals from non-endemic countries, mandatory for arrivals from endemic countries or countries with an active outbreak. This matrix follows the Rwandan guidance — and because airlines sometimes apply the stricter reading, carrying an existing ICVP on a Rwanda trip costs nothing.</p>
<h2>Yellow fever certificate questions</h2>
<h3>Do I need a yellow fever booster after 10 years?</h3>
<p>No. Since the IHR amendment in force from 11 July 2016 the certificate is valid for the life of the person vaccinated, including old certificates printed with a 10-year expiry. No country may require a booster as an entry condition.</p>
<h3>How many days before travel must I get the yellow fever vaccine?</h3>
<p>At least 10 days: the certificate only becomes valid 10 days after vaccination. Use the <a href="/vaccination-timeline-planner/">timeline planner</a> to get your exact latest date.</p>
<h3>Does Rwanda require a yellow fever certificate from everyone?</h3>
<p>Not on Rwanda’s current published guidance: mandatory from endemic/outbreak-country arrivals, not required from non-endemic origins. Some airline systems still read it more strictly.</p>
<p><a href="/">Check your route →</a></p>
</section>""", faq_ld([
    ("Do I need a yellow fever booster after 10 years?", "No. Since the IHR amendment in force from 11 July 2016 the yellow fever certificate is valid for the life of the person vaccinated, including old certificates printed with a 10-year expiry."),
    ("How many days before travel must I get the yellow fever vaccine?", "At least 10 days before arrival: the certificate becomes valid 10 days after vaccination and then lasts for life."),
    ("Does Rwanda require a yellow fever certificate from everyone?", "Not on Rwanda's current published traveller guidance: it is mandatory for arrivals from yellow-fever-endemic countries or countries with an active outbreak, and not required from non-endemic origins. Some airline systems read it more strictly."),
]))

PAGES["matrix/index.html"] = page(
    "Route Matrix — Every Origin × Destination Certificate Verdict",
    "Every origin × destination pair with its certificate verdict for your trip type — each cell opens the checker pre-filled with that route.",
    "/matrix/", """
<section class="hero"><h1>The route matrix: <span>every pair, one grid</span></h1>
<p class="lede">The whole checker dataset, made visible. This grid covers <strong><span id="mx-n-origins">…</span> origins × <span id="mx-n-dests">…</span> destinations = <span id="mx-n-pairs">…</span> route pairs</strong>, and with all <span id="mx-n-trips">…</span> trip types the checker answers <strong><span id="mx-n-combos">…</span> verified combinations</strong>. Every cell is computed live from the same rules the checker itself uses — pick a cell and the checker opens pre-filled with that pair and recomputes the full verdict for you.</p>
<p class="small">Honest limit: the grid shows the certificates in CertRoute’s rule set — your airline and the destination’s health authority have the final word. Rules checked 11 December 2026.</p></section>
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
    "Polio Certificate to Leave Pakistan — Dose Window & NADRA",
    "Leaving Pakistan? Polio dose 4 weeks to 12 months before departure on the NADRA-integrated certificate (Rs 100 via NIMS) — who needs it, children included.",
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
<li>Assuming children are exempt: they are not. The rule covers all ages; each child needs their own certificate, recorded against their B-Form / child registration certificate (CRC), not a parent’s CNIC.</li>
</ul>
<h2>Polio certificate questions</h2>
<h3>How do I download my polio certificate?</h3>
<p>After the dose is entered in NIMS against your CNIC, go to the NIMS portal (nims.nadra.gov.pk), choose the polio / other-vaccination certificate, pay the one-time Rs 100 fee and download the PDF. Full steps, including what to have ready: <a href="/how-to-get-polio-certificate-pakistan/">how to get the polio certificate in Pakistan</a>.</p>
<h3>I had polio drops as a child — is that enough?</h3>
<p>No. The travel rule needs a dose given 4 weeks to 12 months before departure. A childhood dose is far outside that window, so you need a fresh travel dose.</p>
<h3>Do children need a polio certificate to leave Pakistan?</h3>
<p>Yes — all ages. Each child’s dose is recorded against their B-Form / CRC number and the certificate is downloaded against that record.</p>
<p><a href="/how-to-get-polio-certificate-pakistan/">Step by step: dose → NIMS record → Rs 100 → PDF →</a></p>
<p><a href="/saudi-arrival-checks-pakistanis/">Flying to Saudi? The arrival side has its own polio rule →</a></p>
</section>""", faq_ld([
    ("How do I download my polio certificate in Pakistan?", "After the dose is entered in NIMS against your CNIC, open nims.nadra.gov.pk, choose the polio / other-vaccination certificate, pay the one-time Rs 100 fee and download the PDF certificate."),
    ("I had polio drops as a child — is that enough to travel?", "No. The travel rule requires a polio dose given 4 weeks to 12 months before departure, so a childhood dose does not count."),
    ("Do children need a polio certificate to leave Pakistan?", "Yes, all ages. Each child's dose is recorded against their B-Form / child registration certificate and the certificate is issued against that record."),
]))

PAGES["polio-afghanistan-long-stay/index.html"] = page(
    "Polio & Long Stays in Pakistan and Afghanistan",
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
    "Umrah Vaccination Requirements — Meningitis ACWY & Polio",
    "Saudi Umrah vaccine rules: meningococcal ACYW/ACWY (conjugate 5 years, polysaccharide 3, 10+ days before arrival), polio and yellow fever by origin.",
    "/umrah-hajj-certificates/", """
<section class="hero"><h1>Umrah & Hajj: <span>two certificates, three windows</span></h1>
<p class="lede">Saudi Arabia’s pilgrim health rules are the most precise in travel medicine — and the most commonly failed on a technicality. Here they are exactly as the Saudi Ministry of Health publishes them.</p></section>
<section>
<h2>Meningococcal ACYW (ACWY / MenACWY) — every pilgrim</h2>
<p>Same vaccine, three spellings: Saudi documents write <strong>ACYW</strong>, clinics and travellers usually search <strong>ACWY</strong> or <strong>MenACWY</strong> — all mean the quadrivalent vaccine covering serogroups A, C, Y and W. A meningitis B or C-only vaccine does not satisfy the rule.</p>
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
<p>The Saudi MoH pilgrim document is re-issued by Hijri year. The current published edition is the Umrah 1447H (2026) document used throughout this page; no separate 1448H edition had been published on the Ministry’s site when this page was re-checked on 11 December 2026. Treat the 1447H windows as the working rule and re-check before a Hajj-season trip — when a new edition appears, this page and the <a href="/country-change-log/">change log</a> will record it.</p>
<h2>Yellow fever — pilgrims from risk countries</h2>
<p>Arrivals from yellow-fever-risk countries need the ICVP, valid from 10 days after vaccination, for life.</p>
<h2>Recommended, not required</h2>
<p>Seasonal influenza — strongly recommended for pilgrims, especially older travellers and those with chronic conditions. Crowded rituals in winter are exactly the exposure it prevents.</p>
<h2>Umrah vaccine questions</h2>
<h3>How long is the meningitis vaccine valid for Umrah?</h3>
<p>Conjugate ACYW/ACWY (or pentavalent ACYWX): 5 years. Polysaccharide: 3 years. If the certificate does not state the type, Saudi Arabia reads it as 3 years. Either way the dose must be at least 10 days before arrival — check your dates in the <a href="/vaccination-timeline-planner/">timeline planner</a>.</p>
<h3>Which vaccines are required for Umrah from Pakistan?</h3>
<p>Meningococcal ACYW for every pilgrim, plus a polio dose because Pakistan is in the Saudi polio Table 2 — and Pakistan’s own NADRA-integrated certificate is checked before boarding. COVID-19 proof only for the listed groups.</p>
<h3>Is ACWY the same as ACYW?</h3>
<p>Yes — the same quadrivalent meningococcal vaccine covering serogroups A, C, Y and W. Saudi documents write ACYW; most clinics write ACWY or MenACWY.</p>
<p><a href="/saudi-arrival-checks-pakistanis/">The Pakistan-to-Saudi route, end to end →</a></p>
</section>""", faq_ld([
    ("How long is the meningitis vaccine valid for Umrah?", "A conjugate meningococcal ACYW/ACWY (or pentavalent ACYWX) certificate is valid 5 years; polysaccharide 3 years; an unstated type is read as 3 years. The dose must be at least 10 days before arrival."),
    ("Which vaccines are required for Umrah from Pakistan?", "Meningococcal ACYW for every pilgrim and a polio dose (Pakistan is in the Saudi polio Table 2), with Pakistan's NADRA-integrated certificate checked before boarding. COVID-19 proof is required only for listed groups."),
    ("Is ACWY the same as ACYW?", "Yes. Both spellings mean the quadrivalent meningococcal vaccine covering serogroups A, C, Y and W; Saudi documents write ACYW, clinics usually write ACWY or MenACWY."),
]))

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
    "How Long Vaccine Certificates Stay Valid — All Windows",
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
    "Yellow Fever Transit Rule — When a Layover Needs a Certificate",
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
    "Certificate Rule Changes — Uganda, Pakistan, Saudi 1447H",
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
    "ICVP Yellow Booklet — How to Get It and Replace It",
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
    "Airline Certificate Checks at Check-In — Before the Border",
    "Your first certificate check is the airline desk: Pakistan's NADRA-integrated checks since September 2026, plus a printable pre-flight checklist.",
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
    "Pakistan → UAE for work: the polio exit rule and NADRA certificate decide boarding; no yellow fever certificate is required from a Pakistan origin.",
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
    "Afghanistan to Pakistan — Polio Rules at Both Ends",
    "Afghanistan → Pakistan: the polio exit dose, vaccination at border crossing points, and the long-stay rule before leaving Pakistan again.",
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

PAGES["vaccination-timeline-planner/index.html"] = page(
    "When to Vaccinate Before Travel — Dose Deadline Planner",
    "Enter your travel date: exact earliest and latest dose dates for yellow fever, polio and meningococcal ACWY certificates, and whether each window is still open.",
    "/vaccination-timeline-planner/", """
<section class="hero"><h1>When should you vaccinate? <span>Count backwards from the flight</span></h1>
<p class="lede">Every certificate is a date range. Pick your travel date and this planner works backwards to the exact window in which each dose must fall — and tells you honestly if a window has already closed.</p></section>
<section>
<div class="tool-grid">
  <label>Travel / arrival date
    <input type="date" id="tp-travel">
  </label>
</div>
<fieldset class="tp-pick">
  <legend>Certificates on your route</legend>
  <label><input type="checkbox" class="tp-cert" value="yellow-fever" checked> Yellow fever</label>
  <label><input type="checkbox" class="tp-cert" value="polio-exit" checked> Polio — leaving Pakistan / Afghanistan</label>
  <label><input type="checkbox" class="tp-cert" value="meningococcal-conjugate" checked> Meningococcal conjugate (Umrah &amp; Hajj)</label>
  <label><input type="checkbox" class="tp-cert" value="meningococcal-polysaccharide"> Meningococcal polysaccharide</label>
  <label><input type="checkbox" class="tp-cert" value="polio-saudi"> Polio — Saudi arrival window</label>
</fieldset>
<p><button type="button" class="btn" id="tp-go">Plan my dates</button>
<button type="button" class="btn btn-ghost" id="tp-download">Download plan (.txt)</button>
<button type="button" class="btn btn-ghost" id="tp-print">Print plan</button></p>
<div id="tp-result" aria-live="polite"></div>
<p class="small">Counted in whole days from the date you enter, using the same windows as the <a href="/validity-windows/">validity page</a> and the route checker. “New-dose deadline passed” means a dose taken now would not count in time — an older dose inside its window still counts. Not sure which certificates your route needs? <a href="/">Run the route checker first →</a></p>
<h2>The deadlines people miss</h2>
<ul>
<li><strong>Yellow fever / meningococcal:</strong> the 10-day floor. Vaccinating the week you fly produces a certificate that is not yet valid on arrival.</li>
<li><strong>Polio leaving Pakistan:</strong> the 4-week floor <em>and</em> the 12-month ceiling — last year’s dose has quietly expired. Steps: <a href="/how-to-get-polio-certificate-pakistan/">how to get the certificate</a>.</li>
<li><strong>Meningococcal type:</strong> conjugate buys 5 years, polysaccharide 3 — and an unstated type is read as 3. Check what your certificate actually says.</li>
</ul>
<h2>Timeline questions</h2>
<h3>How many days before Umrah should I take the meningitis vaccine?</h3>
<p>At least 10 days before arrival in Saudi Arabia — earlier is safer, because the certificate must also be recorded correctly. Four to six weeks before travel also lands a polio dose inside both the Pakistan-exit and Saudi windows.</p>
<h3>How many days before a flight from Pakistan should I take polio drops?</h3>
<p>Between 4 weeks and 12 months before departure. Closer than 4 weeks is too recent; older than 12 months has expired for travel.</p>
</section>
<script src="/assets/js/tool.js"></script>
<script>
(function () {
  var travelEl = document.getElementById("tp-travel");
  var out = document.getElementById("tp-result");
  function iso(d) { return d.toISOString().slice(0, 10); }
  var def = new Date(); def.setDate(def.getDate() + 42);
  travelEl.value = iso(def);
  function selected() {
    var keys = [];
    document.querySelectorAll(".tp-cert").forEach(function (c) { if (c.checked) keys.push(c.value); });
    return keys;
  }
  function rows() {
    var all = window.CertRoute.planTimeline(travelEl.value, iso(new Date()));
    if (!all) return null;
    var keys = selected();
    return all.filter(function (r) { return keys.indexOf(r.key) >= 0; });
  }
  function render() {
    var rs = rows();
    if (!rs || !rs.length) {
      out.innerHTML = '<div class="verdict"><p>Pick a travel date and at least one certificate.</p></div>';
      return;
    }
    out.innerHTML = rs.map(function (r) {
      var cls = r.status === "deadline-passed" ? "v-banned" : (r.status === "opens-later" ? "v-declare" : "v-allowed");
      var win = r.earliest ? (r.earliest + " to " + r.latest) : ("any time up to " + r.latest);
      return '<div class="verdict ' + cls + '"><span class="v-tag">' + window.CertRoute.PLAN_STATUS[r.status] +
        '</span><h3>' + r.cert + '</h3><p><strong>Dose window: ' + win + '</strong></p><p>' + r.note + '</p></div>';
    }).join("");
  }
  document.getElementById("tp-go").addEventListener("click", render);
  travelEl.addEventListener("change", render);
  document.querySelectorAll(".tp-cert").forEach(function (c) { c.addEventListener("change", render); });
  document.getElementById("tp-download").addEventListener("click", function () {
    var rs = rows();
    if (!rs || !rs.length) { render(); return; }
    var blob = new Blob([window.CertRoute.buildPlanText(travelEl.value, rs)], { type: "text/plain" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "certroute-vaccination-plan-" + travelEl.value + ".txt";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  });
  document.getElementById("tp-print").addEventListener("click", function () { window.print(); });
  render();
})();
</script>""", faq_ld([
    ("How many days before Umrah should I take the meningitis vaccine?",
     "At least 10 days before arrival in Saudi Arabia. A conjugate certificate is then valid 5 years, polysaccharide 3 years."),
    ("How many days before a flight from Pakistan should I take polio drops?",
     "Between 4 weeks and 12 months before departure, recorded on the NADRA-integrated certificate."),
]) + '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"CertRoute vaccination timeline planner","applicationCategory":"HealthApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":"0"},"url":"' + BASE + '/vaccination-timeline-planner/"}</script>')

PAGES["how-to-get-polio-certificate-pakistan/index.html"] = page(
    "How to Get a Polio Certificate in Pakistan — NIMS Step by Step",
    "Step by step: polio dose, NIMS record against your CNIC or child's B-Form, Rs 100 fee, PDF download from nims.nadra.gov.pk — plus fixes when the record is missing.",
    "/how-to-get-polio-certificate-pakistan/", """
<section class="hero"><h1>How to get the polio certificate in Pakistan: <span>dose → record → Rs 100 → PDF</span></h1>
<p class="lede">The certificate is not the hard part — the record behind it is. If the dose is not entered in NIMS against your CNIC, the portal has nothing to download. Here is the whole sequence, in order.</p></section>
<section>
<h2>Before you start, have these ready</h2>
<ul>
<li><strong>CNIC or NICOP</strong> (13 digits) and the card’s <strong>issue date</strong> — the portal asks for both and the session times out.</li>
<li><strong>Passport number</strong>, exactly as on your booking.</li>
<li>For a child: their <strong>B-Form / child registration certificate (CRC)</strong> number — children are certified against their own record, not a parent’s CNIC.</li>
<li>A way to pay the <strong>Rs 100</strong> one-time certificate fee (card or e-Sahulat). The vaccine itself is free.</li>
</ul>
<h2>The steps</h2>
<ol class="chain">
<li><strong>Take the dose at a centre that records into NIMS.</strong> <span>District health facilities, designated government hospitals and airport health counters give the travel polio dose. Timing matters: the dose must fall <strong>4 weeks to 12 months before departure</strong> — check your dates in the <a href="/vaccination-timeline-planner/">timeline planner</a>.</span></li>
<li><strong>Make sure the dose is entered against your CNIC.</strong> <span>This is the step people skip. A stamp on a paper card alone produces no downloadable certificate; ask the health worker to enter the dose in NIMS against your 13-digit CNIC (or the child’s B-Form number) before you leave.</span></li>
<li><strong>Open the official NIMS portal.</strong> <span>Go to <strong>nims.nadra.gov.pk</strong> and choose the polio / other-vaccination certificate option. Use the official NADRA domain only — third-party sites charging a “service fee” are not part of the government process.</span></li>
<li><strong>Enter your details.</strong> <span>CNIC without dashes, CNIC issue date, the vaccine (oral polio vaccine or IPV), name exactly as on the CNIC, passport number and nationality.</span></li>
<li><strong>Pay the Rs 100 fee.</strong> <span>One-time certificate fee; the vaccine is free. Anyone asking for more than Rs 100 for the certificate itself is not the official channel.</span></li>
<li><strong>Download, print two copies, carry one with your passport.</strong> <span>Since 14 September 2026 the NADRA-integrated certificate has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding; airlines check it before boarding. Paper beats a phone screen at the desk.</span></li>
</ol>
<h2>Tick off your own progress</h2>
<p>Tick each step as you finish it, then download your checklist — it records exactly what you ticked, on this device only.</p>
<div id="hw-list">
  <label class="mr-check"><input type="checkbox" class="hw-tick"> <span>Dose taken 4 weeks to 12 months before departure</span></label>
  <label class="mr-check"><input type="checkbox" class="hw-tick"> <span>Dose entered in NIMS against my CNIC / child’s B-Form</span></label>
  <label class="mr-check"><input type="checkbox" class="hw-tick"> <span>Certificate downloaded from nims.nadra.gov.pk (Rs 100 paid)</span></label>
  <label class="mr-check"><input type="checkbox" class="hw-tick"> <span>Name and passport number on the certificate match my booking</span></label>
  <label class="mr-check"><input type="checkbox" class="hw-tick"> <span>Two printed copies — one with my passport, one in a second bag</span></label>
</div>
<p class="small" id="hw-progress" aria-live="polite"></p>
<p><button type="button" class="btn" id="hw-download">Download my checklist (.txt)</button>
<button type="button" class="btn btn-ghost" id="hw-print">Print this page</button></p>
<h2>When it goes wrong</h2>
<ul>
<li><strong>Portal finds no record:</strong> the dose was never entered, or was entered against a different number. The fix is at the vaccination centre, not a NADRA counter — go back and have the record added or corrected.</li>
<li><strong>Dose taken years ago at a camp:</strong> outside the 12-month window and probably unrecorded. Take a fresh travel dose at a NIMS-recording centre.</li>
<li><strong>Already at the airport:</strong> airport health counters can vaccinate, but a dose taken on departure day is inside the 4-week floor — it does not retroactively satisfy the window. Arrive early and expect the airline’s reading to be final.</li>
<li><strong>Umrah trip:</strong> you also need the meningococcal ACYW entry and Saudi’s polio rule on top — see <a href="/umrah-hajj-certificates/">Umrah vaccination requirements</a> and the <a href="/polio-leaving-pakistan/">Pakistan exit rule</a>.</li>
</ul>
<p class="small">Procedure checked 11 December 2026 against the NIMS portal process and NADRA/Ministry of Health notices. Fees and portal screens can change; the official portal is the final word.</p>
</section>
<script>
(function () {
  var ticks = document.querySelectorAll(".hw-tick");
  var prog = document.getElementById("hw-progress");
  function update() {
    var done = 0;
    ticks.forEach(function (t) { if (t.checked) done++; });
    prog.textContent = done + " of " + ticks.length + " steps ticked.";
  }
  ticks.forEach(function (t) { t.addEventListener("change", update); });
  update();
  document.getElementById("hw-download").addEventListener("click", function () {
    var lines = ["CertRoute — Polio certificate checklist (Pakistan)",
      "Rules checked 11 December 2026. Official portal: nims.nadra.gov.pk", ""];
    ticks.forEach(function (t) {
      lines.push((t.checked ? "[x] " : "[ ] ") + t.parentElement.textContent.trim());
    });
    lines.push("", "Information, not medical or legal advice — your airline and the destination's health authority have the final word.");
    var blob = new Blob([lines.join("\\n")], { type: "text/plain" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "certroute-polio-certificate-checklist.txt";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  });
  document.getElementById("hw-print").addEventListener("click", function () { window.print(); });
})();
</script>""", faq_ld([
    ("How do I get a polio certificate online in Pakistan?",
     "Take the dose at a centre that records into NIMS, make sure it is entered against your CNIC, then open nims.nadra.gov.pk, choose the polio certificate, pay the one-time Rs 100 fee and download the PDF."),
    ("What if the NIMS portal cannot find my polio record?",
     "The dose was not entered in NIMS or was entered against a different number. Return to the vaccination centre to have the record added or corrected; a NADRA counter cannot create the vaccination record."),
    ("How much does the polio certificate cost in Pakistan?",
     "The vaccine is free and the official certificate fee is a one-time Rs 100 through NIMS."),
]) + '<script type="application/ld+json">{"@context":"https://schema.org","@type":"HowTo","name":"How to get a polio certificate in Pakistan","step":[{"@type":"HowToStep","name":"Take the dose","text":"Take a polio dose 4 weeks to 12 months before departure at a centre that records into NIMS."},{"@type":"HowToStep","name":"Record against CNIC","text":"Make sure the dose is entered in NIMS against your 13-digit CNIC or the child B-Form number."},{"@type":"HowToStep","name":"Open NIMS","text":"Open nims.nadra.gov.pk and choose the polio / other-vaccination certificate."},{"@type":"HowToStep","name":"Enter details","text":"Enter CNIC, issue date, vaccine, name, passport number and nationality."},{"@type":"HowToStep","name":"Pay Rs 100","text":"Pay the one-time Rs 100 certificate fee."},{"@type":"HowToStep","name":"Download and print","text":"Download the PDF certificate and print two copies."}]}</script>')

PAGES["no-polio-certificate-at-departure/index.html"] = page(
    "No Polio Certificate at Departure from Pakistan? What Happens | CertRoute",
    "Leaving Pakistan without a polio certificate: the 4-weeks-to-12-months rule, the NADRA certificate, and what to do before check-in.",
    "/no-polio-certificate-at-departure/", """
<section class="hero"><h1>What if I have no polio certificate <span>when leaving Pakistan?</span></h1>
<p class="lede">Do not leave this to the airport. Pakistan’s exit rule requires a polio dose given 4 weeks to 12 months before departure, recorded on the NADRA-integrated certificate. Without it, you risk being stopped at check-in — the airline desk checks certificates before the border does.</p></section>
<section>
<h2>The rule, plainly</h2>
<ul>
<li>A polio dose <strong>4 weeks to 12 months before departure</strong>.</li>
<li>Recorded on the <strong>NADRA-integrated certificate</strong> (via NIMS, Rs 100 at the time our rules were checked, 16 December 2026).</li>
<li>Enforcement for Hajj and Umrah pilgrims became mandatory from 14 September 2026, starting Karachi, then Peshawar, Islamabad and Lahore, and is expanding.</li>
</ul>
<p>Full detail: <a href="/polio-leaving-pakistan/">polio — leaving Pakistan</a>, <a href="/who-needs-polio-certificate-pakistan/">who needs one</a> and <a href="/how-to-get-polio-certificate-pakistan/">how to get the certificate</a>.</p>
<h2>What happens at the airport without one</h2>
<p>We will not invent a guaranteed outcome: enforcement varies by airport, airline and trip type, and officials have the final word. What is certain is that check-in staff verify certificates first (see <a href="/airlines-check-first/">airlines check first</a>), and a dose given at the airport cannot satisfy a rule that requires the dose 4 weeks before travel. The safe move is to get vaccinated and certified inside the window, before you travel.</p>
<h2>Umrah and Hajj travellers</h2>
<p>Pilgrims need more than polio: meningococcal ACYW at least 10 days before arrival, plus Saudi’s own polio arrival rule. Run your exact route in the checker and read <a href="/umrah-hajj-certificates/">Umrah &amp; Hajj certificates</a> before booking.</p>
<h2>Questions, answered</h2>
<h3>Is a polio vaccine needed to leave Pakistan?</h3>
<p>Yes — a dose 4 weeks to 12 months before departure on the NADRA-integrated certificate, under the exit rule checked 16 December 2026.</p>
<h3>What if I have no polio certificate on exit from Pakistan?</h3>
<p>You risk being stopped at airline check-in, and a same-day dose cannot meet the 4-week rule. Get certified inside the window before travelling.</p>
<h3>Which vaccines are required for Umrah?</h3>
<p>Meningococcal ACYW at least 10 days before arrival for every pilgrim, plus polio rules for affected-country travellers. Check your route for the full list.</p>
<h3>How long is a yellow fever certificate valid?</h3>
<p>For life, from day 10 after vaccination. See our <a href="/validity-windows/">validity windows</a> page for every certificate.</p>
</section>""", faq_ld([
    ("Is a polio vaccine needed to leave Pakistan?",
     "Yes — a dose 4 weeks to 12 months before departure on the NADRA-integrated certificate, under the exit rule checked 16 December 2026."),
    ("What if I have no polio certificate on exit from Pakistan?",
     "You risk being stopped at airline check-in, and a same-day dose cannot meet the 4-week rule. Get certified inside the window before travelling."),
    ("Which vaccines are required for Umrah?",
     "Meningococcal ACYW at least 10 days before arrival for every pilgrim, plus polio rules for affected-country travellers. Check your route for the full list."),
    ("How long is a yellow fever certificate valid?",
     "For life, from day 10 after vaccination."),
]))

WHO_FAQ = [
    ("Who needs a polio certificate to travel from Pakistan?",
     "Residents of Pakistan travelling internationally at any age, and visitors who have stayed in Pakistan longer than 4 weeks. The dose must be 4 weeks to 12 months before departure, on the NADRA-integrated certificate."),
    ("Do children need a polio certificate to leave Pakistan?",
     "Yes — the exit rule covers all ages, including infants. A child's dose is recorded against their B-Form number in NIMS."),
    ("I visited Pakistan for less than 4 weeks. Do I need one?",
     "No — visitors who stayed in Pakistan for less than 4 weeks are outside the exit rule. If your stay passes 4 weeks before you fly out, the rule applies to you."),
    ("How long is a polio certificate valid in Pakistan?",
     "The dose counts for 12 months: it must fall between 4 weeks and 12 months before departure. The PDF stays in your NIMS record, but a dose older than 12 months no longer meets the rule — take a fresh dose and download a new certificate."),
    ("Is a polio certificate needed for domestic flights or to enter Pakistan?",
     "No. The certificate is an exit rule for international departures from Pakistan; domestic flights inside Pakistan and entering Pakistan do not require it."),
]
PAGES["who-needs-polio-certificate-pakistan/index.html"] = page(
    "Who Needs a Polio Certificate to Leave Pakistan?",
    "Resident, child, visitor under 4 weeks, domestic flight: who needs Pakistan's NADRA polio certificate, who does not, and how long it stays valid.",
    "/who-needs-polio-certificate-pakistan/", """
<section class="hero"><h1>Who needs a polio certificate <span>to leave Pakistan?</span></h1>
<p class="lede">Short answer: everyone who lives in Pakistan and flies out internationally — any age — plus visitors who stayed longer than 4 weeks. Pick your case below for the plain yes or no.</p></section>
<section>
<p class="eyebrow">Answer in 10 seconds</p>
<h2>Answer in 10 seconds</h2>
<ul>
<li><strong>Live in Pakistan, flying abroad:</strong> yes, at any age — dose 4 weeks to 12 months before departure, NADRA-integrated certificate (Rs 100 via NIMS).</li>
<li><strong>Visiting Pakistan:</strong> only if your stay is longer than 4 weeks.</li>
<li><strong>Domestic flight, or entering Pakistan:</strong> no — this is an exit rule only.</li>
<li><strong>How long valid:</strong> the dose counts for 12 months; older than that, take a fresh dose.</li>
</ul>
<h2>Check your case</h2>
<div class="tool-grid">
  <label>I am travelling as
    <select id="who-case">
      <option value="resident">A resident of Pakistan flying abroad</option>
      <option value="child">A child / infant leaving Pakistan</option>
      <option value="visitor-long">A visitor who stayed in Pakistan over 4 weeks</option>
      <option value="visitor-short">A visitor who stayed in Pakistan under 4 weeks</option>
      <option value="umrah">An Umrah or Hajj pilgrim from Pakistan</option>
      <option value="domestic">A domestic flight inside Pakistan</option>
      <option value="entering">Entering Pakistan from abroad</option>
    </select>
  </label>
</div>
<div id="who-result" aria-live="polite"></div>
<p><button type="button" class="btn" id="who-copy">Copy my verdict</button> <button type="button" class="btn" id="who-clear">Clear saved case</button> <span id="who-note" class="small" aria-live="polite"></span></p>
<p class="small">Free · No sign-up · Runs on your device — your pick is saved only in this browser, and Clear removes it. Rules checked 16 December 2026; your airline and the border authority have the final word.</p>
<script>
var WHO = {
  "resident": ["YES — you need one", "Residents travelling internationally need a polio dose 4 weeks to 12 months before departure, on the NADRA-integrated certificate (Rs 100 via NIMS)."],
  "child": ["YES — children need one too", "The exit rule covers all ages, including infants. The child's dose is recorded against their B-Form number in NIMS; dose 4 weeks to 12 months before departure."],
  "visitor-long": ["YES — you need one", "Visitors who stayed in Pakistan longer than 4 weeks fall under the same exit rule: dose 4 weeks to 12 months before departure, NADRA-integrated certificate."],
  "visitor-short": ["NO — outside the rule", "Visitors who stayed in Pakistan for less than 4 weeks do not need the exit certificate. If your stay passes 4 weeks before you fly out, the rule starts applying to you."],
  "umrah": ["YES — and meningococcal too", "Pilgrims need the polio certificate (NADRA-integrated, mandatory at check-in since 14 September 2026, Karachi first) plus meningococcal ACYW at least 10 days before arrival in Saudi Arabia."],
  "domestic": ["NO — domestic flights are exempt", "The polio certificate is for international departures only. Flights inside Pakistan do not require it."],
  "entering": ["NO — it is an exit rule", "Entering Pakistan does not require a polio certificate. The check happens when you leave Pakistan on an international flight."]
};
(function () {
  var sel = document.getElementById("who-case"), out = document.getElementById("who-result"), note = document.getElementById("who-note");
  try { var saved = localStorage.getItem("certroute-who-case"); if (saved && WHO[saved]) sel.value = saved; } catch (e) {}
  function render() {
    var v = WHO[sel.value];
    out.innerHTML = "";
    var d = document.createElement("div"); d.className = "verdict";
    var h = document.createElement("strong"); h.textContent = v[0];
    var p = document.createElement("p"); p.textContent = v[1];
    d.appendChild(h); d.appendChild(p); out.appendChild(d);
    try { localStorage.setItem("certroute-who-case", sel.value); } catch (e) {}
  }
  sel.addEventListener("change", render); render();
  document.getElementById("who-copy").addEventListener("click", function () {
    var v = WHO[sel.value];
    var text = v[0] + " — " + v[1] + " (CertRoute, rules checked 16 December 2026: https://certroute.pages.dev/who-needs-polio-certificate-pakistan/)";
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { note.textContent = "Copied."; }, function () { note.textContent = text; });
    } else { note.textContent = text; }
  });
  document.getElementById("who-clear").addEventListener("click", function () {
    try { localStorage.removeItem("certroute-who-case"); } catch (e) {}
    note.textContent = "Saved case cleared from this device.";
  });
})();
</script>
<h2>Who needs it, who does not — the whole table</h2>
<table>
<tr><th>Traveller</th><th>Polio certificate to leave Pakistan?</th></tr>
<tr><td>Resident, any age, international flight</td><td><strong>Yes</strong> — dose 4 weeks–12 months before departure</td></tr>
<tr><td>Child or infant (B-Form)</td><td><strong>Yes</strong> — all ages covered</td></tr>
<tr><td>Visitor, stayed over 4 weeks</td><td><strong>Yes</strong> — same exit rule</td></tr>
<tr><td>Visitor, stayed under 4 weeks</td><td>No</td></tr>
<tr><td>Umrah / Hajj pilgrim</td><td><strong>Yes</strong> — plus meningococcal ACYW 10+ days before arrival</td></tr>
<tr><td>Domestic flight inside Pakistan</td><td>No</td></tr>
<tr><td>Entering Pakistan</td><td>No — exit rule only</td></tr>
</table>
<p class="small">Honest limit: enforcement has been expanding airport by airport since 14 September 2026 (Karachi first, then Peshawar, Islamabad and Lahore, Umrah/Hajj checked first). An airline can read the rule more strictly than this table — carrying the certificate is the safe move whenever your case says yes.</p>
<h2>How long is it valid — and how renewal works</h2>
<p>The dose counts for <strong>12 months</strong>: it must fall between 4 weeks and 12 months before your departure. The PDF itself stays in your NIMS record permanently, but once the dose is older than 12 months it no longer meets the rule. Renewal is simple: take a fresh dose at a centre that records into NIMS, then download a new certificate (Rs 100) — the <a href="/how-to-get-polio-certificate-pakistan/">step-by-step guide</a> walks through it. Not sure your dates fit? Use the <a href="/validity-windows/">validity checker</a> or the <a href="/vaccination-timeline-planner/">timeline planner</a>. Travelling without one? Read <a href="/no-polio-certificate-at-departure/">what happens at departure</a> first.</p>
<div dir="rtl" lang="ur">
<h2>اردو میں خلاصہ</h2>
<p>پاکستان سے بیرونِ ملک جانے والے ہر رہائشی کو — ہر عمر میں، بچوں سمیت — پولیو سرٹیفکیٹ چاہیے: خوراک روانگی سے 4 ہفتے سے 12 ماہ پہلے کی ہو اور سرٹیفکیٹ نادرا (NIMS) سے جاری شدہ ہو، فیس 100 روپے۔ جو مہمان پاکستان میں 4 ہفتے سے زیادہ ٹھہرے، اس پر بھی یہی اصول لاگو ہوتا ہے؛ 4 ہفتے سے کم قیام، ملکی پرواز، یا پاکستان میں داخلے کے لیے سرٹیفکیٹ درکار نہیں۔ خوراک 12 ماہ تک کارآمد رہتی ہے، اس کے بعد نئی خوراک لینی ہوگی۔</p>
</div>
<h2>Questions, answered</h2>
<h3>Who needs a polio certificate to travel from Pakistan?</h3>
<p>Residents of Pakistan travelling internationally at any age, and visitors who have stayed in Pakistan longer than 4 weeks. The dose must be 4 weeks to 12 months before departure, on the NADRA-integrated certificate.</p>
<h3>Do children need a polio certificate to leave Pakistan?</h3>
<p>Yes — the exit rule covers all ages, including infants. A child's dose is recorded against their B-Form number in NIMS.</p>
<h3>I visited Pakistan for less than 4 weeks. Do I need one?</h3>
<p>No — visitors who stayed in Pakistan for less than 4 weeks are outside the exit rule. If your stay passes 4 weeks before you fly out, the rule applies to you.</p>
<h3>How long is a polio certificate valid in Pakistan?</h3>
<p>The dose counts for 12 months: it must fall between 4 weeks and 12 months before departure. The PDF stays in your NIMS record, but a dose older than 12 months no longer meets the rule — take a fresh dose and download a new certificate.</p>
<h3>Is a polio certificate needed for domestic flights or to enter Pakistan?</h3>
<p>No. The certificate is an exit rule for international departures from Pakistan; domestic flights inside Pakistan and entering Pakistan do not require it.</p>
</section>""", faq_ld(WHO_FAQ))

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




# --- Ads/design fix 16 Dec 2026 (batch7b) postprocessor ---
# Sequential-loader placements kept on rebuild: leader below hero,
# Native near tool/result (one/page), 300x250 mid/end, cache-busts.
# Idempotent; existing Adsterra keys only (keys live in ads.js).
from html.parser import HTMLParser as _HTMLParser
LEADER = '<div class="ad-slot leader-slot" data-slot="page-top"></div>'
NATIVE = '<div class="ad-slot native-slot" data-slot="native"></div>'
BOTTOM = '<div class="ad-slot" data-slot="page-bottom"></div>'
SKIP_H2 = ("all our websites", "related sites", "answer in 10 seconds", "related pages")
HOME_ANCHORS = ["Browse it all instead", "Before you choose a country", "Changed recently",
                "Stickman video maker — FAQ"]
VOID = {"meta","link","img","br","hr","input","source","area","base","col","embed","track","wbr"}

class HeroFinder(_HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.html = html
        self.line_starts = [0]
        for m in re.finditer("\n", html): self.line_starts.append(m.end())
        self.stack = []          # (tag, is_hero)
        self.hero_end = None
        self.hero_seen = False
    def off(self):
        line, col = self.getpos()
        return self.line_starts[line-1] + col
    def handle_starttag(self, tag, attrs):
        if tag in VOID: return
        cls = dict(attrs).get("class", "") or ""
        toks = cls.split()
        is_hero = (not self.hero_seen) and any(t in toks for t in
                    ("hero", "hero-home", "hero-band", "page-hero", "showcase"))
        if is_hero: self.hero_seen = True
        self.stack.append((tag, is_hero))
    def handle_startendtag(self, tag, attrs): pass
    def handle_endtag(self, tag):
        # pop to matching tag
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                popped = self.stack[i:]
                del self.stack[i:]
                if any(h for _, h in popped) and self.hero_end is None:
                    end = self.html.find(">", self.off())
                    self.hero_end = end + 1 if end >= 0 else self.off()
                break

def hero_end(html):
    p = HeroFinder(html)
    try: p.feed(html)
    except Exception: pass
    if p.hero_end: return p.hero_end
    m = re.search(r"</h1>", html)
    if not m: return None
    end = m.end()
    m2 = re.match(r"\s*<p[^>]*>.*?</p>", html[end:], re.S)
    if m2: end += m2.end()
    return end

def insert_before_h2(html, h2_start):
    """Insert NATIVE before enclosing <section if it starts shortly before the h2."""
    sec = html.rfind("<section", 0, h2_start)
    if sec >= 0 and h2_start - sec < 500 and "</section>" not in html[sec:h2_start] \
       and "<h2" not in html[sec:h2_start]:
        return html[:sec] + NATIVE + "\n" + html[sec:]
    return html[:h2_start] + NATIVE + "\n" + html[h2_start:]

def fix_ads_html(html):
    # cache-bust
    html = re.sub(r'(style\.css|maker\.css|showcase\.css)(\?v=[^"\']*)?', r'\1?v=rounded18', html)
    html = re.sub(r'ads\.js(\?v=[^"\']*)?', 'ads.js?v=adsfix16b7', html)
    title = re.search(r"<title>([^<]*)</title>", html)
    is404 = bool(title and ("404" in title.group(1) or "not found" in title.group(1).lower()))
    he = hero_end(html)
    # --- leader: move below hero / add if missing (404: drop it, page is tiny)
    m = re.search(r'<div class="ad-slot leader-slot" data-slot="page-top"></div>', html)
    if is404 and m:
        html = html[:m.start()] + html[m.end():]
        m = None
    if he:
        if m and m.start() < he:
            html = html[:m.start()] + html[m.end():]
            he = hero_end(html)
            html = html[:he] + "\n" + LEADER + "\n" + html[he:]
        elif not m and not is404:
            html = html[:he] + "\n" + LEADER + "\n" + html[he:]
    # --- native: one per page, near tool/result
    if 'data-slot="native"' not in html and not is404:
        placed = False
        if "<!-- EXPORT -->" in html:  # SoundMint home: before export card, after studio/result
            html = html.replace("<!-- EXPORT -->", NATIVE + "\n  <!-- EXPORT -->", 1)
            placed = True
        if not placed:
            for anchor in HOME_ANCHORS:
                i = html.find(anchor)
                if i >= 0:
                    h2 = html.rfind("<h2", 0, i)
                    if h2 >= 0:
                        html = insert_before_h2(html, h2); placed = True; break
        if not placed:
            he = hero_end(html) or 0
            cands = []
            for m2 in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.S):
                txt = re.sub(r"<[^>]+>", "", m2.group(1)).strip().lower()
                if m2.start() > he and not any(s in txt for s in SKIP_H2):
                    cands.append(m2.start())
            # candidate points: 2nd h2 onward, then 1st h2, then before
            # in-content/results, then before page-bottom. Pick the first
            # with real content between it and every other slot.
            points = [(p, True) for p in cands[1:]] + [(cands[0], True)] if cands else []
            for slot in ("in-content", "results", "page-bottom"):
                i = html.find('data-slot="%s"' % slot)
                if i >= 0:
                    points.append((html.rfind("<div", 0, i), False))
            slot_pos = [m3.start() for m3 in re.finditer(r'data-slot=', html)]
            def dist(pos, sp):
                lo, hi = min(pos, sp), max(pos, sp)
                return len(re.sub(r"<[^>]+>", "", html[lo:hi]).strip())
            def separated(pos):
                # ignore the slot this point sits directly in front of
                return all(dist(pos, sp) >= 240 for sp in slot_pos
                           if not (0 <= sp - pos < 80))
            for pos, is_h2 in points:
                if separated(pos):
                    html = insert_before_h2(html, pos) if is_h2 else \
                        html[:pos] + NATIVE + "\n" + html[pos:]
                    placed = True
                    break
            if not placed and points:  # short page: maximise distance to other slots
                def min_dist(pos):
                    ds = [dist(pos, sp) for sp in slot_pos if not (0 <= sp - pos < 80)]
                    return min(ds) if ds else 9999
                pos, is_h2 = max(points, key=lambda pt: min_dist(pt[0]))
                html = insert_before_h2(html, pos) if is_h2 else \
                    html[:pos] + NATIVE + "\n" + html[pos:]
    # --- page-bottom + loader script for pages that had no ads at all
    if 'data-slot="page-bottom"' not in html and not is404:
        i = html.find("</main>")
        if i < 0: i = html.find("<footer")
        if i >= 0: html = html[:i] + BOTTOM + "\n" + html[i:]
    if "ads.js" not in html and not is404 and 'data-slot=' in html:
        html = html.replace("</body>", '<script src="/assets/js/ads.js?v=adsfix16b7" defer></script>\n</body>', 1)
    return html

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
            f.write(fix_ads_html(html))
    urls = [BASE + ("/" if rel == "index.html" else "/" + rel.replace("index.html", "")) for rel in PAGES if rel != "404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc><lastmod>2026-12-16</lastmod></url>" for u in sorted(urls)]
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"CertRoute built: {len(PAGES)} pages (incl. 404)")


if __name__ == "__main__":
    build()
