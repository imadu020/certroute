/* CertRoute — ad loader. Adsterra wired 5 Dec 2026 (site 6255135).
   page-top = 728x90 banner · in-content = 300x250 banner (homepage, below
   the checker) · page-bottom = 300x250 banner + Native banner (below
   content). All slots labelled "Advertisement", in-flow, never covering
   content. No popunder / social bar. Empty slots remove themselves.
   Phase 2 (8 Dec 2026): style.css now carries per-slot CLS reserves and
   this loader fills visibility-aware — a slot that is not rendered (e.g.
   the leader on mobile) is left untouched, never filled or removed.
   Note: one invoke key (090e59c…) is on file and is reused across units;
   the per-unit placement IDs recorded 5 Dec 2026 are Native 32674601,
   Smartlink 32674602, 300x250 32674603, 728x90 32674604 — distinct invoke
   keys per placement were never collected and are still owed. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "<script>atOptions={'key':'090e59c8944b1b31dd217abc69149322','format':'iframe','height':90,'width':728,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/090e59c8944b1b31dd217abc69149322/invoke.js\"></script>",
    "in-content": "<script>atOptions={'key':'090e59c8944b1b31dd217abc69149322','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/090e59c8944b1b31dd217abc69149322/invoke.js\"></script>",
    "page-bottom": "<script>atOptions={'key':'090e59c8944b1b31dd217abc69149322','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/090e59c8944b1b31dd217abc69149322/invoke.js\"></script><script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/090e59c8944b1b31dd217abc69149322/invoke.js\"></script><div id=\"container-090e59c8944b1b31dd217abc69149322\"></div>"
  }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    /* Not rendered (offsetParent null AND computed display:none — e.g. the
       728x90 leader under the mobile media query): leave the slot exactly
       as it is. Return null so run() neither marks it filled nor removes
       it; it is simply skipped for this run. */
    if (slot.offsetParent === null && window.getComputedStyle(slot).display === "none") {
      return null;
    }
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Advertisement";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
    /* Adsterra codes are script tags — re-run them so they execute */
    box.querySelectorAll("script").forEach(function (old) {
      var s = document.createElement("script");
      for (var i = 0; i < old.attributes.length; i++) {
        s.setAttribute(old.attributes[i].name, old.attributes[i].value);
      }
      s.textContent = old.textContent;
      old.replaceWith(s);
    });
    slot.classList.add("filled");
    return true;
  }
  function run() {
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (slot) {
      if (fill(slot) === false) {
        /* No code yet: remove the empty slot so no blank box ever shows */
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
