/* CertRoute — Beyond Winners Wave C tests (matrix browse + certificate wallet).
   Run: NODE_PATH=<dir-with-jsdom>/node_modules node tests/test_wave_c.js
   Pins: (1) matrix cells are check()'s own output, deep-equal, for sampled
   pairs; (2) full-grid cell count == origins × destinations from the data;
   (3) printed combo count is computed (16 × 19 × 7 = 2,128 asserted from the
   data, not typed); (4) a 2-traveller wallet keeps checklists independent;
   (5) per-traveller .txt contains check()'s verbatim lines; (6) pre-existing
   rule facts are unchanged. */
"use strict";
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..");
const api = require(path.join(ROOT, "assets/js/tool.js"));
const { check, ORIGINS, DESTS, TRIPS } = api;

let passed = 0;
function ok(name, fn) { fn(); passed++; console.log("  ok -", name); }

/* ---------- data-computed counts ---------- */
ok("combo count computed from data == 2128", () => {
  assert.strictEqual(ORIGINS.length, 16);
  assert.strictEqual(DESTS.length, 19);
  assert.strictEqual(TRIPS.length, 7);
  assert.strictEqual(api.totalCombos(), ORIGINS.length * DESTS.length * TRIPS.length);
  assert.strictEqual(api.totalCombos(), 2128);
});
ok("full-grid cell count == origins x destinations", () => {
  const cells = api.matrixCells(api.DEFAULT_TRIP);
  assert.strictEqual(cells.length, ORIGINS.length * DESTS.length);
  assert.strictEqual(cells.length, 304);
  const keys = new Set(cells.map(c => c.origin + ">" + c.dest));
  assert.strictEqual(keys.size, cells.length, "every pair exactly once");
});
ok("default trip is the first trip type in the data", () => {
  assert.strictEqual(api.DEFAULT_TRIP, TRIPS[0][0]);
});

/* ---------- matrix cells deep-equal check() ---------- */
const SAMPLES = [
  ["pakistan", "saudi-arabia"], ["kenya", "india"], ["united-states", "uganda"],
  ["nigeria", "ghana"], ["pakistan", "uae"], ["ethiopia", "south-africa"],
  ["united-kingdom", "united-states"], ["afghanistan", "pakistan"],
  ["india", "brazil"], ["ghana", "kenya"]
];
for (const trip of [api.DEFAULT_TRIP, "umrah-hajj", "transit-long", "work-long-stay"]) {
  ok("matrix cells deep-equal check() for sampled pairs, trip=" + trip, () => {
    const cells = api.matrixCells(trip);
    for (const [o, d] of SAMPLES) {
      const cell = cells.find(c => c.origin === o && c.dest === d);
      assert.ok(cell, o + ">" + d);
      assert.deepStrictEqual(cell.rows, check(o, d, trip), o + ">" + d + " rows");
      assert.strictEqual(cell.status, api.verdictClass(check(o, d, trip)));
      assert.strictEqual(cell.trip, trip);
    }
  });
}
ok("every one of the 304 cells matches check() (default trip, full sweep)", () => {
  for (const c of api.matrixCells(api.DEFAULT_TRIP)) {
    assert.deepStrictEqual(c.rows, check(c.origin, c.dest, c.trip));
  }
});

/* ---------- pre-existing rule facts unchanged ---------- */
ok("fact pins: Pakistan exit polio / Uganda YF dropped / Ghana YF for all", () => {
  const pk = check("pakistan", "uae", "work");
  assert.ok(pk.some(r => r.cert.includes("Polio (Pakistan exit rule)") && r.status === "required"));
  const ug = check("united-states", "uganda", "tourism");
  assert.ok(ug.some(r => r.cert === "Yellow fever" && r.status === "none" && r.detail.includes("2 October 2026")));
  const gh = check("united-states", "ghana", "tourism");
  assert.ok(gh.some(r => r.cert === "Yellow fever (ICVP)" && r.status === "required"));
  const um = check("pakistan", "saudi-arabia", "umrah-hajj");
  assert.ok(um.some(r => r.cert === "Meningococcal ACYW" && r.status === "required"));
});

