#!/usr/bin/env python3
"""CertRoute — which vaccine certificates does your route need?
Static build, fleet pattern. Colour #C62828. Checked 5 December 2026.
Facts from WHO/IHR, Saudi MoH pilgrim requirements, Pakistan NIMS/NADRA
notices and destination health ministries."""
import os

BASE = "https://certroute.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKED = "5 December 2026"
DISCLAIMER = ("CertRoute gives general information from official health and border sources, "
              "checked on the date shown. It is not medical or legal advice. Vaccination decisions "
              "belong with your doctor; entry decisions belong to the border authority.")

NAV = [("Route checker", "/"), ("Yellow fever", "/yellow-fever-matrix/"), ("Polio & Pakistan", "/polio-leaving-pakistan/"),
       ("Umrah & Hajj", "/umrah-hajj-certificates/"), ("Validity", "/validity-windows/"), ("About", "/about/")]


def head(title, desc, path, ld_extra=""):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"CertRoute","url":"' + BASE + '/"}')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CertRoute">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<header class="site-head">
  <a class="brand" href="/">Cert<span>Route</span></a>
  <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
</header>
<main>
"""


def foot():
    return f"""</main>
<footer class="site-foot">
  <p><strong>CertRoute</strong> — the right certificates for the route you are actually flying. Rules checked {CHECKED}.</p>
  <p class="small">{DISCLAIMER}</p>
  <p class="small">Before you fly: <a href="https://arrival-atlas.pages.dev">Arrival Atlas</a> (arrival forms & filing windows) · <a href="https://eta-atlas.pages.dev">ETA Atlas</a> (travel authorisations) · <a href="https://webmintpk.pages.dev">WebMint</a> (all our tools)</p>
  <p class="small"><a href="/about/">About</a> · <a href="/privacy/">Privacy</a></p>
</footer>
</body>
</html>
"""


def page(title, desc, path, body, ld_extra=""):
    return head(title, desc, path, ld_extra) + body + foot()


TOOL_LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication",'
           '"name":"CertRoute certificate checker","applicationCategory":"HealthApplication","operatingSystem":"Any",'
           '"offers":{"@type":"Offer","price":"0"},"url":"' + BASE + '/"}</script>')

TOOL_HTML = """<section class="tool" id="checker">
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
  </div>
  <div id="cr-result" aria-live="polite"></div>
</section>
<script src="/assets/js/tool.js"></script>"""

PAGES = {}

PAGES["index.html"] = page(
    "CertRoute — Which Vaccine Certificates Does Your Trip Need?",
    "Route checker for yellow fever, polio and meningococcal certificates: origin × destination × trip type, with the validity windows and the 2026 rule changes (Uganda, Pakistan's NADRA certificate).",
    "/", f"""
<section class="hero">
  <h1>The right certificates <span>for your route</span></h1>
  <p class="lede">A yellow fever certificate is not “for Africa” and a polio certificate is not “for Pakistanis” — each belongs to a specific route, with a specific validity window. One wrong date and the paper is worthless at the desk. Check your exact route.</p>
</section>
{TOOL_HTML}
<section>
  <h2>The three certificates that decide boarding</h2>
  <div class="cards">
    <div class="card"><h3>Yellow fever</h3><p>Required by risk-country arrivals in most of Africa — and Uganda dropped its requirement in October 2026. <a href="/yellow-fever-matrix/">The matrix →</a></p></div>
    <div class="card"><h3>Polio — leaving Pakistan</h3><p>A dose 4 weeks–12 months before departure, on the NADRA-integrated certificate enforced at airports since September 2026. <a href="/polio-leaving-pakistan/">Pakistan rules →</a></p></div>
    <div class="card"><h3>Umrah & Hajj</h3><p>Meningococcal ACYW for every pilgrim, polio for affected-country travellers, both with strict windows. <a href="/umrah-hajj-certificates/">Pilgrim certificates →</a></p></div>
    <div class="card"><h3>The transit trap</h3><p>A 13-hour transit in the wrong airport can make you an “arrival from a risk country”. <a href="/transit-trap/">How it works →</a></p></div>
    <div class="card"><h3>Validity windows</h3><p>Yellow fever: life, from day 10. Polio: 4 weeks–12 months. Meningococcal: 3 or 5 years by type. <a href="/validity-windows/">All windows →</a></p></div>
    <div class="card"><h3>The yellow booklet</h3><p>Getting the ICVP — where, for how much, and why the printed certificate beats the app. <a href="/icvp-booklet/">Get the booklet →</a></p></div>
  </div>
  <h2>Changed recently</h2>
  <p>Uganda removed its yellow fever requirement on <strong>2 October 2026</strong>; Pakistan made the NADRA-integrated polio certificate the enforced standard at its airports from <strong>14 September 2026</strong>. Rules like these move quietly — the <a href="/country-change-log/">change log</a> tracks them, and every page here is dated.</p>
</section>""", TOOL_LD)

PAGES["yellow-fever-matrix/index.html"] = page(
    "Yellow Fever Certificate Matrix — Who Requires It, From Whom",
    "The country-by-country matrix: which destinations require a yellow fever certificate from all arrivals, which only from risk-country arrivals, and Uganda's October 2026 removal.",
    "/yellow-fever-matrix/", """
<section class="hero"><h1>The yellow fever matrix: <span>it depends where you start</span></h1>
<p class="lede">Almost no country asks every traveller for a yellow fever certificate. Almost every risk-adjacent country asks travellers arriving from a risk country. That single distinction is the whole matrix.</p></section>
<section>
<table>
<tr><th>Destination</th><th>Certificate required from</th></tr>
<tr><td>Nigeria</td><td><strong>All arrivals</strong> (age 9 months+)</td></tr>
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

