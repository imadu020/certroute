/* CertRoute — full route matrix browse.
   Every cell is rendered from CertRoute.matrixCells(), whose rows are
   check()'s own output for that pair — nothing is hand-typed. Counts are
   computed from the ORIGINS / DESTS / TRIPS data at render time. Each cell
   links to the homepage checker pre-filled with that pair; the checker
   recomputes the verdict itself on landing. */
(function () {
  "use strict";
  var api = window.CertRoute;
  if (!api) return;

  function el(id) { return document.getElementById(id); }

  function fill(sel, list, allLabel) {
    if (!sel) return;
    if (allLabel) {
      var o = document.createElement("option");
      o.value = ""; o.textContent = allLabel; sel.appendChild(o);
    }
    list.forEach(function (x) {
      var opt = document.createElement("option");
      opt.value = x[0]; opt.textContent = x[1]; sel.appendChild(opt);
    });
  }

  function render() {
    var tripSel = el("mx-trip"), oSel = el("mx-origin"), dSel = el("mx-dest"), vSel = el("mx-verdict");
    var trip = tripSel && tripSel.value ? tripSel.value : api.DEFAULT_TRIP;
    var oFilter = oSel ? oSel.value : "";
    var dFilter = dSel ? dSel.value : "";
    var vFilter = vSel ? vSel.value : "";

    var cells = api.matrixCells(trip);
    var byOrigin = {};
    cells.forEach(function (c) { (byOrigin[c.origin] = byOrigin[c.origin] || []).push(c); });

    var dests = dFilter ? api.DESTS.filter(function (d) { return d[0] === dFilter; }) : api.DESTS;
    var shown = 0;
    var html = '<table class="matrix-table"><thead><tr><th scope="col">From \\ To</th>';
    dests.forEach(function (d) { html += '<th scope="col">' + d[1] + "</th>"; });
    html += "</tr></thead><tbody>";
    api.ORIGINS.forEach(function (o) {
      if (oFilter && o[0] !== oFilter) return;
      html += '<tr><th scope="row">' + o[1] + "</th>";
      dests.forEach(function (d) {
        var cell = null;
        byOrigin[o[0]].forEach(function (c) { if (c.dest === d[0]) cell = c; });
        if (!cell || (vFilter && cell.status !== vFilter)) { html += "<td></td>"; return; }
        shown++;
        html += '<td><a class="mx-cell mc-' + cell.status + '" data-origin="' + cell.origin +
          '" data-dest="' + cell.dest + '" data-trip="' + cell.trip + '" data-status="' + cell.status +
          '" href="/?origin=' + encodeURIComponent(cell.origin) + "&dest=" + encodeURIComponent(cell.dest) +
          "&trip=" + encodeURIComponent(cell.trip) + '#checker">' + api.verdictLabel(cell.status) + "</a></td>";
      });
      html += "</tr>";
    });
    html += "</tbody></table>";
    var grid = el("matrix-grid");
    if (grid) grid.innerHTML = html;
    var count = el("mx-shown");
    if (count) count.textContent = "Showing " + shown + " of " + cells.length + " route pairs for this trip type.";
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!el("matrix-grid")) return;
    /* Counts printed on the page, computed from the data itself. */
    var set = function (id, value) { var n = el(id); if (n) n.textContent = String(value); };
    set("mx-n-origins", api.ORIGINS.length);
    set("mx-n-dests", api.DESTS.length);
    set("mx-n-trips", api.TRIPS.length);
    set("mx-n-combos", api.totalCombos());
    set("mx-n-pairs", api.ORIGINS.length * api.DESTS.length);

    fill(el("mx-trip"), api.TRIPS, null);
    var tripSel = el("mx-trip");
    if (tripSel) tripSel.value = api.DEFAULT_TRIP;
    fill(el("mx-origin"), api.ORIGINS, "All origins");
    fill(el("mx-dest"), api.DESTS, "All destinations");
    ["mx-trip", "mx-origin", "mx-dest", "mx-verdict"].forEach(function (id) {
      var s = el(id);
      if (s) s.addEventListener("change", render);
    });
    render();
  });
})();