/* ---------- wallet: pure logic ---------- */
function twoTravellers() {
  let w = api.emptyWallet();
  w = api.upsertTraveller(w, "Amina", "pakistan", "saudi-arabia", "umrah-hajj").wallet;
  w = api.upsertTraveller(w, "Bilal", "kenya", "india", "tourism").wallet;
  return w;
}
ok("wallet holds 2 travellers with their own routes", () => {
  const w = twoTravellers();
  assert.strictEqual(w.travellers.length, 2);
  assert.strictEqual(w.travellers[0].name, "Amina");
  assert.strictEqual(w.travellers[1].origin, "kenya");
});
ok("wallet checklists are independent (tick one traveller, other untouched)", () => {
  let w = twoTravellers();
  const a = w.travellers[0], b = w.travellers[1];
  const certA = check(a.origin, a.dest, a.trip)[0].cert;
  w = api.setTravellerTick(w, a.id, certA, true);
  const a2 = w.travellers.find(t => t.id === a.id);
  const b2 = w.travellers.find(t => t.id === b.id);
  assert.strictEqual(a2.ticks[certA], true);
  assert.deepStrictEqual(b2.ticks, {});
  // and removing one traveller leaves the other intact
  const w3 = api.removeTraveller(w, a.id);
  assert.strictEqual(w3.travellers.length, 1);
  assert.strictEqual(w3.travellers[0].id, b.id);
});
ok("per-traveller .txt contains check()'s verbatim lines", () => {
  let w = twoTravellers();
  const a = w.travellers[0];
  const rowsA = check(a.origin, a.dest, a.trip);
  w = api.setTravellerTick(w, a.id, rowsA[0].cert, true);
  const travA = w.travellers.find(t => t.id === a.id);
  const txt = api.buildWalletChecklist(travA);
  assert.ok(txt.includes("Traveller: Amina"));
  rowsA.forEach((r, i) => {
    const tag = api.verdictLabel(r.status);
    assert.ok(txt.includes(r.cert + " — " + tag), "verbatim cert line: " + r.cert);
    assert.ok(txt.includes("    " + r.detail), "verbatim detail: " + r.cert);
    const marker = i === 0 ? "[x] " : "[ ] ";
    assert.ok(txt.includes(marker + r.cert), "tick marker for " + r.cert);
  });
  // the other traveller's .txt ticks nothing and uses their own route's rows
  const travB = w.travellers.find(t => t.id !== a.id);
  const txtB = api.buildWalletChecklist(travB);
  assert.ok(txtB.includes("Traveller: Bilal"));
  check(travB.origin, travB.dest, travB.trip).forEach(r => {
    assert.ok(txtB.includes("[ ] " + r.cert), "B unticked: " + r.cert);
    assert.ok(txtB.includes("    " + r.detail), "B verbatim detail: " + r.cert);
  });
});
ok("legacy single-route buildChecklist still verbatim", () => {
  const saved = { origin: "pakistan", dest: "uae", trip: "work", ticks: {} };
  const txt = api.buildChecklist(saved);
  check("pakistan", "uae", "work").forEach(r => assert.ok(txt.includes(r.detail)));
});

