/* LINGUA — ad loader (fleet pattern).
   Adsterra website 6268073 (registered 10 Dec 2026, Approved) — the site's
   own invoke keys are pasted into ADS_CONFIG below exactly like sibling sites.
   page-top = 728x90 banner · page-bottom = 300x250 banner + Native banner ·
   in-content = 300x250 (sharing the site's one 300x250 placement key).
   No popunder, no social bar — ever. Empty slots remove themselves. */
window.ADS_CONFIG = {
  slots: {
    "page-top": "<script>atOptions={'key':'cd841288945667379e56b7cd8bb5ed72','format':'iframe','height':90,'width':728,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/cd841288945667379e56b7cd8bb5ed72/invoke.js\"></script>",
    "page-bottom": "<script>atOptions={'key':'a1cddefd2d8e94bbb616b2affc60130d','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/a1cddefd2d8e94bbb616b2affc60130d/invoke.js\"></script><script async fetchpriority=\"high\" data-cfasync=\"false\" src=\"https://bauval.org/21/6cde859da8fbfac6b7ad0ff9b4d6c171/invoke.js\"></script><div id=\"container-6cde859da8fbfac6b7ad0ff9b4d6c171\"></div>",
    "in-content": "<script>atOptions={'key':'a1cddefd2d8e94bbb616b2affc60130d','format':'iframe','height':250,'width':300,'params':{}};</script><script data-cfasync=\"false\" src=\"https://bauval.org/22/a1cddefd2d8e94bbb616b2affc60130d/invoke.js\"></script>"
  },
  /* Smartlink (placement 32774849) — rendered in the footer as the labelled
     "Sponsored" link (see build.py foot()). */
  smartlink: "https://araplhn.org/4/fb34469a1d9cdc5d8ba2d7856a185262"
};
/* Genuine-download Smartlink hook (fleet pattern): inert while
   ADS_CONFIG.smartlink is empty; never blocks or fakes anything, never throws. */
window.noteGenuineDownload = function () {
  try {
    var url = (window.ADS_CONFIG || {}).smartlink;
    if (!url) return false;
    if (window.sessionStorage.getItem("lg-smartlink-shown")) return false;
    window.sessionStorage.setItem("lg-smartlink-shown", "1");
    window.open(url, "_blank", "noopener");
    return true;
  } catch (e) { return false; }
};
(function () {
  var cfg = window.ADS_CONFIG || { slots: {} };
  function fill(slot) {
    var code = cfg.slots[slot.getAttribute("data-slot")];
    if (!code) return false;
    var label = document.createElement("div");
    label.className = "ad-label";
    label.textContent = "Advertisement";
    slot.appendChild(label);
    var box = document.createElement("div");
    box.innerHTML = code;
    slot.appendChild(box);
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
      if (!fill(slot)) {
        setTimeout(function () { slot.remove(); }, 4500);
      }
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else { run(); }
})();
