/* CertRoute 11 Dec 2026 — timeline planner + own-result consistency.
   Run: node tests/test_11dec.js (no jsdom needed; pure logic only). */
"use strict";
const assert = require("assert");
const path = require("path");
const api = require(path.join(__dirname, "..", "assets/js/tool.js"));
let passed = 0;
function ok(name, fn) { fn(); passed++; console.log("  ok -", name); }

ok("planner windows for travel 2027-01-22, today 2026-12-11", () => {
  const rows = api.planTimeline("2027-01-22", "2026-12-11");
  const by = Object.fromEntries(rows.map(r => [r.key, r]));
  assert.strictEqual(by["yellow-fever"].latest, "2027-01-12");
  assert.strictEqual(by["yellow-fever"].earliest, null);
  assert.strictEqual(by["yellow-fever"].status, "window-open");
  assert.strictEqual(by["polio-exit"].earliest, "2026-01-22");
  assert.strictEqual(by["polio-exit"].latest, "2026-12-25");
  assert.strictEqual(by["polio-exit"].status, "window-open");
  assert.strictEqual(by["meningococcal-conjugate"].latest, "2027-01-12");
  assert.strictEqual(by["meningococcal-polysaccharide"].earliest, "2024-01-23");
});

ok("deadline-passed and opens-later statuses", () => {
  const late = api.planTimeline("2026-12-20", "2026-12-11");
  assert.strictEqual(late.find(r => r.key === "polio-exit").status, "deadline-passed");
  assert.strictEqual(late.find(r => r.key === "yellow-fever").status, "deadline-passed");
  const far = api.planTimeline("2028-06-01", "2026-12-11");
  assert.strictEqual(far.find(r => r.key === "polio-exit").status, "opens-later");
  assert.strictEqual(far.find(r => r.key === "yellow-fever").status, "window-open");
});

ok("planner agrees with doseWindow at window edges (own-result)", () => {
  const travel = "2027-03-01";
  const rows = api.planTimeline(travel, "2026-12-11");
  const by = Object.fromEntries(rows.map(r => [r.key, r]));
  // dose on latest/earliest planner dates must count in doseWindow
  assert.strictEqual(api.doseWindow("yellow-fever", by["yellow-fever"].latest, travel).verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-exit", by["polio-exit"].latest, travel).verdict, "counts");
  assert.strictEqual(api.doseWindow("polio-exit", by["polio-exit"].earliest, travel).verdict, "counts");
  assert.strictEqual(api.doseWindow("meningococcal", by["meningococcal-conjugate"].earliest, travel, "conjugate").verdict, "counts");
  assert.strictEqual(api.doseWindow("meningococcal", by["meningococcal-polysaccharide"].earliest, travel, "polysaccharide").verdict, "counts");
  // one day past latest polio date = too early
  assert.strictEqual(api.doseWindow("polio-exit", "2027-02-02", travel).verdict, "too-early");
});

ok("invalid input -> null; plan text carries rows verbatim", () => {
  assert.strictEqual(api.planTimeline("nope", "2026-12-11"), null);
  assert.strictEqual(api.planTimeline("2027-01-22", ""), null);
  const rows = api.planTimeline("2027-01-22", "2026-12-11").slice(0, 2);
  const txt = api.buildPlanText("2027-01-22", rows);
  rows.forEach(r => { assert.ok(txt.includes(r.cert)); assert.ok(txt.includes(r.latest)); });
  assert.ok(txt.includes("11 December 2026"));
});

ok("checked-date strings current; rule facts unchanged", () => {
  const w = api.upsertTraveller(api.emptyWallet(), "Amina", "pakistan", "saudi-arabia", "umrah-hajj").wallet;
  assert.ok(api.buildWalletChecklist(w.travellers[0]).includes("11 December 2026"));
  assert.ok(api.check("pakistan", "uae", "work").some(r => r.status === "required"));
  assert.strictEqual(api.totalCombos(), 2128);
});

console.log(passed + "/" + passed + " passed");
