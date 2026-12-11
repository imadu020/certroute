/* CertRoute — which vaccine certificates does your route need?
   Pure logic exported for headless tests; DOM wiring in the browser only.
   Rules from WHO/IHR sources, Saudi MoH pilgrim health requirements,
   Pakistan NIMS/NADRA notices and destination health ministries,
   rules re-verified 11 December 2026; Saudi polio/meningococcal detail from the Saudi MoH Umrah 1447H (2026) document and the WHO 46th Polio IHR statement of 13 November 2026. */
(function () {
  "use strict";

  var ORIGINS = [
    ["pakistan", "Pakistan"],
    ["afghanistan", "Afghanistan"],
    ["nigeria", "Nigeria"],
    ["kenya", "Kenya"],
    ["ethiopia", "Ethiopia"],
    ["ghana", "Ghana"],
    ["mozambique", "Mozambique"],
    ["dr-congo", "DR Congo"],
    ["guinea", "Guinea"],
    ["india", "India"],
    ["bangladesh", "Bangladesh"],
    ["uae", "United Arab Emirates"],
    ["saudi-arabia", "Saudi Arabia"],
    ["united-kingdom", "United Kingdom"],
    ["united-states", "United States"],
    ["other", "Another country"]
  ];

  var DESTS = [
    ["saudi-arabia", "Saudi Arabia"],
    ["kenya", "Kenya"],
    ["tanzania", "Tanzania"],
    ["uganda", "Uganda"],
    ["rwanda", "Rwanda"],
    ["zambia", "Zambia"],
    ["zimbabwe", "Zimbabwe"],
    ["botswana", "Botswana"],
    ["namibia", "Namibia"],
    ["south-africa", "South Africa"],
    ["nigeria", "Nigeria"],
    ["brazil", "Brazil"],
    ["india", "India"],
    ["pakistan", "Pakistan"],
    ["uae", "United Arab Emirates"],
    ["ghana", "Ghana"],
    ["ethiopia", "Ethiopia"],
    ["united-kingdom", "United Kingdom"],
    ["united-states", "United States"]
  ];

  var TRIPS = [
    ["tourism", "Tourism / visit"],
    ["umrah-hajj", "Umrah or Hajj (Saudi Arabia)"],
    ["work", "Work / residence"],
    ["work-long-stay", "Work — long stay (over 4 weeks)"],
    ["student-long-stay", "Study — long stay (over 4 weeks)"],
    ["transit-short", "Transit — under 12 hours"],
    ["transit-long", "Transit — over 12 hours"]
  ];

  /* Yellow-fever-risk origins in this list (WHO risk classification). */
  var YF_RISK = { nigeria: 1, kenya: 1, ethiopia: 1, ghana: 1, "dr-congo": 1, guinea: 1 };
  /* Polio-affected origins: endemic (PK, AF) + circulating vaccine-derived (NG). */
  var POLIO_AFFECTED = { pakistan: 1, afghanistan: 1, nigeria: 1, ethiopia: 1, mozambique: 1, "dr-congo": 1, guinea: 1 };
  var POLIO_ENDEMIC = { pakistan: 1, afghanistan: 1 };
  /* Destinations requiring a YF certificate from risk-country arrivals. */
  var YF_FROM_RISK = { kenya: 1, tanzania: 1, rwanda: 1, zambia: 1, zimbabwe: 1, botswana: 1,
                       namibia: 1, "south-africa": 1, "saudi-arabia": 1, india: 1, pakistan: 1, ethiopia: 1, uae: 1 };
  /* Destinations requiring a YF certificate from ALL arrivals (WHO country list). */
  var YF_ALL = { nigeria: 1, ghana: 1 };
  /* Saudi Umrah 1447H (2026) polio tables: Table 2 = at least one bOPV or IPV dose;
     Table 3 = at least one IPV dose (type-2 OPV certificate accepted if IPV unavailable). */
  var SAUDI_POLIO_BOPV = { pakistan: 1, afghanistan: 1, mozambique: 1, "dr-congo": 1, guinea: 1 };
  var SAUDI_POLIO_IPV = { nigeria: 1, kenya: 1, ethiopia: 1 };
  /* Uganda removed from YF_FROM_RISK: requirement dropped 2 Oct 2026. */

  /* Destinations that require YF proof after a transit through a risk-country
     airport regardless of transit duration (WHO country list, footnote 8). */
  var TRANSIT_ANY_DURATION = { botswana: 1, india: 1 };

  /* Union of ORIGINS and DESTS codes with their labels (dedupe, ORIGINS
     order first, then DESTS extras) — the transit-country picker list. */
  var TRANSIT_COUNTRIES = (function () {
    var seen = {}, list = [];
    ORIGINS.concat(DESTS).forEach(function (x) {
      if (!seen[x[0]]) { seen[x[0]] = 1; list.push([x[0], x[1]]); }
    });
    return list;
  })();

  function transitArg(obj) {
    if (!obj || !obj.transit) return undefined;
    return { country: obj.transit, hours: obj.thours };
  }
  function transitLine(obj) {
    if (!obj || !obj.transit) return null;
    return "Transit: " + label(TRANSIT_COUNTRIES, obj.transit) +
      " (" + (obj.thours === "long" ? "Over" : "Under") + " 12 hours)";
  }

  function check(origin, dest, trip, transit) {
    if (origin === dest) {
      return [{ cert: "Same-country route", status: "none",
        detail: "This checker covers international routes. Travel inside one country needs no international vaccine certificate — the rules here bite when you cross a border." }];
    }
    var out = [];
    var yfRisk = !!YF_RISK[origin];
    var polioAff = !!POLIO_AFFECTED[origin];

    /* --- Yellow fever --- */
    if (YF_ALL[dest]) {
      out.push({ cert: "Yellow fever (ICVP)", status: "required",
        detail: "This destination requires a yellow fever certificate from all arriving travellers (age 9 months and over), whatever the origin. Valid for life, starting 10 days after vaccination." });
    } else if (YF_FROM_RISK[dest] && yfRisk) {
      out.push({ cert: "Yellow fever (ICVP)", status: "required",
        detail: "Your origin is a yellow-fever-risk country, so this destination requires your certificate. Valid for life, starting 10 days after vaccination — vaccinate at least 10 days before departure." });
    } else if (dest === "uganda") {
      out.push({ cert: "Yellow fever", status: "none",
        detail: "Uganda dropped its yellow fever certificate requirement on 2 October 2026. Vaccination is still recommended if you visit risk areas, but no certificate is checked." });
    } else if (dest === "brazil") {
      out.push({ cert: "Yellow fever", status: "recommended",
        detail: "Brazil does not require a certificate for entry, but vaccination is recommended for most of the country — and a certificate helps if you travel onward to a country that requires one from risk-country arrivals." });
    } else if (YF_FROM_RISK[dest]) {
      out.push({ cert: "Yellow fever", status: "none",
        detail: "No certificate needed from your origin: this destination only requires one from travellers arriving from yellow-fever-risk countries. A transit over 12 hours in a risk country can change that — see the transit trap." });
    }

    /* --- Saudi pilgrimage requirements --- */
    if (dest === "saudi-arabia" && trip === "umrah-hajj") {
      out.push({ cert: "Meningococcal ACYW", status: "required",
        detail: "Required for every Umrah pilgrim, from every country, at least 10 days before arrival (Saudi MoH Umrah 1447H, 2026). A quadrivalent ACYW conjugate certificate — or the pentavalent ACYWX conjugate — is valid 5 years; polysaccharide 3 years; if the certificate does not state the type, it is treated as 3 years." });
      out.push({ cert: "COVID-19 proof (Umrah — required for listed groups only)", status: "required",
        detail: "Under the Saudi MoH Umrah 1447H (2026) requirements, proof of COVID-19 vaccination or immunity is REQUIRED only if you are in a listed group: over 65, pregnant, or living with a listed chronic condition (including chronic heart, respiratory or kidney disease, hereditary blood disorders, immunodeficiency, cancer or chronic neurological disease). Accepted proof: one dose of an updated 2025-2026 vaccine, a completed primary series from 2021-2024, or laboratory-confirmed recovery during 2025. Pilgrims outside those groups are not asked for it." });
      out.push({ cert: "Seasonal influenza", status: "recommended",
        detail: "Saudi health authorities recommend influenza vaccination for pilgrims, especially the elderly and chronically ill. It is a recommendation, not an entry condition." });
    }

    /* --- Polio --- */
    if (origin === "pakistan") {
      out.push({ cert: "Polio (Pakistan exit rule)", status: "required",
        detail: "Pakistan requires a polio dose given 4 weeks to 12 months before departure, recorded on the NADRA-integrated certificate (fee Rs 100 via NIMS). Since 14 September 2026 the NADRA-integrated certificate has been mandatory for Hajj and Umrah pilgrims — Karachi first, then Peshawar, Islamabad and Lahore — and enforcement is expanding to other departures; carry the printed certificate, not just the app screen." });
    } else if (origin === "afghanistan") {
      out.push({ cert: "Polio (Afghanistan exit rule)", status: "required",
        detail: "Afghanistan is polio-endemic: travellers are required to show a polio dose given 4 weeks to 12 months before departure under the WHO temporary recommendations, and vaccination is offered at border points." });
    }
    if (dest === "saudi-arabia" && SAUDI_POLIO_BOPV[origin]) {
      if (trip === "umrah-hajj") {
        out.push({ cert: "Polio (Saudi arrival rule)", status: "required",
          detail: "Saudi Arabia's Umrah 1447H (2026) requirements list your origin in its polio Table 2: at least one dose of bOPV or IPV before travel, whatever your age or previous vaccination status. The document recommends the IPV dose be within the previous 12 months (OPV within the previous 6 months) and at least 4 weeks before arrival." });
      } else {
        out.push({ cert: "Polio (Saudi arrival rule)", status: "recommended",
          detail: "Your origin is listed in Saudi Arabia's published polio tables (Umrah 1447H requirements, Table 2: at least one dose of bOPV or IPV). Those tables formally govern Umrah travel, but Saudi border health checks travellers from polio-affected countries — carry the certificate. The document recommends the IPV dose be within the previous 12 months (OPV within the previous 6 months) and at least 4 weeks before arrival." });
      }
    } else if (dest === "saudi-arabia" && SAUDI_POLIO_IPV[origin]) {
      if (trip === "umrah-hajj") {
        out.push({ cert: "Polio (Saudi arrival rule — IPV)", status: "required",
          detail: "Saudi Arabia's Umrah 1447H (2026) requirements list your origin in its polio Table 3: at least one dose of IPV before travel, whatever your age or previous vaccination status. If IPV is not available, a certificate for at least one dose of a type-2-containing OPV (including novel OPV2) is accepted." });
      } else {
        out.push({ cert: "Polio (Saudi arrival rule — IPV)", status: "recommended",
          detail: "Your origin is listed in Saudi Arabia's published polio tables (Umrah 1447H requirements, Table 3: at least one dose of IPV). Those tables formally govern Umrah travel, but Saudi border health checks travellers from polio-affected countries — carry the certificate. If IPV is not available, a certificate for at least one dose of a type-2-containing OPV (including novel OPV2) is accepted. The document recommends the dose be given at least 4 weeks before arrival." });
      }
    } else if (polioAff && dest !== "saudi-arabia") {
      out.push({ cert: "Polio (destination check)", status: "recommended",
        detail: "Under WHO temporary recommendations, destination states are advised to require proof of polio vaccination from travellers from polio-affected countries, and some check at arrival. Carry your certificate even where this checker does not mark it required." });
    }
    if ((dest === "pakistan" || dest === "afghanistan") && !POLIO_ENDEMIC[origin]) {
      var longStay = (trip === "work-long-stay" || trip === "student-long-stay");
      out.push({ cert: "Polio (long-stay exit)", status: longStay ? "required" : "recommended",
        detail: "Under the WHO temporary recommendations (extended again on 13 November 2026 after the 46th Polio IHR Emergency Committee), residents and long-term visitors — anyone staying more than 4 weeks in Pakistan or Afghanistan — should receive a polio dose 4 weeks to 12 months before they LEAVE, recorded on an ICVP. Note it on arrival, not at the departure gate." });
    }
    if (dest === "afghanistan") {
      out.push({ cert: "Polio (Afghanistan entry)", status: "recommended",
        detail: "Afghanistan is polio-endemic; vaccination is checked and offered at border crossing points. Arrive vaccinated, with your certificate." });
    }

    /* --- Transit --- */
    var hasTransitCountry = !!(transit && transit.country);
    if (hasTransitCountry && YF_RISK[transit.country] &&
        transit.country !== origin && transit.country !== dest) {
      var yfAlreadyRequired = out.some(function (r) {
        return r.status === "required" && r.cert.indexOf("Yellow fever") === 0;
      });
      if (!yfAlreadyRequired) {
        if (YF_ALL[dest] || YF_FROM_RISK[dest]) {
          if (TRANSIT_ANY_DURATION[dest]) {
            out.push({ cert: "Yellow fever (ICVP) — transit rule", status: "required",
              detail: "This destination requires a certificate from any traveller who has transited through a risk-country airport, whatever the transit length (WHO country list). Your transit airport is in a yellow-fever-risk country, so the rule applies to you even though your origin is safe. Valid for life, starting 10 days after vaccination." });
          } else if (transit.hours === "long") {
            out.push({ cert: "Yellow fever (ICVP) — transit rule", status: "required",
              detail: "A transit over 12 hours in a risk country makes you an arrival from that country at this destination, and this destination requires a yellow fever certificate from risk-country arrivals. Valid for life, starting 10 days after vaccination." });
          }
        } else if (dest !== "uganda" && dest !== "brazil" && transit.hours === "long") {
          out.push({ cert: "Yellow fever (ICVP) — transit rule", status: "recommended",
            detail: "This destination has no yellow fever certificate rule of its own, but a transit over 12 hours in a risk country can make you an arrival from that country for onward checks — carry a certificate." });
        }
      }
    }
    if (trip === "transit-long" && !hasTransitCountry) {
      out.push({ cert: "Transit warning", status: "recommended",
        detail: "A transit over 12 hours in a yellow-fever-risk country can make you an “arrival from a risk country” at your final destination — its yellow fever rule then applies to you even if your origin is safe. If your transit airport is in a risk country, carry a certificate." });
    }

    if (!out.length) {
      out.push({ cert: "No certificates", status: "none",
        detail: "No vaccine certificate is required for this route on the rules checked 11 December 2026. Routine vaccinations are still a health decision worth a doctor’s visit before any long trip." });
    }
    return out;
  }

  /* --- Dose-window checker: does a dose given on doseISO count for travel
     on travelISO? Pure, date-only (UTC, whole days). Invalid input → null. --- */
  function parseISODate(s) {
    if (typeof s !== "string") return null;
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
    if (!m) return null;
    var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
    var t = Date.UTC(y, mo - 1, d);
    var dt = new Date(t);
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) return null;
    return t;
  }
  function isoOf(t) { return new Date(t).toISOString().slice(0, 10); }
  var DAY_MS = 86400000;

  function doseWindow(certKey, doseISO, travelISO, opt) {
    var dose = parseISODate(doseISO), travel = parseISODate(travelISO);
    if (dose === null || travel === null) return null;
    var days = Math.round((travel - dose) / DAY_MS);
    if (certKey === "yellow-fever") {
      if (days < 10) return { verdict: "too-early",
        text: "Yellow fever: a certificate counts from 10 days after vaccination and never expires. This dose counts from " + isoOf(dose + 10 * DAY_MS) + " — too early for travel on " + travelISO + "." };
      return { verdict: "counts",
        text: "Yellow fever: a certificate counts from 10 days after vaccination and never expires. This dose counts for travel on " + travelISO + "." };
    }
    if (certKey === "polio-exit") {
      var rule = "Polio exit window: a dose counts from 4 weeks to 12 months before departure.";
      if (days < 28) return { verdict: "too-early", text: rule + " This dose was given " + days + " days before departure — too early." };
      if (days > 365) return { verdict: "too-old", text: rule + " This dose was given " + days + " days before departure — too old." };
      return { verdict: "counts", text: rule + " This dose counts for departure on " + travelISO + "." };
    }
    if (certKey === "polio-saudi") {
      if (opt !== "ipv" && opt !== "opv") return null;
      var win = opt === "ipv" ? 365 : 182;
      var srule = "Saudi polio: at least one dose is required; Saudi Arabia recommends it be given at least 4 weeks before arrival and within the previous " + (opt === "ipv" ? "12 months (IPV)" : "6 months (OPV)") + " — the window is a Saudi recommendation, not the requirement.";
      if (days >= 28 && days <= win) return { verdict: "counts", text: srule + " This dose sits inside that recommended window and counts." };
      return { verdict: "counts-note", text: srule + " This dose is outside that recommended window, but the dose still counts — the window is a Saudi recommendation, not the requirement." };
    }
    if (certKey === "meningococcal") {
      var menType = (opt === undefined || opt === null || opt === "") ? "unstated" : opt;
      if (menType !== "conjugate" && menType !== "polysaccharide" && menType !== "unstated") return null;
      var limit = menType === "conjugate" ? 1825 : 1095;
      var mrule = "Meningococcal ACYW: the dose must be given at least 10 days before arrival; a conjugate certificate is valid 5 years, polysaccharide (or unstated type) 3 years.";
      if (days < 10) return { verdict: "too-early", text: mrule + " This dose was given " + days + " days before travel — too early." };
      if (days > limit) return { verdict: "too-old", text: mrule + " This dose was given " + days + " days before travel — past its " + (menType === "conjugate" ? "5-year" : "3-year") + " validity." };
      return { verdict: "counts", text: mrule + " This dose counts for travel on " + travelISO + "." };
    }
    return null;
  }


  /* --- Vaccination timeline planner: given a travel date, the exact dose
     window for each certificate, derived from the same windows doseWindow()
     enforces. todayISO is injected so tests are deterministic. --- */
  function planTimeline(travelISO, todayISO) {
    var travel = parseISODate(travelISO), today = parseISODate(todayISO);
    if (travel === null || today === null) return null;
    function row(key, cert, earliestDays, latestDays, note) {
      var earliest = earliestDays === null ? null : isoOf(travel - earliestDays * DAY_MS);
      var latest = isoOf(travel - latestDays * DAY_MS);
      var status;
      if (today > travel - latestDays * DAY_MS) status = "deadline-passed";
      else if (earliestDays !== null && today < travel - earliestDays * DAY_MS) status = "opens-later";
      else status = "window-open";
      return { key: key, cert: cert, earliest: earliest, latest: latest, status: status, note: note };
    }
    return [
      row("yellow-fever", "Yellow fever (ICVP)", null, 10,
        "Valid for life from 10 days after vaccination. If you were vaccinated years ago, it still counts — no booster needed for the certificate."),
      row("polio-exit", "Polio — Pakistan / Afghanistan exit", 365, 28,
        "Dose must be 4 weeks to 12 months before departure, on the NADRA-integrated certificate (Pakistan). A childhood dose does not count."),
      row("meningococcal-conjugate", "Meningococcal ACYW/ACWY conjugate (Umrah & Hajj)", 1825, 10,
        "Conjugate (ACYW or pentavalent ACYWX) certificate valid 5 years; dose at least 10 days before arrival in Saudi Arabia."),
      row("meningococcal-polysaccharide", "Meningococcal ACYW/ACWY polysaccharide (Umrah & Hajj)", 1095, 10,
        "Polysaccharide certificate valid 3 years — and 3 years is also how Saudi Arabia reads a certificate that does not state the vaccine type."),
      row("polio-saudi", "Polio — Saudi arrival (recommended window)", 365, 28,
        "Saudi Arabia requires the dose for listed origins and recommends IPV within 12 months (OPV within 6 months), at least 4 weeks before arrival. The window is a recommendation, not the requirement.")
    ];
  }

  var PLAN_STATUS = { "window-open": "Window open now", "opens-later": "Window opens later",
    "deadline-passed": "New-dose deadline passed" };

  function buildPlanText(travelISO, rows) {
    var lines = ["CertRoute — Vaccination timeline plan",
      "Travel / arrival date: " + travelISO,
      "Rules checked 11 December 2026 against WHO, Saudi MoH and national sources.", ""];
    rows.forEach(function (r) {
      lines.push(r.cert + " — " + PLAN_STATUS[r.status]);
      lines.push("    Dose window: " + (r.earliest ? r.earliest + " to " : "any time up to ") + r.latest);
      lines.push("    " + r.note);
    });
    lines.push("", "Information, not medical or legal advice — your airline and the destination's health authority have the final word.");
    return lines.join("\n");
  }

  var TAG = { required: ["Required", "v-banned"], recommended: ["Recommended / carry it", "v-declare"], none: ["Not required", "v-allowed"] };

  /* The matrix grid's default trip type: the first trip type in the data. */
  var DEFAULT_TRIP = TRIPS[0][0];

  /* One verdict class for a whole route: the strongest class check() returned. */
  function verdictClass(rows) {
    var hasRec = false;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].status === "required") return "required";
      if (rows[i].status === "recommended") hasRec = true;
    }
    return hasRec ? "recommended" : "none";
  }
  function verdictLabel(status) { return TAG[status][0]; }

  /* Every origin × destination cell for one trip type. Rows are check()'s own
     output, verbatim — the grid displays nothing check() did not return. */
  function matrixCells(trip) {
    trip = trip || DEFAULT_TRIP;
    var cells = [];
    ORIGINS.forEach(function (o) {
      DESTS.forEach(function (d) {
        var rows = check(o[0], d[0], trip);
        cells.push({ origin: o[0], dest: d[0], trip: trip, rows: rows, status: verdictClass(rows) });
      });
    });
    return cells;
  }

  /* Total verified combinations, computed from the data — never typed. */
  function totalCombos() { return ORIGINS.length * DESTS.length * TRIPS.length; }

  function label(list, value) {
    for (var i = 0; i < list.length; i++) { if (list[i][0] === value) return list[i][1]; }
    return value;
  }

  /* Plain-text checklist for a saved route — steps and facts come only from check(). */
  function buildChecklist(saved) {
    var rows = check(saved.origin, saved.dest, saved.trip, transitArg(saved));
    var ticks = saved.ticks || {};
    var done = rows.filter(function (r) { return !!ticks[r.cert]; }).length;
    var lines = ["CertRoute — My route checklist",
      "Route: " + label(ORIGINS, saved.origin) + " to " + label(DESTS, saved.dest) + " — " + label(TRIPS, saved.trip)];
    var tl = transitLine(saved); if (tl) lines.push(tl);
    lines.push(
      "Progress: " + done + " of " + rows.length + " steps ticked",
      "Rules checked 11 December 2026 against WHO, Saudi MoH and national sources.",
      "");
    rows.forEach(function (r) {
      lines.push((ticks[r.cert] ? "[x] " : "[ ] ") + r.cert + " — " + TAG[r.status][0]);
      lines.push("    " + r.detail);
    });
    lines.push("", "Saved on this device only — nothing is sent anywhere.",
      "Information, not medical or legal advice — your airline and the destination's health authority have the final word.");
    return lines.join("\n");
  }

  /* --- Certificate wallet: many travellers, each with their own route + ticks.
     Pure helpers (no DOM) so tests can exercise them headlessly. --- */
  function buildWalletChecklist(trav) {
    var rows = check(trav.origin, trav.dest, trav.trip, transitArg(trav));
    var ticks = trav.ticks || {};
    var done = rows.filter(function (r) { return !!ticks[r.cert]; }).length;
    var lines = ["CertRoute — Certificate wallet checklist",
      "Traveller: " + (trav.name || "Traveller"),
      "Route: " + label(ORIGINS, trav.origin) + " to " + label(DESTS, trav.dest) + " — " + label(TRIPS, trav.trip)];
    var tl = transitLine(trav); if (tl) lines.push(tl);
    lines.push(
      "Progress: " + done + " of " + rows.length + " steps ticked",
      "Rules checked 11 December 2026 against WHO, Saudi MoH and national sources.",
      "");
    rows.forEach(function (r) {
      lines.push((ticks[r.cert] ? "[x] " : "[ ] ") + r.cert + " — " + TAG[r.status][0]);
      lines.push("    " + r.detail);
    });
    lines.push("", "Saved on this device only — nothing is sent anywhere.",
      "Information, not medical or legal advice — your airline and the destination's health authority have the final word.");
    return lines.join("\n");
  }

  function emptyWallet() { return { travellers: [] }; }

  function sanitizeTraveller(t) {
    if (!t || !t.origin || !t.dest || !t.trip) return null;
    var okO = ORIGINS.some(function (x) { return x[0] === t.origin; });
    var okD = DESTS.some(function (x) { return x[0] === t.dest; });
    var okT = TRIPS.some(function (x) { return x[0] === t.trip; });
    if (!okO || !okD || !okT) return null;
    var out = { id: String(t.id || ""), name: String(t.name || "Traveller").slice(0, 60),
             origin: t.origin, dest: t.dest, trip: t.trip,
             ticks: (t.ticks && typeof t.ticks === "object") ? t.ticks : {} };
    if (t.transit && TRANSIT_COUNTRIES.some(function (x) { return x[0] === t.transit; })) out.transit = t.transit;
    if (t.thours === "short" || t.thours === "long") out.thours = t.thours;
    return out;
  }

  function sanitizeWallet(w) {
    var out = emptyWallet();
    if (!w || !Array.isArray(w.travellers)) return out;
    w.travellers.forEach(function (t, i) {
      var s = sanitizeTraveller(t);
      if (s) { if (!s.id) s.id = "t" + (i + 1); out.travellers.push(s); }
    });
    return out;
  }

  /* Add a traveller, or update the route of the traveller with the same name
     (case-insensitive). Ticks survive only when the route is unchanged. */
  function upsertTraveller(wallet, name, origin, dest, trip, transit, thours) {
    var w = sanitizeWallet(wallet);
    var clean = String(name || "").trim().slice(0, 60);
    if (!clean) clean = "Traveller " + (w.travellers.length + 1);
    var nTransit = (transit && TRANSIT_COUNTRIES.some(function (x) { return x[0] === transit; })) ? transit : null;
    var nThours = (thours === "short" || thours === "long") ? thours : null;
    if (!nTransit) nThours = null;
    var found = null;
    w.travellers.forEach(function (t) { if (t.name.toLowerCase() === clean.toLowerCase()) found = t; });
    if (found) {
      var same = found.origin === origin && found.dest === dest && found.trip === trip &&
        (found.transit || null) === nTransit && (found.thours || null) === nThours;
      found.origin = origin; found.dest = dest; found.trip = trip;
      if (nTransit) { found.transit = nTransit; found.thours = nThours; }
      else { delete found.transit; delete found.thours; }
      if (!same) found.ticks = {};
      return { wallet: w, traveller: found };
    }
    var trav = { id: "t" + Date.now().toString(36) + "-" + w.travellers.length,
                 name: clean, origin: origin, dest: dest, trip: trip, ticks: {} };
    if (nTransit) { trav.transit = nTransit; trav.thours = nThours; }
    w.travellers.push(trav);
    return { wallet: w, traveller: trav };
  }

  function setTravellerTick(wallet, id, cert, on) {
    var w = sanitizeWallet(wallet);
    w.travellers.forEach(function (t) {
      if (t.id === id) { if (on) { t.ticks[cert] = true; } else { delete t.ticks[cert]; } }
    });
    return w;
  }

  function removeTraveller(wallet, id) {
    var w = sanitizeWallet(wallet);
    w.travellers = w.travellers.filter(function (t) { return t.id !== id; });
    return w;
  }

  var api = { ORIGINS: ORIGINS, DESTS: DESTS, TRIPS: TRIPS, TRANSIT_COUNTRIES: TRANSIT_COUNTRIES,
    TRANSIT_ANY_DURATION: TRANSIT_ANY_DURATION, doseWindow: doseWindow, planTimeline: planTimeline, buildPlanText: buildPlanText, PLAN_STATUS: PLAN_STATUS, check: check, label: label,
    buildChecklist: buildChecklist, DEFAULT_TRIP: DEFAULT_TRIP,
    verdictClass: verdictClass, verdictLabel: verdictLabel, matrixCells: matrixCells,
    totalCombos: totalCombos, buildWalletChecklist: buildWalletChecklist,
    emptyWallet: emptyWallet, sanitizeWallet: sanitizeWallet,
    upsertTraveller: upsertTraveller, setTravellerTick: setTravellerTick,
    removeTraveller: removeTraveller };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  if (typeof window !== "undefined") { window.CertRoute = api; }

  function currentTransit() {
    var trEl = document.getElementById("cr-transit");
    if (!trEl || !trEl.value) return undefined;
    var hEl = document.getElementById("cr-thours");
    return { country: trEl.value, hours: hEl ? hEl.value : undefined };
  }

  function render() {
    var o = document.getElementById("cr-origin").value;
    var d = document.getElementById("cr-dest").value;
    var t = document.getElementById("cr-trip").value;
    var out = document.getElementById("cr-result");
    var rows = check(o, d, t, currentTransit()).map(function (r) {
      var L = TAG[r.status];
      return '<div class="verdict ' + L[1] + '"><span class="v-tag">' + L[0] + '</span><h3>' + r.cert + "</h3><p>" + r.detail + "</p></div>";
    }).join("");
    out.innerHTML = rows + '<p class="small">Checked 11 December 2026 against WHO, Saudi MoH and national sources. Information, not medical or legal advice — your airline and the destination’s health authority have the final word.</p>';
  }

  /* --- Certificate wallet: multiple travellers, each with their own route +
     tick-off checklist, this device only (localStorage). The Wave 4 single
     "My route" save (certroute-myroute-v1) migrates in as the first traveller. --- */
  var LS_KEY = "certroute-myroute-v1";
  var LS_WALLET = "certroute-wallet-v2";
  var SPONSORED_URL = "https://araplhn.org/4/a59e08d38a721b832cd599c4eac21231";
  function loadWallet() {
    try {
      var raw = localStorage.getItem(LS_WALLET);
      if (raw) return sanitizeWallet(JSON.parse(raw));
      var legacy = JSON.parse(localStorage.getItem(LS_KEY));
      if (legacy && legacy.origin && legacy.dest && legacy.trip) {
        var w = emptyWallet();
        var s = sanitizeTraveller({ id: "t1", name: "Traveller 1", origin: legacy.origin,
          dest: legacy.dest, trip: legacy.trip, ticks: legacy.ticks || {} });
        if (s) { w.travellers.push(s); storeWallet(w); return w; }
      }
    } catch (e) {}
    return emptyWallet();
  }
  function storeWallet(w) {
    try { localStorage.setItem(LS_WALLET, JSON.stringify(w)); } catch (e) {}
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function renderMyRoute() {
    var box = document.getElementById("cr-myroute");
    if (!box) return;
    var wallet = loadWallet();
    if (!wallet.travellers.length) {
      box.innerHTML = '<div class="myroute"><h3>Certificate wallet</h3>' +
        '<p class="small">No travellers saved yet. Pick a route above, type that traveller’s name and press “Save this route” — each traveller gets their own tick-off checklist here, and a family or group can keep every traveller in one wallet. Saved on this device only: no account, nothing uploaded. Honest limit: your airline and the destination’s health authority have the final word.</p></div>';
      return;
    }
    box.innerHTML = wallet.travellers.map(function (trav) {
      var rows = check(trav.origin, trav.dest, trav.trip, transitArg(trav));
      var done = rows.filter(function (r) { return !!trav.ticks[r.cert]; }).length;
      var pct = rows.length ? Math.round((done / rows.length) * 100) : 0;
      var steps = rows.map(function (r, i) {
        var L = TAG[r.status];
        return '<div class="mr-step verdict ' + L[1] + '"><label class="mr-check">' +
          '<input type="checkbox" class="mr-tick" data-tid="' + esc(trav.id) + '" data-idx="' + i + '"' + (trav.ticks[r.cert] ? " checked" : "") + '> ' +
          '<span><span class="v-tag">' + L[0] + '</span> <strong>' + r.cert + '</strong></span></label>' +
          '<p>' + r.detail + '</p></div>';
      }).join("");
      return '<div class="myroute wal-card" data-tid="' + esc(trav.id) + '"><h3>' + esc(trav.name) + ': ' +
        label(ORIGINS, trav.origin) + ' → ' + label(DESTS, trav.dest) + ' — ' + label(TRIPS, trav.trip) + '</h3>' +
        '<p class="small">Saved on this device only. ' + done + ' of ' + rows.length + ' steps ticked.</p>' +
        '<div class="mr-progress" role="progressbar" aria-valuenow="' + pct + '" aria-valuemin="0" aria-valuemax="100"><div style="width:' + pct + '%"></div></div>' +
        steps +
        '<p class="mr-actions"><button type="button" class="btn wal-download" data-tid="' + esc(trav.id) + '">Download ' + esc(trav.name) + '’s checklist (.txt)</button> ' +
        '<button type="button" class="btn btn-ghost wal-remove" data-tid="' + esc(trav.id) + '">Remove traveller</button></p>' +
        '<p class="small">The download is free; the first download in a visit may open a sponsored page in a new tab. Information, not medical or legal advice — your airline and the destination’s health authority have the final word.</p></div>';
    }).join("");

    box.querySelectorAll(".mr-tick").forEach(function (cb) {
      cb.addEventListener("change", function () {
        var w = loadWallet();
        var trav = null;
        w.travellers.forEach(function (t) { if (t.id === cb.getAttribute("data-tid")) trav = t; });
        if (!trav) return;
        var idx = Number(cb.getAttribute("data-idx"));
        var r = check(trav.origin, trav.dest, trav.trip, transitArg(trav))[idx];
        if (!r) return;
        storeWallet(setTravellerTick(w, trav.id, r.cert, cb.checked));
        renderMyRoute();
        /* The re-render rebuilds the wallet DOM — restore focus to the same
           tick so keyboard and screen-reader users do not lose their place. */
        var again = document.querySelector('.mr-tick[data-tid="' + trav.id + '"][data-idx="' + idx + '"]');
        if (again) again.focus();
      });
    });
    box.querySelectorAll(".wal-download").forEach(function (dl) {
      dl.addEventListener("click", function () {
        var w = loadWallet();
        var trav = null;
        w.travellers.forEach(function (t) { if (t.id === dl.getAttribute("data-tid")) trav = t; });
        if (!trav) return;
        var blob = new Blob([buildWalletChecklist(trav)], { type: "text/plain" });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "certroute-" + trav.name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") + "-checklist.txt";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
        try {
          if (!sessionStorage.getItem("cr-sponsor")) {
            sessionStorage.setItem("cr-sponsor", "1");
            window.open(SPONSORED_URL, "_blank", "noopener");
          }
        } catch (e) {}
      });
    });
    box.querySelectorAll(".wal-remove").forEach(function (btn) {
      btn.addEventListener("click", function () {
        storeWallet(removeTraveller(loadWallet(), btn.getAttribute("data-tid")));
        renderMyRoute();
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var so = document.getElementById("cr-origin"), sd = document.getElementById("cr-dest"), st = document.getElementById("cr-trip");
    if (!so) return;
    var stransit = document.getElementById("cr-transit"), sthours = document.getElementById("cr-thours");
    function fill(sel, list) { list.forEach(function (x) { var o = document.createElement("option"); o.value = x[0]; o.textContent = x[1]; sel.appendChild(o); }); }
    fill(so, ORIGINS); fill(sd, DESTS); fill(st, TRIPS);
    if (stransit) {
      var emptyOpt = document.createElement("option");
      emptyOpt.value = ""; emptyOpt.textContent = "No transit / direct";
      stransit.appendChild(emptyOpt);
      fill(stransit, TRANSIT_COUNTRIES);
    }
    if (sthours && !sthours.options.length) {
      fill(sthours, [["short", "Under 12 hours"], ["long", "Over 12 hours"]]);
    }
    /* Matrix cells link here pre-filled: /?origin=…&dest=…&trip=… — the
       verdict below is recomputed by check() via render(), never carried in. */
    try {
      var params = new URLSearchParams(window.location.search);
      function applyParam(sel, list, value) {
        if (!value) return;
        for (var i = 0; i < list.length; i++) { if (list[i][0] === value) { sel.value = value; return; } }
      }
      applyParam(so, ORIGINS, params.get("origin"));
      applyParam(sd, DESTS, params.get("dest"));
      applyParam(st, TRIPS, params.get("trip"));
      if (stransit) applyParam(stransit, TRANSIT_COUNTRIES, params.get("transit"));
      if (sthours) applyParam(sthours, [["short", "Under 12 hours"], ["long", "Over 12 hours"]], params.get("thours"));
    } catch (e) {}
    [so, sd, st].concat([stransit, sthours].filter(Boolean)).forEach(function (s) { s.addEventListener("change", render); });
    render();
    renderMyRoute();
    var saveBtn = document.getElementById("cr-save");
    if (saveBtn) saveBtn.addEventListener("click", function () {
      var nameEl = document.getElementById("cr-name");
      var trVal = stransit && stransit.value ? stransit.value : null;
      var res = upsertTraveller(loadWallet(), nameEl ? nameEl.value : "", so.value, sd.value, st.value,
        trVal, trVal && sthours ? sthours.value : null);
      storeWallet(res.wallet);
      renderMyRoute();
      var note = document.getElementById("cr-save-note");
      if (note) note.textContent = "Saved for " + res.traveller.name + " in the wallet below — on this device only.";
      var mr = document.getElementById("cr-myroute");
      if (mr) mr.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
})();
