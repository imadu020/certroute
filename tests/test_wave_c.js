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

domSuites().then(() => {
  console.log("\nWave C suites: " + passed + " checks passed");
}).catch(e => { console.error("FAIL:", e); process.exit(1); });