/* ---------- DOM suites (jsdom) ---------- */
async function domSuites() {
  let JSDOM;
  try { ({ JSDOM } = require("jsdom")); }
  catch (e) { console.log("  skip - jsdom not installed (DOM suites)"); return; }
  const toolSrc = fs.readFileSync(path.join(ROOT, "assets/js/tool.js"), "utf8");
  const matrixSrc = fs.readFileSync(path.join(ROOT, "assets/js/matrix.js"), "utf8");

  function loadPage(rel, url, scripts) {
    const html = fs.readFileSync(path.join(ROOT, rel), "utf8");
    const dom = new JSDOM(html, { url, runScripts: "dangerously", pretendToBeVisual: true });
    dom.window.HTMLElement.prototype.scrollIntoView = function () {}; /* jsdom has no layout */
    for (const src of scripts) {
      const s = dom.window.document.createElement("script");
      s.textContent = src;
      dom.window.document.body.appendChild(s);
    }
    dom.window.document.dispatchEvent(new dom.window.Event("DOMContentLoaded", { bubbles: true }));
    return dom;
  }

  // Matrix page: full grid, computed counts, cell verdicts, filters, links.
  {
    const dom = loadPage("matrix/index.html", "https://certroute.pages.dev/matrix/", [toolSrc, matrixSrc]);
    const doc = dom.window.document;
    const cells = doc.querySelectorAll("a.mx-cell");
    assert.strictEqual(cells.length, ORIGINS.length * DESTS.length, "grid cell count");
    passed++; console.log("  ok - matrix page renders origins x destinations cells");
    assert.strictEqual(doc.getElementById("mx-n-combos").textContent, "2128");
    assert.strictEqual(doc.getElementById("mx-n-pairs").textContent, "304");
    passed++; console.log("  ok - matrix page counts are computed from the data");
    const cell = doc.querySelector('a.mx-cell[data-origin="pakistan"][data-dest="saudi-arabia"]');
    assert.ok(cell);
    assert.strictEqual(cell.getAttribute("data-status"), api.verdictClass(check("pakistan", "saudi-arabia", api.DEFAULT_TRIP)));
    assert.strictEqual(cell.textContent, api.verdictLabel(cell.getAttribute("data-status")));
    assert.ok(cell.getAttribute("href").includes("origin=pakistan"));
    assert.ok(cell.getAttribute("href").includes("dest=saudi-arabia"));
    assert.ok(cell.getAttribute("href").includes("trip=" + api.DEFAULT_TRIP));
    passed++; console.log("  ok - matrix cell verdict + pre-fill link match check()");
    const vsel = doc.getElementById("mx-verdict");
    vsel.value = "required";
    vsel.dispatchEvent(new dom.window.Event("change", { bubbles: true }));
    const reqCells = doc.querySelectorAll("a.mx-cell");
    assert.ok(reqCells.length > 0 && reqCells.length < cells.length);
    reqCells.forEach(c => assert.strictEqual(c.getAttribute("data-status"), "required"));
    passed++; console.log("  ok - matrix verdict filter shows only matching cells");
    dom.window.close();
  }

  // Homepage: pre-fill from a matrix link + wallet with 2 travellers.
  {
    const dom = loadPage("index.html",
      "https://certroute.pages.dev/?origin=kenya&dest=india&trip=tourism#checker", [toolSrc]);
    const doc = dom.window.document;
    assert.strictEqual(doc.getElementById("cr-origin").value, "kenya");
    assert.strictEqual(doc.getElementById("cr-dest").value, "india");
    assert.ok(doc.getElementById("cr-result").textContent.includes(check("kenya", "india", "tourism")[0].detail),
      "landing verdict recomputed by check()");
    passed++; console.log("  ok - checker pre-fills from matrix link and recomputes verdict");

    const win = dom.window;
    function saveTraveller(name, o, d, t) {
      doc.getElementById("cr-origin").value = o;
      doc.getElementById("cr-dest").value = d;
      doc.getElementById("cr-trip").value = t;
      doc.getElementById("cr-name").value = name;
      doc.getElementById("cr-save").click();
    }
    saveTraveller("Amina", "pakistan", "saudi-arabia", "umrah-hajj");
    saveTraveller("Bilal", "kenya", "india", "tourism");
    let wallet = JSON.parse(win.localStorage.getItem("certroute-wallet-v2"));
    assert.strictEqual(wallet.travellers.length, 2);
    assert.strictEqual(doc.querySelectorAll(".wal-card").length, 2);
    passed++; console.log("  ok - wallet saves 2 travellers via the page UI");

    // Tick Amina's first step only; Bilal's checklist must not move.
    const aminaCard = doc.querySelectorAll(".wal-card")[0];
    const firstTick = aminaCard.querySelector(".mr-tick");
    firstTick.checked = true;
    firstTick.dispatchEvent(new win.Event("change", { bubbles: true }));
    wallet = JSON.parse(win.localStorage.getItem("certroute-wallet-v2"));
    const wa = wallet.travellers.find(t => t.name === "Amina");
    const wb = wallet.travellers.find(t => t.name === "Bilal");
    assert.strictEqual(Object.keys(wa.ticks).length, 1);
    assert.deepStrictEqual(wb.ticks, {});
    const cardsAfter = doc.querySelectorAll(".wal-card");
    assert.strictEqual(cardsAfter[0].querySelector(".mr-tick").checked, true);
    assert.ok([...cardsAfter[1].querySelectorAll(".mr-tick")].every(cb => !cb.checked));
    passed++; console.log("  ok - DOM wallet: ticking one traveller leaves the other untouched");

    // Per-traveller download: capture the Blob the handler builds.
    let captured = null, capturedName = null;
    win.URL.createObjectURL = blob => { captured = blob; return "blob:stub"; };
    win.URL.revokeObjectURL = () => {};
    win.open = () => null;
    const origClick = win.HTMLAnchorElement.prototype.click;
    win.HTMLAnchorElement.prototype.click = function () { capturedName = this.download; };
    doc.querySelectorAll(".wal-card")[0].querySelector(".wal-download").click();
    win.HTMLAnchorElement.prototype.click = origClick;
    assert.ok(captured, "download produced a file");
    assert.ok(capturedName.includes("amina"), "per-traveller filename: " + capturedName);
    const text = await captured.text();
    check("pakistan", "saudi-arabia", "umrah-hajj").forEach(r =>
      assert.ok(text.includes(r.detail), "download verbatim: " + r.cert));
    assert.ok(text.includes("Traveller: Amina"));
    passed++; console.log("  ok - DOM wallet: per-traveller .txt download is check()-verbatim");
    dom.window.close();
  }
}

