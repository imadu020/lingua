/* LINGUA — Compare: pick any two languages, see them side by side.
   All data from the baked index + the family map; nothing leaves the device. */
(function () {
  var AES = { 1: "Not endangered", 2: "Threatened", 3: "Shifting", 4: "Moribund", 5: "Nearly extinct", 6: "Extinct" };
  var MACRO = ["Africa", "Eurasia", "Papunesia", "Australia", "North America", "South America"];
  var picks = { a: null, b: null };

  /* shareable state: /compare/?a=<glottocode>&b=<glottocode> */
  function parseParams(search) {
    var out = {};
    String(search || "").replace(/^\?/, "").split("&").forEach(function (kv) {
      var i = kv.indexOf("=");
      if (i > 0) out[decodeURIComponent(kv.slice(0, i))] =
        decodeURIComponent(kv.slice(i + 1));
    });
    return out;
  }
  window.LINGUA_parseCompareParams = parseParams;
  function syncUrl() {
    var q = [];
    if (picks.a) q.push("a=" + encodeURIComponent(picks.a[0]));
    if (picks.b) q.push("b=" + encodeURIComponent(picks.b[0]));
    try {
      history.replaceState(null, "", "/compare/" + (q.length ? "?" + q.join("&") : ""));
    } catch (e) {}
    var btn = document.querySelector("[data-cmp-share]");
    if (btn) btn.hidden = !(picks.a && picks.b);
  }

  function wire(side) {
    var input = document.querySelector("[data-cmp-input='" + side + "']");
    var out = document.querySelector("[data-cmp-results='" + side + "']");
    var view = document.querySelector("[data-cmp-view='" + side + "']");
    if (!input) return;
    var seq = 0;
    input.addEventListener("input", function () {
      var mine = ++seq;
      if (!input.value.trim()) { out.innerHTML = ""; return; }
      window.LINGUA_search(input.value, 7).then(function (hits) {
        if (mine !== seq) return;
        out.innerHTML = "";
        if (!hits.length) {
          var d = document.createElement("div");
          d.className = "muted small";
          d.style.cssText = "padding:9px 2px";
          d.textContent = "No language matches — try another spelling.";
          out.appendChild(d);
          return;
        }
        hits.forEach(function (r) {
          var a = document.createElement("a");
          a.href = "#";
          a.textContent = r[1];
          a.addEventListener("click", function (e) {
            e.preventDefault();
            picks[side] = r;
            input.value = r[1];
            out.innerHTML = "";
            render(side, view, r);
            syncUrl();
          });
          out.appendChild(a);
        });
      });
    });
  }
  function row(label, value) {
    return "<tr><th>" + label + "</th><td>" + value + "</td></tr>";
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  }
  function render(side, view, r) {
    var fam = window.LINGUA_famName(r[5]);
    var html = "<h3 style='margin:14px 0 4px'>" + esc(r[9] || r[1]) + "</h3>" +
      "<p class='muted small' style='margin:0 0 8px'>" + esc(r[1]) + "</p>" +
      "<table class='facts'>" +
      row("Speakers", r[8] ? "<span class='big'>" + window.LINGUA_fmt(r[8]) + "</span>" :
          "<span class='muted'>No open count published</span>") +
      row("Family", fam ? "<a href='/family/" + r[5] + "/'>" + esc(fam) + "</a>" : "Language isolate") +
      row("Region", r[6] >= 0 ? MACRO[r[6]] : "—") +
      row("Vitality", r[7] ? AES[r[7]] : "Not assessed in Glottolog") +
      row("ISO 639-3", r[2] ? esc(r[2]) : "—") +
      row("Glottocode", esc(r[0])) +
      "</table>" +
      "<p><a class='btn ghost small' href='/language/" + r[0] + "/'>Open its page</a></p>";
    view.innerHTML = html;
  }
  wire("a");
  wire("b");

  /* restore a shared pairing, and the copy-link button */
  var params = parseParams(window.location.search);
  if (params.a || params.b) {
    window.LINGUA_rows().then(function (rs) {
      var byCode = {};
      rs.forEach(function (r) { byCode[r[0]] = r; });
      ["a", "b"].forEach(function (side) {
        var r = params[side] && byCode[params[side]];
        if (!r) return;
        picks[side] = r;
        var input = document.querySelector("[data-cmp-input='" + side + "']");
        var view = document.querySelector("[data-cmp-view='" + side + "']");
        if (input) input.value = r[1];
        if (view) render(side, view, r);
      });
      syncUrl();
    });
  }
  var shareBtn = document.querySelector("[data-cmp-share]");
  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      var url = window.location.href;
      function done() { shareBtn.textContent = "Link copied ✓"; }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () {
          window.prompt("Copy this comparison link:", url);
        });
      } else {
        window.prompt("Copy this comparison link:", url);
      }
    });
  }
})();
