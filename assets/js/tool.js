/* CertRoute — which vaccine certificates does your route need?
   Pure logic exported for headless tests; DOM wiring in the browser only.
   Rules from WHO/IHR sources, Saudi MoH pilgrim health requirements,
   Pakistan NIMS/NADRA notices and destination health ministries,
   checked 5 Dec 2026. */
(function () {
  "use strict";

  var ORIGINS = [
    ["pakistan", "Pakistan"],
    ["afghanistan", "Afghanistan"],
    ["nigeria", "Nigeria"],
    ["kenya", "Kenya"],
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
    ["united-kingdom", "United Kingdom"],
    ["united-states", "United States"]
  ];

  var TRIPS = [
    ["tourism", "Tourism / visit"],
    ["umrah-hajj", "Umrah or Hajj (Saudi Arabia)"],
    ["work", "Work / residence"],
    ["transit-short", "Transit — under 12 hours"],
    ["transit-long", "Transit — over 12 hours"]
  ];

  /* Yellow-fever-risk origins in this list (WHO risk classification). */
  var YF_RISK = { nigeria: 1, kenya: 1 };
  /* Polio-affected origins: endemic (PK, AF) + circulating vaccine-derived (NG). */
  var POLIO_AFFECTED = { pakistan: 1, afghanistan: 1, nigeria: 1 };
  var POLIO_ENDEMIC = { pakistan: 1, afghanistan: 1 };
  /* Destinations requiring a YF certificate from risk-country arrivals. */
  var YF_FROM_RISK = { kenya: 1, tanzania: 1, rwanda: 1, zambia: 1, zimbabwe: 1, botswana: 1,
                       namibia: 1, "south-africa": 1, "saudi-arabia": 1, india: 1, pakistan: 1 };
  /* Uganda removed from YF_FROM_RISK: requirement dropped 2 Oct 2026. */

  function check(origin, dest, trip) {
    var out = [];
    var yfRisk = !!YF_RISK[origin];
    var polioAff = !!POLIO_AFFECTED[origin];

    /* --- Yellow fever --- */
    if (dest === "nigeria") {
      out.push({ cert: "Yellow fever (ICVP)", status: "required",
        detail: "Nigeria requires a yellow fever certificate from all arriving travellers (age 9 months and over). Valid for life, starting 10 days after vaccination." });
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
        detail: "Required for Umrah and Hajj pilgrims aged 1 year and over, at least 10 days before arrival. A conjugate vaccine certificate is valid 5 years; polysaccharide 3 years; if the certificate does not state the type, it is treated as 3 years." });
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
    if (dest === "saudi-arabia" && polioAff) {
      out.push({ cert: "Polio (Saudi arrival rule)", status: "required",
        detail: "Saudi Arabia requires proof of polio vaccination from travellers from polio-affected states: at least one dose — IPV within the last 12 months or OPV within the last 6 months — given at least 4 weeks before arrival." });
    } else if (polioAff && dest !== "saudi-arabia") {
      out.push({ cert: "Polio (destination check)", status: "recommended",
        detail: "Under WHO temporary recommendations, destination states are advised to require proof of polio vaccination from travellers from polio-affected countries, and some check at arrival. Carry your certificate even where this checker does not mark it required." });
    }
    if (dest === "pakistan" && !POLIO_ENDEMIC[origin]) {
      out.push({ cert: "Polio (long-stay exit)", status: "recommended",
        detail: "Visitors who stay in Pakistan more than 4 weeks need a polio dose 4 weeks to 12 months before they LEAVE Pakistan. Note it on arrival, not at the departure gate." });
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

  var api = { ORIGINS: ORIGINS, DESTS: DESTS, TRIPS: TRIPS, check: check };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }

  var TAG = { required: ["Required", "v-banned"], recommended: ["Recommended / carry it", "v-declare"], none: ["Not required", "v-allowed"] };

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

  document.addEventListener("DOMContentLoaded", function () {
    var so = document.getElementById("cr-origin"), sd = document.getElementById("cr-dest"), st = document.getElementById("cr-trip");
    if (!so) return;
    function fill(sel, list) { list.forEach(function (x) { var o = document.createElement("option"); o.value = x[0]; o.textContent = x[1]; sel.appendChild(o); }); }
    fill(so, ORIGINS); fill(sd, DESTS); fill(st, TRIPS);
    [so, sd, st].forEach(function (s) { s.addEventListener("change", render); });
    render();
  });
})();
