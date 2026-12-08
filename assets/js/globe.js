/* LINGUA — the night globe. Self-drawn dotted Earth (canvas, orthographic
   projection): land as dim dots, every language with coordinates as a
   point of light in its family hue. Drag to turn it; hover a light to
   name it; click to descend to its page. No tiles, no CDN, no WebGL —
   it must fly on a cheap phone. */
(function () {
  var canvas = document.getElementById("globe");
  if (!canvas) return;
  var tip = document.getElementById("globe-tip");
  var ctx = canvas.getContext("2d");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var GOLDEN = 2.399963; // golden angle, for family hues
  function hueColor(h, light, alpha) {
    if (h < 0) return "rgba(255,196,0," + alpha + ")"; // isolates: the gold
    return "hsla(" + Math.round((h * GOLDEN * 57.2958) % 360) + ",85%," + light + "%," + alpha + ")";
  }

  var land = null, langs = null, W = 0, H = 0, R = 0, CX = 0, CY = 0;
  var rot = 10, tilt = 0.32, dragging = false, lastX = 0, hover = null;
  var projected = [];

  function size() {
    var w = canvas.clientWidth || 860;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(w * 0.94 * dpr);
    W = canvas.width; H = canvas.height;
    CX = W / 2; CY = H / 2; R = Math.min(W, H) * 0.47;
  }

  function project(lon, lat) {
    var la = lat * Math.PI / 180, lo = (lon - rot) * Math.PI / 180;
    var c = Math.cos(la);
    var vis = c * Math.cos(lo);
    if (vis < 0.015) return null;
    var x = c * Math.sin(lo);
    var y = Math.sin(la) * Math.cos(tilt) - c * Math.cos(lo) * Math.sin(tilt);
    return [CX + R * x, CY - R * y, vis];
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    // the dark disc of the Earth
    var g = ctx.createRadialGradient(CX - R * 0.3, CY - R * 0.35, R * 0.1, CX, CY, R);
    g.addColorStop(0, "#0D141C");
    g.addColorStop(1, "#05070A");
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(CX, CY, R, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,.10)";
    ctx.lineWidth = Math.max(1, W / 900);
    ctx.stroke();
    if (!land) return;
    var s = Math.max(1.1, W / 620);
    ctx.fillStyle = "rgba(140,165,190,.40)";
    for (var i = 0; i < land.length; i++) {
      var p = project(land[i][0], land[i][1]);
      if (p) ctx.fillRect(p[0] - s / 2, p[1] - s / 2, s, s);
    }
    if (!langs) return;
    projected.length = 0;
    for (var j = 0; j < langs.length; j++) {
      var L = langs[j];
      if (L[3] === null) continue;
      var q = project(L[4], L[3]);
      if (!q) continue;
      var big = L[8] > 1000000;
      var r = (big ? 2.5 : 1.6) * (W / 860) * (0.55 + 0.45 * q[2]);
      ctx.fillStyle = hueColor(L[10], big ? 68 : 60, 0.35 + 0.6 * q[2]);
      ctx.beginPath(); ctx.arc(q[0], q[1], Math.max(r, 0.8), 0, 6.2832); ctx.fill();
      projected.push([q[0], q[1], L]);
    }
    if (hover) {
      ctx.strokeStyle = "#FFC400";
      ctx.lineWidth = Math.max(1.2, W / 700);
      ctx.beginPath(); ctx.arc(hover[0], hover[1], Math.max(6, W / 130), 0, 6.2832); ctx.stroke();
    }
  }

  var raf = null, last = 0;
  function frame(t) {
    if (!dragging && !reduced && t - last > 33) {
      rot += 0.055;
      if (rot > 180) rot -= 360;
      draw();
      last = t;
    }
    raf = requestAnimationFrame(frame);
  }
  function startStop() {
    if (document.hidden) { if (raf) cancelAnimationFrame(raf); raf = null; }
    else if (!raf) raf = requestAnimationFrame(frame);
  }
  document.addEventListener("visibilitychange", startStop);

  function pick(mx, my) {
    var best = null, bd = 1e9;
    for (var i = 0; i < projected.length; i++) {
      var dx = projected[i][0] - mx, dy = projected[i][1] - my;
      var d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = projected[i]; }
    }
    var thresh = Math.max(13, W / 60);
    return bd <= thresh * thresh ? best : null;
  }
  function evtPos(e) {
    var r = canvas.getBoundingClientRect();
    var sx = canvas.width / r.width, sy = canvas.height / r.height;
    var t = e.touches ? e.touches[0] : e;
    return [(t.clientX - r.left) * sx, (t.clientY - r.top) * sy, r];
  }
  canvas.addEventListener("pointerdown", function (e) {
    dragging = true; lastX = e.clientX; canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", function (e) {
    var pos = evtPos(e);
    if (dragging) {
      rot -= (e.clientX - lastX) * 0.28;
      lastX = e.clientX;
      draw();
      return;
    }
    var hit = pick(pos[0], pos[1]);
    hover = hit;
    if (hit && tip) {
      var L = hit[2];
      tip.innerHTML = "<b></b><span></span>";
      tip.querySelector("b").textContent = L[9] || L[1];
      tip.querySelector("span").textContent = L[1] + (L[8] ? " · " + fmt(L[8]) + " speakers" : "");
      var wrap = canvas.parentElement.getBoundingClientRect();
      tip.style.left = Math.min(wrap.width - 200, Math.max(4, (e.clientX - wrap.left) + 14)) + "px";
      tip.style.top = Math.max(4, (e.clientY - wrap.top) - 10) + "px";
      tip.style.opacity = "1";
      canvas.style.cursor = "pointer";
    } else {
      if (tip) tip.style.opacity = "0";
      canvas.style.cursor = "grab";
    }
    draw();
  });
  canvas.addEventListener("pointerup", function (e) {
    dragging = false;
    var pos = evtPos(e);
    var hit = pick(pos[0], pos[1]);
    if (hit) window.location.href = "/language/" + hit[2][0] + "/";
  });
  canvas.addEventListener("pointerleave", function () {
    dragging = false; hover = null;
    if (tip) tip.style.opacity = "0";
    draw();
  });
  function fmt(n) {
    if (n >= 1e9) return (n / 1e9).toFixed(2).replace(/\.?0+$/, "") + "B";
    if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1).replace(/\.0$/, "") + "K";
    return "" + n;
  }

  size();
  draw();
  window.addEventListener("resize", function () { size(); draw(); });
  function loadFailed() {
    var hint = document.querySelector(".globe-hint");
    if (hint) {
      hint.textContent = "The globe's data could not load — please check your " +
        "connection and reload, or explore the atlas with search and browse above.";
    }
  }
  fetch("/assets/data/land.json").then(function (r) { return r.json(); }).then(function (d) {
    land = d; draw();
  }).catch(function () {});
  fetch("/assets/data/index.json").then(function (r) { return r.json(); }).then(function (d) {
    langs = d.rows; draw();
    if (!reduced) startStop();
  }).catch(loadFailed);
})();
