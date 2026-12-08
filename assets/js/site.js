/* LINGUA — shared client logic: lazy language search, save-to-collection
   (device-first, localStorage — the fleet pattern), and the My Languages
   page. The index is fetched once, on first use, never up front. */
(function () {
  var FAM = window.LINGUA_FAMILIES || {};
  var rowsPromise = null;
  function rows() {
    if (!rowsPromise) {
      rowsPromise = fetch("/assets/data/index.json")
        .then(function (r) { return r.json(); })
        .then(function (d) { return d.rows; })
        .catch(function () { return []; });
    }
    return rowsPromise;
  }
  window.LINGUA_rows = rows;
  window.LINGUA_fmt = function (n) {
    if (n >= 1e9) return (n / 1e9).toFixed(2).replace(/\.?0+$/, "") + " billion";
    if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, "") + " million";
    if (n >= 1e3) return (n / 1e3).toFixed(1).replace(/\.0$/, "") + " thousand";
    return "" + n;
  };
  function famName(code) { return FAM[code] || ""; }
  window.LINGUA_famName = famName;

  function search(q, limit) {
    q = q.trim().toLowerCase();
    if (!q) return Promise.resolve([]);
    return rows().then(function (rs) {
      var starts = [], contains = [];
      for (var i = 0; i < rs.length; i++) {
        var r = rs[i];
        var name = r[1].toLowerCase();
        if (name.indexOf(q) === 0 || (r[9] && r[9].toLowerCase().indexOf(q) === 0)) starts.push(r);
        else if (name.indexOf(q) >= 0 || r[0] === q || (r[2] && r[2] === q)) contains.push(r);
        if (starts.length >= limit && contains.length >= limit) break;
      }
      var byPop = function (a, b) { return (b[8] || 0) - (a[8] || 0); };
      starts.sort(byPop); contains.sort(byPop);
      return starts.concat(contains).slice(0, limit);
    });
  }
  window.LINGUA_search = search;

  /* search boxes: <div class="searchbox"><input data-search><div class="results" hidden> */
  document.querySelectorAll("[data-search]").forEach(function (input) {
    var box = input.closest(".searchbox");
    var out = box ? box.querySelector(".results") : null;
    if (!out) return;
    var seq = 0;
    input.addEventListener("input", function () {
      var mine = ++seq;
      var q = input.value;
      if (!q.trim()) { out.hidden = true; out.innerHTML = ""; return; }
      search(q, 9).then(function (hits) {
        if (mine !== seq) return;
        if (!hits.length) {
          out.innerHTML = "";
          var d = document.createElement("div");
          d.style.cssText = "padding:11px 16px;color:var(--muted)";
          d.textContent = "No language matches — try another spelling.";
          out.appendChild(d);
          out.hidden = false;
          return;
        }
        out.innerHTML = "";
        hits.forEach(function (r) {
          var a = document.createElement("a");
          a.href = "/language/" + r[0] + "/";
          var left = document.createElement("span");
          left.className = "r-name";
          left.textContent = r[1];
          if (r[9]) {
            var nat = document.createElement("span");
            nat.className = "r-native";
            nat.textContent = " · " + r[9];
            left.appendChild(nat);
          }
          var right = document.createElement("span");
          right.className = "r-meta";
          right.textContent = famName(r[5]) || (r[5] ? "" : "Isolate");
          a.appendChild(left); a.appendChild(right);
          out.appendChild(a);
        });
        out.hidden = false;
      });
    });
    document.addEventListener("click", function (e) {
      if (!box.contains(e.target)) out.hidden = true;
    });
    input.addEventListener("focus", function () {
      if (input.value.trim() && out.children.length) out.hidden = false;
    });
  });

  /* surprise me */
  document.querySelectorAll("[data-random]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      rows().then(function (rs) {
        var withC = rs.filter(function (r) { return r[3] !== null; });
        var pick = withC[Math.floor(Math.random() * withC.length)];
        if (pick) window.location.href = "/language/" + pick[0] + "/";
      });
    });
  });

  /* saved collection */
  var KEY = "lingua-saved";
  function getSaved() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; }
  }
  function setSaved(a) {
    try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {}
  }
  window.LINGUA_getSaved = getSaved;
  document.querySelectorAll("[data-save]").forEach(function (btn) {
    var code = btn.getAttribute("data-save");
    function paint() {
      var on = getSaved().indexOf(code) >= 0;
      btn.textContent = on ? "★ In My Languages" : "☆ Save to My Languages";
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    }
    btn.addEventListener("click", function () {
      var a = getSaved(), i = a.indexOf(code);
      if (i >= 0) a.splice(i, 1); else a.push(code);
      setSaved(a); paint();
    });
    paint();
  });

  /* My Languages page */
  var mine = document.querySelector("[data-my-list]");
  if (mine) {
    var saved = getSaved();
    if (!saved.length) {
      mine.innerHTML = "<p class='muted'>Nothing saved yet. Open any language and tap " +
        "<b>Save to My Languages</b> — your collection lives on this device, no account needed.</p>";
    } else {
      rows().then(function (rs) {
        var byCode = {};
        rs.forEach(function (r) { byCode[r[0]] = r; });
        mine.innerHTML = "";
        saved.forEach(function (code) {
          var r = byCode[code];
          if (!r) return;
          var a = document.createElement("a");
          a.href = "/language/" + code + "/";
          var l = document.createElement("span");
          l.className = "r-name";
          l.textContent = r[1] + (r[9] ? " · " + r[9] : "");
          var m = document.createElement("span");
          m.className = "r-m";
          m.textContent = (famName(r[5]) || "Isolate") +
            (r[8] ? " · " + window.LINGUA_fmt(r[8]) + " speakers" : "");
          a.appendChild(l); a.appendChild(m);
          mine.appendChild(a);
        });
      });
    }
  }
})();
