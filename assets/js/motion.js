/* CertRoute — scroll-reveal motion (Phase 2, 8 Dec 2026).
   Elements marked [data-reveal] start hidden (.rv-pre) and ease in the first
   time they enter the viewport, staggered within their parent group.
   Defensive by design: no elements, no IntersectionObserver, or a
   prefers-reduced-motion user all result in everything simply being visible.
   Pure side-effect script — exports nothing. Wire with a plain script tag. */
(function () {
  "use strict";
  try {
    var els = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
    if (!els.length) return;

    var reduced = false;
    try {
      reduced = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    } catch (e) { reduced = false; }

    function revealNow(el) {
      el.classList.remove("rv-pre");
      el.classList.add("rv-in");
    }

    /* No observer support or reduced motion: reveal everything immediately,
       with no transition and nothing ever hidden. */
    if (reduced || typeof window.IntersectionObserver !== "function") {
      els.forEach(revealNow);
      return;
    }

    /* Stagger: index of each element among the [data-reveal] siblings in its
       own parent group. Steps of 90ms, capped at 6 steps (max 540ms). An
       explicit data-reveal-delay (ms) on the element wins, same cap. */
    var STEP = 90, MAX_STEPS = 6;
    var counts = new Map();
    els.forEach(function (el) {
      var parent = el.parentNode;
      var idx = counts.has(parent) ? counts.get(parent) : 0;
      counts.set(parent, idx + 1);
      var delay = null;
      var attr = el.getAttribute("data-reveal-delay");
      if (attr !== null) {
        var parsed = parseInt(attr, 10);
        if (!isNaN(parsed) && parsed >= 0) delay = Math.min(parsed, STEP * MAX_STEPS);
      }
      if (delay === null) delay = Math.min(idx, MAX_STEPS) * STEP;
      el.setAttribute("data-reveal-delay-ms", String(delay));
      el.classList.add("rv-pre");
    });

    var io = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        io.unobserve(el);
        var delay = parseInt(el.getAttribute("data-reveal-delay-ms") || "0", 10) || 0;
        if (delay > 0) {
          el.style.transitionDelay = delay + "ms";
          /* Clear the delay once the entrance has run, so it never lags
             later hover/focus transitions on the same element. */
          window.setTimeout(function () { el.style.transitionDelay = ""; }, delay + 700);
        }
        el.classList.add("rv-in");
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });

    els.forEach(function (el) { io.observe(el); });
  } catch (e) {
    /* Motion must never break the page: on any error, un-hide everything. */
    try {
      document.querySelectorAll("[data-reveal]").forEach(function (el) {
        el.classList.remove("rv-pre");
        el.classList.add("rv-in");
      });
    } catch (ignored) {}
  }
})();
