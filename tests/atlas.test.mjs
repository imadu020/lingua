/* LINGUA — atlas integrity + honesty tests.
   Run: node tests/atlas.test.mjs   (after python3 build.py)
   The honesty rules under test: every published figure comes from the
   baked dataset; languages without a published speaker count must say
   so, never show a number; Bookkeeping entries are never published. */
import fs from "node:fs";
import path from "node:path";

const ROOT = path.dirname(new URL(import.meta.url).pathname) + "/..";
const BASE = "https://lingua-5bq.pages.dev";
let pass = 0, fail = 0;
function ok(cond, msg) {
  if (cond) { pass++; } else { fail++; console.log("FAIL:", msg); }
}
function read(p) { return fs.readFileSync(path.join(ROOT, p), "utf8"); }
function exists(p) { return fs.existsSync(path.join(ROOT, p)); }

const meta = JSON.parse(read("assets/data/meta.json"));
const index = JSON.parse(read("assets/data/index.json"));
const rows = index.rows;
const land = JSON.parse(read("assets/data/land.json"));

// ---- dataset shape ----
ok(rows.length === meta.language_count, `index rows ${rows.length} == language_count ${meta.language_count}`);
ok(meta.catalogued_count - meta.bookkeeping_excluded === meta.language_count,
   "catalogued - bookkeeping == published");
ok(land.length > 5000, `land dots ${land.length} > 5000`);
ok(rows.filter(r => r[3] !== null).length === meta.with_coords, "coords count matches meta");
ok(rows.every(r => r[7] >= 0 && r[7] <= 6), "AES values within 0..6");
ok(rows.every(r => (r[3] === null) === (r[4] === null)), "lat/lon always paired");
ok(rows.filter(r => r[8] > 0).length === meta.with_speakers, "speaker rows match meta");

// ---- generated pages exist, one per row / family ----
const langDirs = fs.readdirSync(path.join(ROOT, "language"));
const famDirs = fs.readdirSync(path.join(ROOT, "family"));
ok(langDirs.length === meta.language_count, `language pages ${langDirs.length}`);
ok(famDirs.length === meta.family_count, `family pages ${famDirs.length}`);
for (const r of rows) ok(exists(`language/${r[0]}/index.html`), `page for ${r[0]}`);

// ---- sitemap covers exactly the pages ----
const sitemap = read("sitemap.xml");
const locs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);
ok(locs.includes(BASE + "/"), "sitemap has home");
ok(locs.filter(u => u.includes("/language/")).length === meta.language_count, "sitemap language count");
ok(locs.filter(u => u.includes("/family/")).length === meta.family_count, "sitemap family count");
for (const u of locs) {
  const p = u.replace(BASE, "") || "/";
  const file = p === "/" ? "index.html" : p.slice(1) + "index.html";
  ok(exists(file), `sitemap URL resolves: ${u}`);
}

// ---- honesty spot checks ----
const eng = rows.find(r => r[0] === "stan1293");
const engPage = read("language/stan1293/index.html");
ok(engPage.includes("Indo-European"), "English page names its family");
ok(engPage.includes("Glottocode"), "English page shows glottocode");
if (eng[8] > 0) ok(engPage.includes(eng[8].toLocaleString("en-US")), "English page shows the dataset speaker figure verbatim");
const noCount = rows.find(r => r[8] === 0);
const ncPage = read(`language/${noCount[0]}/index.html`);
ok(ncPage.includes("No open speaker count is published"), `${noCount[1]} page states no count honestly`);
ok(!/<th>Speakers<\/th><td><span class="big">/.test(ncPage), `${noCount[1]} page shows no invented speaker number`);
const noAes = rows.find(r => r[7] === 0);
ok(read(`language/${noAes[0]}/index.html`).includes("Not assessed in Glottolog"),
   `${noAes[1]} page states vitality honestly`);

// ---- no bookkeeping, no placeholders, no junk in language pages ----
let junk = 0;
for (const d of langDirs) {
  const h = read(`language/${d}/index.html`);
  if (h.includes("Bookkeeping") || h.includes("Lorem") || h.includes("undefined") ||
      h.includes(">NaN<") || !h.includes(`<link rel="canonical" href="${BASE}/language/${d}/">`)) junk++;
}
ok(junk === 0, `language pages clean (junk=${junk})`);

// ---- internal links resolve (deterministic sample) ----
let broken = 0;
const sample = langDirs.filter((_, i) => i % 37 === 0);
for (const d of sample) {
  const h = read(`language/${d}/index.html`);
  for (const m of h.matchAll(/href="\/(language|family|region)\/([^"/]+)\//g)) {
    if (!exists(`${m[1]}/${m[2]}/index.html`)) { broken++; console.log("broken:", m[0], "from", d); }
  }
}
ok(broken === 0, `sampled internal links resolve (broken=${broken})`);

// ---- home + small pages ----
const home = read("index.html");
ok(home.includes('id="globe"'), "home has the globe canvas");
ok(home.includes(meta.language_count.toLocaleString("en-US")), "home shows the real language count");
ok(home.includes("Hear the Earth"), "home carries the idea line");
for (const p of ["languages/index.html", "families/index.html", "vanishing/index.html",
                 "compare/index.html", "my-languages/index.html", "about/index.html",
                 "data-sources/index.html", "faq/index.html", "privacy/index.html", "404.html",
                 "robots.txt", "assets/og.png", "assets/img/logo.svg", "assets/img/favicon.ico",
                 "assets/img/icon-512.png", "assets/js/globe.js", "assets/js/ads.js"]) {
  ok(exists(p), `exists: ${p}`);
}
ok(read("robots.txt").includes(BASE + "/sitemap.xml"), "robots points at sitemap");
ok(read("data-sources/index.html").includes("CC BY 4.0"), "Glottolog credited with licence");
ok(read("assets/js/ads.js").includes('smartlink: "https://araplhn.org/4/fb34469a1d9cdc5d8ba2d7856a185262"'), "ads smartlink wired with the site's registered key (6268073, 10 Dec 2026)");
ok(!read("index.html").includes("PASTE_"), "no ad placeholder leaks into pages");

console.log(`\nLINGUA tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
