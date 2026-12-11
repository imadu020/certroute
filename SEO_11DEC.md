# CertRoute — Enhancement + SEO/Query Pass (11 Dec 2026)

Live: https://certroute.pages.dev · Repo: imadu020/certroute (master) · Identity #C62828 unchanged.
All completions agent-claimed, awaiting Imad's rendered-eye verdict.
Live GSC/Bing query data PARKED (websites login unavailable) — keyword/competitor research used instead; no query volumes are claimed anywhere below.

## Deep review (this pass)
- Live homepage verified 200 before starting; 16 sitemap pages, checker 16×19×7 = 2,128 combos, matrix 304 cells, wallet + .txt download, dose-window tool — all from the 8–9 Dec rebuild, still sound.
- Stranger test (code + local serve): checker renders a verdict on load with defaults; new planner renders a plan on load (travel date defaults to today+42); new how-to checklist ticks/downloads without instruction. No browser available in this lane, so no rendered screenshot claim is made.
- Own-result: planner windows are derived from the same constants `doseWindow()` enforces and are test-pinned to agree at every window edge; plan .txt carries the rendered rows verbatim; how-to checklist .txt is generated from the user's actual ticks in the DOM.
- Defects found & fixed: stale "checked 5 December 2026" strings inside tool.js (checklist/render/no-certificate) vs 8 Dec site date; polio page hedged on children ("check NIMS guidance for infants") when the rule is all-ages with B-Form/CRC records; meta descriptions up to 248 chars; titles up to 85 chars; ACWY/MenACWY spelling (what users search) absent — site only said ACYW.

## Competitor / query evidence (web research, 11 Dec 2026)
- Ranking pages for "polio certificate Pakistan NIMS download" are step-by-step portal guides (dose → CNIC record → Rs 100 → PDF, B-Form for children, record-missing fix). CertRoute had the rule but not the procedure — biggest gap, now closed.
- Umrah vaccine queries use "meningitis ACWY / MenACWY", validity-by-type tables, and "how many days before" phrasing; Saudi MoH 1447H (2026) still the current published edition (no 1448H found) — site wording re-verified against it.
- Yellow-fever listicles still list Uganda (and Rwanda-from-all) as requiring certificates; Uganda dropped it 2 Oct 2026 and Rwanda's own guidance is from-endemic-only. CertRoute was already right on Uganda; Rwanda now has an explicit contested-cell note citing Rwandan guidance (re-checked 11 Dec).
- "How long is a yellow fever certificate valid / booster after 10 years" and transit-layover queries remain the evergreen YF intents — FAQ added.

## Changes shipped
New pages (genuine utility, standard ad slots page-top/page-bottom only, no new keys):
1. `/vaccination-timeline-planner/` — travel date + certificate picker → exact earliest/latest dose dates per certificate with window-open / opens-later / deadline-passed status, .txt plan download, print. WebApplication + FAQ schema.
2. `/how-to-get-polio-certificate-pakistan/` — 6-step NIMS procedure, what-to-have-ready, children/B-Form, troubleshooting (missing record, camp dose, airport), tick-off checklist with .txt download matching ticks, print. HowTo + FAQ schema.
Enhancements:
- Print stylesheet (one-pager: header/ads/footer/sisters hidden) — closes part of the deferred print/PDF gap.
- FAQ sections + FAQPage schema on yellow-fever, polio-Pakistan, Umrah pages (visible text matches schema); ACWY/MenACWY alias explained; children/B-Form corrected.
- Query-led titles (all ≤62 chars) and descriptions (~137–163 chars) across the site; og:image:alt + twitter:image; sitemap `<lastmod>2026-12-11</lastmod>` on all 18 URLs; nav gains Timeline planner; homepage proof row 14 guides + 2 new cards; rules-checked date → 11 December 2026 (spot re-verification: Saudi 1447H currency, Rwanda guidance, NIMS procedure/fee).
- Ads: byte-untouched (`git diff assets/js/ads.js` = 0 lines; per-placement keys from 9 Dec harvest remain; no popunder/social bar added; one Native max preserved). New pages use the standard slots only; new downloads carry no sponsored tab.
- Halal screen: no gambling/alcohol/astrology/dating/adult/riba content — health-certificate information only.

## Verification
- `node tests/test_11dec.js` 5/5 (planner windows, statuses, planner↔doseWindow edge agreement, invalid input, plan-text verbatim, checked-date, rule pins).
- Existing `tests/test_wave_c.js`: 33 checks passed (jsdom DOM suites skipped — jsdom not installed in this lane).
- Audit script: 18 pages, unique titles, one H1 each, canonicals present, all JSON-LD parses, no broken internal links (one query-string false positive).
- Local serve: `/`, both new pages, Umrah page → 200. Live verification + IndexNow recorded in the fleet report for this pass.

## Top how-to queries for the tutorial-video lane
1. How to download polio certificate online in Pakistan (NIMS NADRA step by step)
2. How many days before Umrah should I take the meningitis (ACWY) vaccine?
3. How to check which vaccine certificates my route needs (yellow fever / polio / Umrah)
4. Polio certificate for children travelling from Pakistan — B-Form explained
5. How long is a yellow fever certificate valid — do I need a booster after 10 years?

## Deferrals
- Traveller-age input, per-cell source citations, medical-exemption guidance (ranked in 8 Dec review, still open).
- Full PDF export (print stylesheet + .txt shipped instead).
- Live GSC query data — parked until websites login returns; re-run query targeting with real data then.
- Rendered-eye / real-browser pass owed (no browser in this lane).
