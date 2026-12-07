/* CertRoute — which vaccine certificates does your route need?
   Pure logic exported for headless tests; DOM wiring in the browser only.
   Rules from WHO/IHR sources, Saudi MoH pilgrim health requirements,
   Pakistan NIMS/NADRA notices and destination health ministries,
   checked 5 December 2026; Saudi polio/meningococcal detail from the Saudi MoH Umrah 1447H (2026) document and the WHO 46th Polio IHR statement of 13 November 2026. */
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
  var YF_RISK = { nigeria: 1, kenya: 1, ethiopia: 1, ghana: 1 };
  /* Polio-affected origins: endemic (PK, AF) + circulating vaccine-derived (NG). */
  var POLIO_AFFECTED = { pakistan: 1, afghanistan: 1, nigeria: 1, ethiopia: 1, mozambique: 1, "dr-congo": 1, guinea: 1 };
  var POLIO_ENDEMIC = { pakistan: 1, afghanistan: 1 };
  /* Destinations requiring a YF certificate from risk-country arrivals. */
  var YF_FROM_RISK = { kenya: 1, tanzania: 1, rwanda: 1, zambia: 1, zimbabwe: 1, botswana: 1,
                       namibia: 1, "south-africa": 1, "saudi-arabia": 1, india: 1, pakistan: 1, ethiopia: 1 };
  /* Destinations requiring a YF certificate from ALL arrivals (WHO country list). */
  var YF_ALL = { nigeria: 1, ghana: 1 };
  /* Saudi Umrah 1447H (2026) polio tables: Table 2 = at least one bOPV or IPV dose;
     Table 3 = at least one IPV dose (type-2 OPV certificate accepted if IPV unavailable). */
  var SAUDI_POLIO_BOPV = { pakistan: 1, afghanistan: 1, mozambique: 1, "dr-congo": 1, guinea: 1 };
  var SAUDI_POLIO_IPV = { nigeria: 1, kenya: 1, ethiopia: 1 };
  /* Uganda removed from YF_FROM_RISK: requirement dropped 2 Oct 2026. */

  function check(origin, dest, trip) {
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
      out.push({ cert: "COVID-19 proof (Umrah — listed groups only)", status: "recommended",
        detail: "Under the Saudi MoH Umrah 1447H (2026) requirements, proof of COVID-19 vaccination or immunity is REQUIRED only if you are in a listed group: over 65, pregnant, or living with a listed chronic condition (including chronic heart, respiratory or kidney disease, hereditary blood disorders, immunodeficiency, cancer or chronic neurological disease). Accepted proof: one dose of an updated 2025-2026 vaccine, a completed primary series from 2021-2024, or laboratory-confirmed recovery during 2025. Pilgrims outside those groups are not asked for it." });
      out.push({ cert: "Seasonal influenza", status: "recommended",
        detail: "Saudi health authorities recommend influenza vaccination for pilgrims, especially the elderly and chronically ill. It is a recommendation, not an entry condition." });
    }

    /* --- Polio --- */
    if (origin === "pakistan") {
      out.push({ cert: "Polio (Pakistan exit rule)", status: "required",
        detail: "Pakistan requires a polio dose given 4 weeks to 12 months before departure, recorded on the NADRA-integrated certificate (fee Rs 100 via NIMS). Enforcement at Pakistani airports began 14 September 2026 — carry the printed certificate, not just the app screen." });
    } else if (origin === "afghanistan") {
      out.push({ cert: "Polio (Afghanistan exit rule)", status: "required",
        detail: "Afghanistan is polio-endemic: travellers are required to show a polio dose given 4 weeks to 12 months before departure under the WHO temporary recommendations, and vaccination is offered at border points." });
    }
    if (dest === "saudi-arabia" && SAUDI_POLIO_BOPV[origin]) {
      out.push({ cert: "Polio (Saudi arrival rule)", status: "required",
        detail: "Saudi Arabia's Umrah 1447H (2026) requirements list your origin in its polio Table 2: at least one dose of bOPV or IPV before travel, whatever your age or previous vaccination status. The document recommends the IPV dose be within the previous 12 months (OPV within the previous 6 months) and at least 4 weeks before arrival." });
    } else if (dest === "saudi-arabia" && SAUDI_POLIO_IPV[origin]) {
      out.push({ cert: "Polio (Saudi arrival rule — IPV)", status: "required",
        detail: "Saudi Arabia's Umrah 1447H (2026) requirements list your origin in its polio Table 3: at least one dose of IPV before travel, whatever your age or previous vaccination status. If IPV is not available, a certificate for at least one dose of a type-2-containing OPV (including novel OPV2) is accepted." });
    } else if (polioAff && dest !== "saudi-arabia") {
      out.push({ cert: "Polio (destination check)", status: "recommended",
        detail: "Under WHO temporary recommendations, destination states are advised to require proof of polio vaccination from travellers from polio-affected countries, and some check at arrival. Carry your certificate even where this checker does not mark it required." });
    }
    if ((dest === "pakistan" || dest === "afghanistan") && !POLIO_ENDEMIC[origin]) {
      var longStay = (trip === "work-long-stay" || trip === "student-long-stay" || trip === "work");
      out.push({ cert: "Polio (long-stay exit)", status: longStay ? "required" : "recommended",
        detail: "Under the WHO temporary recommendations (extended again on 13 November 2026 after the 46th Polio IHR Emergency Committee), residents and long-term visitors — anyone staying more than 4 weeks in Pakistan or Afghanistan — should receive a polio dose 4 weeks to 12 months before they LEAVE, recorded on an ICVP. Note it on arrival, not at the departure gate." });
    }
    if (dest === "afghanistan") {
      out.push({ cert: "Polio (Afghanistan entry)", status: "recommended",
        detail: "Afghanistan is polio-endemic; vaccination is checked and offered at border crossing points. Arrive vaccinated, with your certificate." });
    }

    /* --- Transit --- */
    if (trip === "transit-long") {
      out.push({ cert: "Transit warning", status: "recommended",
        detail: "A transit over 12 hours in a yellow-fever-risk country can make you an “arrival from a risk country” at your final destination — its yellow fever rule then applies to you even if your origin is safe. If your transit airport is in a risk country, carry a certificate." });
    }

    if (!out.length) {
      out.push({ cert: "No certificates", status: "none",
        detail: "No vaccine certificate is required for this route on the rules checked 5 December 2026. Routine vaccinations are still a health decision worth a doctor’s visit before any long trip." });
    }
    return out;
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
    var rows = check(saved.origin, saved.dest, saved.trip);
    var ticks = saved.ticks || {};
    var done = rows.filter(function (r) { return !!ticks[r.cert]; }).length;
    var lines = ["CertRoute — My route checklist",
      "Route: " + label(ORIGINS, saved.origin) + " to " + label(DESTS, saved.dest) + " — " + label(TRIPS, saved.trip),
      "Progress: " + done + " of " + rows.length + " steps ticked",
      "Rules checked 5 December 2026 against WHO, Saudi MoH and national sources.",
      ""];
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
    var rows = check(trav.origin, trav.dest, trav.trip);
    var ticks = trav.ticks || {};
    var done = rows.filter(function (r) { return !!ticks[r.cert]; }).length;
    var lines = ["CertRoute — Certificate wallet checklist",
      "Traveller: " + (trav.name || "Traveller"),
      "Route: " + label(ORIGINS, trav.origin) + " to " + label(DESTS, trav.dest) + " — " + label(TRIPS, trav.trip),
      "Progress: " + done + " of " + rows.length + " steps ticked",
      "Rules checked 5 December 2026 against WHO, Saudi MoH and national sources.",
      ""];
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
    return { id: String(t.id || ""), name: String(t.name || "Traveller").slice(0, 60),
             origin: t.origin, dest: t.dest, trip: t.trip,
             ticks: (t.ticks && typeof t.ticks === "object") ? t.ticks : {} };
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
  function upsertTraveller(wallet, name, origin, dest, trip) {
    var w = sanitizeWallet(wallet);
    var clean = String(name || "").trim().slice(0, 60);
    if (!clean) clean = "Traveller " + (w.travellers.length + 1);
    var found = null;
    w.travellers.forEach(function (t) { if (t.name.toLowerCase() === clean.toLowerCase()) found = t; });
    if (found) {
      var same = found.origin === origin && found.dest === dest && found.trip === trip;
      found.origin = origin; found.dest = dest; found.trip = trip;
      if (!same) found.ticks = {};
      return { wallet: w, traveller: found };
    }
    var trav = { id: "t" + Date.now().toString(36) + "-" + w.travellers.length,
                 name: clean, origin: origin, dest: dest, trip: trip, ticks: {} };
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

  var api = { ORIGINS: ORIGINS, DESTS: DESTS, TRIPS: TRIPS, check: check, label: label,
    buildChecklist: buildChecklist, DEFAULT_TRIP: DEFAULT_TRIP,
    verdictClass: verdictClass, verdictLabel: verdictLabel, matrixCells: matrixCells,
    totalCombos: totalCombos, buildWalletChecklist: buildWalletChecklist,
    emptyWallet: emptyWallet, sanitizeWallet: sanitizeWallet,
    upsertTraveller: upsertTraveller, setTravellerTick: setTravellerTick,
    removeTraveller: removeTraveller };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  if (typeof window !== "undefined") { window.CertRoute = api; }

  function render() {
    var o = document.getElementById("cr-origin").value;
    var d = document.getElementById("cr-dest").value;
    var t = document.getElementById("cr-trip").value;
    var out = document.getElementById("cr-result");
    var rows = check(o, d, t).map(function (r) {
      var L = TAG[r.status];
      return '<div class="verdict ' + L[1] + '"><span class="v-tag">' + L[0] + '</span><h3>' + r.cert + "</h3><p>" + r.detail + "</p></div>";
    }).join("");
    out.innerHTML = rows + '<p class="small">Checked 5 December 2026 against WHO, Saudi MoH and national sources. Information, not medical or legal advice — your airline and the destination’s health authority have the final word.</p>';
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
      var rows = check(trav.origin, trav.dest, trav.trip);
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
        var r = check(trav.origin, trav.dest, trav.trip)[Number(cb.getAttribute("data-idx"))];
        if (!r) return;
        storeWallet(setTravellerTick(w, trav.id, r.cert, cb.checked));
        renderMyRoute();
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
    function fill(sel, list) { list.forEach(function (x) { var o = document.createElement("option"); o.value = x[0]; o.textContent = x[1]; sel.appendChild(o); }); }
    fill(so, ORIGINS); fill(sd, DESTS); fill(st, TRIPS);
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
    } catch (e) {}
    [so, sd, st].forEach(function (s) { s.addEventListener("change", render); });
    render();
    renderMyRoute();
    var saveBtn = document.getElementById("cr-save");
    if (saveBtn) saveBtn.addEventListener("click", function () {
      var nameEl = document.getElementById("cr-name");
      var res = upsertTraveller(loadWallet(), nameEl ? nameEl.value : "", so.value, sd.value, st.value);
      storeWallet(res.wallet);
      renderMyRoute();
      var note = document.getElementById("cr-save-note");
      if (note) note.textContent = "Saved for " + res.traveller.name + " in the wallet below — on this device only.";
      var mr = document.getElementById("cr-myroute");
      if (mr) mr.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
})();