/* ---------- Phase 2 rule-engine suites (appended) ---------- */
function yfRequired(rows) { return rows.filter(r => r.cert.includes("Yellow fever") && r.status === "required"); }
function addDays(iso, n) {
  const d = new Date(iso + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
ok("Phase 2: DR Congo -> India YF required (DRC now a risk origin)", () => {
  assert.ok(yfRequired(check("dr-congo", "india", "tourism")).length >= 1);
});
ok("Phase 2: Guinea -> Kenya YF required (Guinea now a risk origin)", () => {
  assert.ok(yfRequired(check("guinea", "kenya", "tourism")).length >= 1);
});
ok("Phase 2: Nigeria -> UAE YF required (UAE now requires from risk arrivals)", () => {
  assert.ok(yfRequired(check("nigeria", "uae", "tourism")).length >= 1);
});
ok("Phase 2: UK -> UAE has no required YF row", () => {
  assert.strictEqual(yfRequired(check("united-kingdom", "uae", "tourism")).length, 0);
});
ok("Phase 2: same-country route returns the single none row", () => {
  const rows = check("india", "india", "tourism");
  assert.strictEqual(rows.length, 1);
  assert.strictEqual(rows[0].cert, "Same-country route");
  assert.strictEqual(rows[0].status, "none");
});
ok("Phase 2: COVID-19 Umrah row status is required with the new cert name", () => {
  const rows = check("pakistan", "saudi-arabia", "umrah-hajj");
  const covid = rows.find(r => r.cert.includes("COVID-19"));
  assert.ok(covid);
  assert.strictEqual(covid.cert, "COVID-19 proof (Umrah — required for listed groups only)");
  assert.strictEqual(covid.status, "required");
});
ok("Phase 2: Saudi polio — non-Umrah trip recommended, Umrah required", () => {
  const t2tour = check("pakistan", "saudi-arabia", "tourism").find(r => r.cert === "Polio (Saudi arrival rule)");
  assert.ok(t2tour); assert.strictEqual(t2tour.status, "recommended");
  const t2um = check("pakistan", "saudi-arabia", "umrah-hajj").find(r => r.cert === "Polio (Saudi arrival rule)");
  assert.ok(t2um); assert.strictEqual(t2um.status, "required");
  const t3tour = check("nigeria", "saudi-arabia", "tourism").find(r => r.cert.includes("Polio (Saudi arrival rule"));
  assert.ok(t3tour); assert.strictEqual(t3tour.status, "recommended");
  const t3um = check("nigeria", "saudi-arabia", "umrah-hajj").find(r => r.cert.includes("Polio (Saudi arrival rule"));
  assert.ok(t3um); assert.strictEqual(t3um.status, "required");
});
ok("Phase 2: 'work' trip to Pakistan is no longer long-stay required", () => {
  const work = check("united-kingdom", "pakistan", "work").find(r => r.cert === "Polio (long-stay exit)");
  assert.ok(work); assert.strictEqual(work.status, "recommended");
  const longWork = check("united-kingdom", "pakistan", "work-long-stay").find(r => r.cert === "Polio (long-stay exit)");
  assert.ok(longWork); assert.strictEqual(longWork.status, "required");
  const longStudy = check("united-kingdom", "pakistan", "student-long-stay").find(r => r.cert === "Polio (long-stay exit)");
  assert.ok(longStudy); assert.strictEqual(longStudy.status, "required");
});
ok("Phase 2: transit UK -> India via Ethiopia (short) YF required — any-duration destination", () => {
  const rows = check("united-kingdom", "india", "tourism", { country: "ethiopia", hours: "short" });
  assert.ok(rows.some(r => r.cert === "Yellow fever (ICVP) — transit rule" && r.status === "required"));
});
ok("Phase 2: transit UK -> South Africa via Ethiopia (short) has no required YF row", () => {
  const rows = check("united-kingdom", "south-africa", "tourism", { country: "ethiopia", hours: "short" });
  assert.strictEqual(yfRequired(rows).length, 0);
});
ok("Phase 2: transit UK -> South Africa via Ethiopia (long) YF required", () => {
  const rows = check("united-kingdom", "south-africa", "tourism", { country: "ethiopia", hours: "long" });
  assert.ok(rows.some(r => r.cert === "Yellow fever (ICVP) — transit rule" && r.status === "required"));
});
ok("Phase 2: no double required YF row when the origin is already a risk country", () => {
  const rows = check("nigeria", "south-africa", "tourism", { country: "ethiopia", hours: "long" });
  assert.strictEqual(yfRequired(rows).length, 1);
});
ok("Phase 2: non-risk transit country adds nothing extra", () => {
  const withT = check("united-kingdom", "south-africa", "transit-long", { country: "uae", hours: "long" });
  assert.ok(!withT.some(r => r.cert === "Transit warning" || r.cert.includes("transit rule")));
  const noT = check("united-kingdom", "south-africa", "transit-long");
  assert.ok(noT.some(r => r.cert === "Transit warning"), "generic warning kept when no transit country given");
});
ok("Phase 2: TRANSIT_COUNTRIES is the deduped union, ORIGINS order first", () => {
  assert.ok(Array.isArray(api.TRANSIT_COUNTRIES));
  const codes = api.TRANSIT_COUNTRIES.map(x => x[0]);
  assert.strictEqual(new Set(codes).size, codes.length, "deduped");
  assert.deepStrictEqual(codes.slice(0, ORIGINS.length), ORIGINS.map(x => x[0]));
  for (const [code] of DESTS) assert.ok(codes.includes(code), "includes dest " + code);
  assert.ok(api.TRANSIT_COUNTRIES.find(x => x[0] === "ethiopia")[1] === "Ethiopia");
});
ok("Phase 2: wallet checklist includes the Transit line when set (and sanitize keeps it)", () => {
  let w = api.upsertTraveller(api.emptyWallet(), "Carol", "united-kingdom", "india", "tourism", "ethiopia", "short").wallet;
  const trav = w.travellers[0];
  assert.strictEqual(trav.transit, "ethiopia");
  assert.strictEqual(trav.thours, "short");
  const txt = api.buildWalletChecklist(trav);
  const lines = txt.split("\n");
  const routeIdx = lines.findIndex(l => l.startsWith("Route:"));
  assert.ok(routeIdx >= 0);
  assert.strictEqual(lines[routeIdx + 1], "Transit: Ethiopia (Under 12 hours)");
  assert.ok(txt.includes("Yellow fever (ICVP) — transit rule"), "checklist rows use the transit-aware check()");
  // sanitize round-trip preserves transit; a long transit reads Over
  const w2 = api.sanitizeWallet(JSON.parse(JSON.stringify(w)));
  assert.strictEqual(w2.travellers[0].transit, "ethiopia");
  let w3 = api.upsertTraveller(api.emptyWallet(), "Dan", "united-kingdom", "south-africa", "tourism", "ethiopia", "long").wallet;
  assert.ok(api.buildWalletChecklist(w3.travellers[0]).includes("Transit: Ethiopia (Over 12 hours)"));
  // changing only the transit counts as a route change (ticks reset)
  let w4 = api.upsertTraveller(w, "Carol", "united-kingdom", "india", "tourism", "ethiopia", "long").wallet;
  assert.strictEqual(w4.travellers[0].thours, "long");
  // invalid transit is dropped by sanitize
  assert.strictEqual(api.sanitizeWallet({ travellers: [{ id: "x", name: "Eve", origin: "india", dest: "kenya", trip: "tourism", transit: "atlantis", thours: "short" }] }).travellers[0].transit, undefined);
});
ok("Phase 2: doseWindow yellow fever — day 9 too-early, day 10 counts, never expires", () => {
  const dose = "2026-01-01";
  const early = api.doseWindow("yellow-fever", dose, addDays(dose, 9));
  assert.strictEqual(early.verdict, "too-early");
  assert.ok(early.text.includes(addDays(dose, 10)), "too-early text names the counts-from date");
  assert.strictEqual(api.doseWindow("yellow-fever", dose, addDays(dose, 10)).verdict, "counts");
  assert.strictEqual(api.doseWindow("yellow-fever", dose, addDays(dose, 5000)).verdict, "counts");
});
ok("Phase 2: doseWindow polio-exit — 27d too-early, 28d counts, 365d counts, 366d too-old", () => {
  const dose = "2026-01-01";
  assert.strictEqual(api.doseWindow("polio-exit", dose, addDays(dose, 27)).verdict, "too-early");
  assert.strictEqual(api.doseWindow("polio-exit", dose, addDays(dose, 28)).verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-exit", dose, addDays(dose, 365)).verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-exit", dose, addDays(dose, 366)).verdict, "too-old");
  assert.ok(api.doseWindow("polio-exit", dose, addDays(dose, 28)).text.includes("Polio exit window: a dose counts from 4 weeks to 12 months before departure."));
});
ok("Phase 2: doseWindow meningococcal — conjugate and polysaccharide windows", () => {
  const dose = "2026-01-01";
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 9), "conjugate").verdict, "too-early");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 10), "conjugate").verdict, "counts");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 1825), "conjugate").verdict, "counts");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 1826), "conjugate").verdict, "too-old");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 1095), "polysaccharide").verdict, "counts");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 1096), "polysaccharide").verdict, "too-old");
  assert.strictEqual(api.doseWindow("meningococcal", dose, addDays(dose, 1096), "unstated").verdict, "too-old");
});
ok("Phase 2: doseWindow polio-saudi — OPV 200d counts-note, IPV 200d counts", () => {
  const dose = "2026-01-01";
  const opv = api.doseWindow("polio-saudi", dose, addDays(dose, 200), "opv");
  assert.strictEqual(opv.verdict, "counts-note");
  assert.ok(opv.text.includes("the dose still counts"));
  assert.strictEqual(api.doseWindow("polio-saudi", dose, addDays(dose, 200), "ipv").verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-saudi", dose, addDays(dose, 100), "opv").verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-saudi", dose, addDays(dose, 10), "ipv").verdict, "counts-note");
});
ok("Phase 2: doseWindow invalid input returns null", () => {
  assert.strictEqual(api.doseWindow("yellow-fever", "not-a-date", "2026-01-01"), null);
  assert.strictEqual(api.doseWindow("yellow-fever", "2026-01-01", ""), null);
  assert.strictEqual(api.doseWindow("yellow-fever", "2026-02-30", "2026-03-01"), null);
  assert.strictEqual(api.doseWindow("bogus", "2026-01-01", "2026-02-01"), null);
  assert.strictEqual(api.doseWindow("polio-saudi", "2026-01-01", "2026-02-01", "bogus"), null);
});

domSuites().then(() => {
  console.log("\nWave C suites: " + passed + " checks passed");
}).catch(e => { console.error("FAIL:", e); process.exit(1); });