PAGES["polio-leaving-pakistan/index.html"] = page(
    "Polio Certificate for Leaving Pakistan — The 4-Week to 12-Month Rule",
    "Every traveller leaving Pakistan needs a polio dose 4 weeks to 12 months before departure, on the NADRA-integrated certificate (Rs 100 via NIMS), enforced at airports since 14 September 2026.",
    "/polio-leaving-pakistan/", """
<section class="hero"><h1>Leaving Pakistan: <span>the polio dose is an exit rule</span></h1>
<p class="lede">Pakistan is one of the last two polio-endemic countries, so the certificate is checked on the way OUT — at the Pakistani airport, before your destination ever sees you.</p></section>
<section>
<h2>The rule</h2>
<ul>
<li><strong>Who:</strong> all travellers departing Pakistan internationally, any destination.</li>
<li><strong>What:</strong> one polio dose (OPV or IPV) given <strong>at least 4 weeks and at most 12 months</strong> before departure.</li>
<li><strong>Proof:</strong> the NADRA-integrated vaccination certificate, issued through NIMS for a fee of <strong>Rs 100</strong>. Since <strong>14 September 2026</strong>, Pakistani airports enforce the integrated certificate — enforcement began at Karachi with an Umrah focus and has been expanding.</li>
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
<li>Required for Umrah and Hajj pilgrims aged <strong>1 year and over</strong>.</li>
<li>Given <strong>at least 10 days before arrival</strong>.</li>
<li><strong>Conjugate vaccine:</strong> certificate valid <strong>5 years</strong>. <strong>Polysaccharide:</strong> valid <strong>3 years</strong>. Certificate silent on the type? It is read as <strong>3 years</strong>.</li>
</ul>
<h2>Polio — pilgrims from affected states</h2>
<ul>
<li>At least one dose, <strong>at least 4 weeks before arrival</strong>: <strong>IPV within the last 12 months</strong> or <strong>OPV within the last 6 months</strong>.</li>
<li>Pakistani pilgrims: this sits ON TOP of Pakistan’s own exit rule — one dose can satisfy both if its date falls inside both windows.</li>
</ul>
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
<tr><td>Dose timing</td><td>4 weeks – 12 months before departure</td><td>≥4 weeks before arrival; IPV ≤12 months or OPV ≤6 months</td></tr>
<tr><td>Proof</td><td>NADRA-integrated certificate (NIMS, Rs 100)</td><td>Vaccination certificate / ICVP</td></tr>
<tr><td>Checked by</td><td>Pakistani airport health & airline desks</td><td>Saudi border health control</td></tr>
</table>
<h2>The one-dose solution</h2>
<p>A single <strong>IPV dose taken 4–8 weeks before departure</strong> sits comfortably inside both windows for most trips: old enough for the 4-week floor at both ends, young enough for both 12-month ceilings. OPV takers must watch Saudi’s tighter 6-month ceiling. Take the dose, take the NADRA certificate, print two copies, and put one in each bag.</p>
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
<tr><td>Meningococcal ACYW — polysaccharide</td><td>10 days before arrival</td><td>3 years (also the default if the type is unstated)</td></tr>
</table>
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
<li>Check the transit airport against the risk list whenever a layover passes 12 hours — the route checker’s transit option does this.</li>
<li>If the trip matters and the layover is long, get vaccinated at least 10 days out and carry the ICVP: it is valid for life and ends the argument forever.</li>
<li>Shorten the layover below 12 hours or reroute through a non-risk hub (Gulf hubs are the usual fix).</li>
<li>Never rely on “I stayed airside” — most rules count time, not immigration stamps.</li>
</ol>
<p><a href="/">Check your route, transit included →</a></p>
</section>""")

PAGES["country-change-log/index.html"] = page(
    "Certificate Rules Change Log — Uganda 2026, Pakistan 2026, YF-for-Life 2016",
    "The dated log of certificate-rule changes: Uganda drops yellow fever (Oct 2026), Pakistan enforces the NADRA polio certificate (Sep 2026), yellow fever becomes valid for life (2016).",
    "/country-change-log/", """
<section class="hero"><h1>The change log: <span>certificate rules move quietly</span></h1>
<p class="lede">Nobody announces these changes to travellers. They surface as a refused boarding pass. This log records every change we verify, with its date.</p></section>
<section>
<table>
<tr><th>Date</th><th>Change</th></tr>
<tr><td>2 Oct 2026</td><td><strong>Uganda</strong> drops its yellow fever certificate requirement for arriving travellers (NCIC notice).</td></tr>
<tr><td>14 Sep 2026</td><td><strong>Pakistan</strong> begins enforcing the NADRA-integrated polio certificate at airports, starting with Karachi and Umrah traffic.</td></tr>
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
    "The route checker runs in your browser. No account, no health details uploaded — we neither need nor want them.",
    "/privacy/", """
<section class="hero"><h1>Privacy</h1></section>
<section>
<p>The route checker runs entirely in your browser: the route you pick never leaves your device. We do not ask for names, passport details or vaccination records, and there is no account to create. We do not collect, sell or share personal information. If advertising is added later, this page will be updated first with what it does and how to opt out.</p>
</section>""")

PAGES["404.html"] = head("Page not found — CertRoute", "That page is not here.", "/404.html") + """
<section class="hero"><h1>404 — <span>wrong route</span></h1>
<p class="lede">That page does not exist. The checker does:</p>
<p><a class="btn" href="/">Open the route checker</a></p></section>""" + foot()


def build():
    for rel, html in PAGES.items():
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
