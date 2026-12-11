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

  /* fold(): case- and accent-insensitive form, so "Francais" finds
     "Français" and "espanol" finds "español". Non-Latin scripts pass
     through unchanged. */
  function fold(s) {
    return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  /* Well-known names the datasets do not carry as a name or native
     label: common exonyms and endonyms, mapped to the record a speaker
     means. Kept deliberately small and factual. */
  var ALIASES = {
    "farsi": "west2369",       /* Iranian Persian */
    "castilian": "stan1288",   /* Spanish */
    "cantonese": "yuec1235",   /* Yue Chinese */
    "中文": "mand1415",         /* Mandarin Chinese */
    "普通话": "mand1415",
    "汉语": "mand1415"
  };
  var foldedCache = null;
  function folded(rs) {
    if (!foldedCache || foldedCache.src !== rs) {
      var names = new Array(rs.length), nats = new Array(rs.length);
      for (var i = 0; i < rs.length; i++) {
        names[i] = fold(rs[i][1]);
        nats[i] = rs[i][9] ? fold(rs[i][9]) : "";
      }
      foldedCache = { src: rs, names: names, nats: nats };
    }
    return foldedCache;
  }
  function search(q, limit) {
    q = q.trim().toLowerCase();
    if (!q) return Promise.resolve([]);
    var fq = fold(q);
    return rows().then(function (rs) {
      var F = folded(rs);
      var aliasHit = null, exact = [], exactName = [], starts = [],
          natHits = [], tokenHits = [], contains = [];
      var aliasCode = ALIASES[fq];
      var tokens = fq.split(/\s+/).filter(Boolean);
      for (var i = 0; i < rs.length; i++) {
        var r = rs[i];
        if (aliasCode && r[0] === aliasCode) { aliasHit = r; continue; }
        if (r[0] === q || (r[2] && r[2].toLowerCase() === q)) { exact.push(r); continue; }
        var nm = F.names[i], nt = F.nats[i];
        if (nm === fq || (nt && nt === fq)) exactName.push(r);
        else if (nm.indexOf(fq) === 0) starts.push(r);
        else if (nt && nt.indexOf(fq) >= 0) natHits.push(r);
        else if (tokens.length > 1 && tokens.every(function (t) {
          return nm.indexOf(t) >= 0 || (nt && nt.indexOf(t) >= 0);
        })) tokenHits.push(r);
        else if (nm.indexOf(fq) >= 0) contains.push(r);
      }
      var byPop = function (a, b) { return (b[8] || 0) - (a[8] || 0); };
      exact.sort(byPop); exactName.sort(byPop); starts.sort(byPop);
      natHits.sort(byPop); tokenHits.sort(byPop); contains.sort(byPop);
      var out = exact.concat(exactName, starts, natHits, tokenHits, contains);
      if (aliasHit) out.unshift(aliasHit);
      return out.slice(0, limit);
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

  /* collection CSV: built on-device from the saved list, exactly the
     rows the visitor saved — nothing added, nothing sent anywhere. */
  var AES_LABEL = { 1: "Not endangered", 2: "Threatened", 3: "Shifting",
                    4: "Moribund", 5: "Nearly extinct", 6: "Extinct" };
  function csvCell(v) {
    v = String(v == null ? "" : v);
    return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  }
  window.LINGUA_collectionCSV = function (rs, saved) {
    var byCode = {};
    rs.forEach(function (r) { byCode[r[0]] = r; });
    var lines = ["name,native_name,family,speakers,vitality,iso_639_3,glottocode,lingua_page"];
    saved.forEach(function (code) {
      var r = byCode[code];
      if (!r) return;
      lines.push([r[1], r[9] || "", famName(r[5]) || "Language isolate",
                  r[8] || "", r[7] ? AES_LABEL[r[7]] : "Not assessed",
                  r[2] || "", r[0],
                  "https://lingua-5bq.pages.dev/language/" + r[0] + "/"]
                 .map(csvCell).join(","));
    });
    return lines.join("\n") + "\n";
  };

  /* My Languages page */
  var mine = document.querySelector("[data-my-list]");
  if (mine) {
    var saved = getSaved();
    if (!saved.length) {
      mine.innerHTML = "<p class='muted'>Nothing saved yet. Open any language and tap " +
        "<b>Save to My Languages</b> — your collection lives on this device, no account needed.</p>";
    } else {
      rows().then(function (rs) {
        if (!rs.length) {
          mine.innerHTML = "<p class='muted'>Your saved languages live on this device, " +
            "but the atlas index could not load just now — check your connection and reload.</p>";
          return;
        }
        var byCode = {};
        rs.forEach(function (r) { byCode[r[0]] = r; });
        mine.innerHTML = "";
        var actions = document.querySelector("[data-my-actions]");
        if (actions) actions.hidden = false;
        var dl = document.querySelector("[data-my-download]");
        if (dl) dl.addEventListener("click", function () {
          var csv = window.LINGUA_collectionCSV(rs, getSaved());
          var blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
          var a = document.createElement("a");
          a.href = URL.createObjectURL(blob);
          a.download = "my-languages-lingua.csv";
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
          if (window.noteGenuineDownload) window.noteGenuineDownload();
        });
        var clear = document.querySelector("[data-my-clear]");
        if (clear) clear.addEventListener("click", function () {
          if (!window.confirm("Clear your saved collection on this device?")) return;
          setSaved([]);
          window.location.reload();
        });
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
