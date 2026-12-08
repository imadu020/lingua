/* LINGUA — Compare: pick any two languages, see them side by side.
   All data from the baked index + the family map; nothing leaves the device. */
(function () {
  var AES = { 1: "Not endangered", 2: "Threatened", 3: "Shifting", 4: "Moribund", 5: "Nearly extinct", 6: "Extinct" };
  var MACRO = ["Africa", "Eurasia", "Papunesia", "Australia", "North America", "South America"];
  var picks = { a: null, b: null };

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
})();
