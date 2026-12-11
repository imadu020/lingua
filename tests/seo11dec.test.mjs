/* LINGUA — 11 Dec 2026 enhancement + SEO/query pass tests.
   Own-result: the visitor's own input (search text, saved collection,
   shared compare link) must produce exactly the result shown. */
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const ROOT = path.dirname(new URL(import.meta.url).pathname) + "/..";
const BASE = "https://lingua-5bq.pages.dev";
let pass = 0, fail = 0;
function ok(cond, msg) {
  if (cond) { pass++; } else { fail++; console.log("FAIL:", msg); }
}
function read(p) { return fs.readFileSync(path.join(ROOT, p), "utf8"); }
const data = JSON.parse(read("build-data.json"));
const langs = Object.values(data.languages);
const index = JSON.parse(read("assets/data/index.json"));

// ---- new query pages exist with data-true counts ----
const countryDirs = fs.readdirSync(path.join(ROOT, "country"));
ok(countryDirs.length === 244, `country pages ${countryDirs.length} == 244`);
const pak = langs.filter(r => r.country_names.includes("Pakistan"));
const pakPage = read("country/pakistan/index.html");
ok(pakPage.includes(`${pak.length} languages are listed as spoken in Pakistan`),
   "Pakistan page count matches dataset");
ok(pakPage.includes('href="/language/urdu1245/"'), "Pakistan page links Urdu");
const png = langs.filter(r => r.country_names.includes("Papua New Guinea"));
ok(read("countries/index.html").includes(`Papua New Guinea — ${png.length} languages`),
   "countries hub names PNG with dataset count");

const spoken = langs.filter(r => r.speakers).sort((a, b) => b.speakers - a.speakers);
const msPage = read("most-spoken/index.html");
ok(msPage.indexOf("/language/mand1415/") < msPage.indexOf("/language/stan1293/"),
   "most-spoken: Mandarin ranked above English per dataset");
ok(msPage.includes("Read this ranking honestly"), "most-spoken states data limits");
ok((msPage.match(/class="rank"/g) || []).length === 100, "most-spoken lists exactly 100");

const extinct = langs.filter(r => r.aes === 6);
ok(read("extinct-languages/index.html").includes(`All ${extinct.length.toLocaleString("en-US")} extinct languages`),
   "extinct page count matches dataset");
const sign = langs.filter(r => r.category === "Sign Language");
ok(read("sign-languages/index.html").includes(`All ${sign.length} sign languages`),
   "sign page count matches dataset");
const iso = langs.filter(r => !r.family_id);
ok(read("language-isolates/index.html").includes(`All ${iso.length} language isolates`),
   "isolates page count matches dataset");

// ---- SEO: titles/descriptions/canonical/H1 on new + retitled pages ----
for (const p of ["index.html", "countries/index.html", "country/pakistan/index.html",
                 "most-spoken/index.html", "extinct-languages/index.html",
                 "sign-languages/index.html", "language-isolates/index.html",
                 "families/index.html", "vanishing/index.html", "compare/index.html",
                 "language/urdu1245/index.html"]) {
  const h = read(p);
  const title = (h.match(/<title>(.*?)<\/title>/) || [])[1] || "";
  const desc = (h.match(/name="description" content="(.*?)"/) || [])[1] || "";
  ok(title.length > 10 && title.length <= 75, `${p} title sane (${title.length}): ${title}`);
  ok(desc.length >= 50 && desc.length <= 165, `${p} desc sane (${desc.length})`);
  ok((h.match(/<h1[ >]/g) || []).length === 1, `${p} exactly one H1`);
  ok(h.includes('rel="canonical"'), `${p} canonical present`);
}
ok(read("language/urdu1245/index.html")
     .includes("<title>Urdu Language — Speakers, Family &amp; Where It Is Spoken | LINGUA</title>") ||
   read("language/urdu1245/index.html")
     .includes("<title>Urdu Language — Speakers, Family & Where It Is Spoken | LINGUA</title>"),
   "language title is query-led");
ok(read("language/urdu1245/index.html").includes('href="/country/pakistan/"'),
   "language page links its country pages");
ok(read("language/urdu1245/index.html").includes('href="/compare/?a=urdu1245"'),
   "language page offers compare with itself preset");
ok(!read("compare/index.html").includes("Livonian"),
   "compare placeholder no longer suggests a language outside the atlas");

// ---- sitemap exactness for new pages ----
const locs = [...read("sitemap.xml").matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);
ok(locs.length === 13419, `sitemap URLs ${locs.length} == 13419`);
ok(new Set(locs).size === locs.length, "sitemap has no duplicate URLs");
for (const u of ["/countries/", "/country/pakistan/", "/most-spoken/",
                 "/extinct-languages/", "/sign-languages/", "/language-isolates/"])
  ok(locs.includes(BASE + u), `sitemap has ${u}`);

// ---- own-result: real site.js + compare.js in a stub DOM ----
const store = {};
const sandbox = {
  console, Promise, JSON, Math, encodeURIComponent, decodeURIComponent,
  localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v; } },
  sessionStorage: { getItem: () => null, setItem: () => {} },
  fetch: () => Promise.resolve({ json: () => Promise.resolve(index) }),
  document: {
    querySelectorAll: () => [],
    querySelector: () => null,
    addEventListener: () => {},
    readyState: "complete",
  },
  history: { replaceState: () => {} },
  navigator: {},
  location: { search: "?a=urdu1245&b=hind1269", href: BASE + "/compare/?a=urdu1245&b=hind1269" },
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(read("assets/js/site.js"), sandbox);
vm.runInContext(read("assets/js/compare.js"), sandbox);

const hits = await sandbox.LINGUA_search("Urdu", 9);
ok(hits[0] && hits[0][0] === "urdu1245", "own input 'Urdu' -> Urdu first");
const hits2 = await sandbox.LINGUA_search("Farsi", 9);
ok(hits2[0] && hits2[0][0] === "west2369", "own input 'Farsi' -> Iranian Persian first");

const csv = sandbox.LINGUA_collectionCSV(index.rows, ["urdu1245", "basq1248", "nope0000"]);
const lines = csv.trim().split("\n");
ok(lines.length === 3, `CSV has header + exactly the 2 real saved rows (${lines.length})`);
ok(lines[1].startsWith("Urdu,") && lines[1].includes("urdu1245") &&
   lines[1].includes(BASE + "/language/urdu1245/"), "CSV Urdu row matches the record");
ok(lines[2].startsWith("Basque,") && lines[2].includes("Language isolate"),
   "CSV Basque row honest about isolate status");

const params = sandbox.LINGUA_parseCompareParams("?a=urdu1245&b=hind1269");
ok(params.a === "urdu1245" && params.b === "hind1269", "compare share params round-trip");
ok(Object.keys(sandbox.LINGUA_parseCompareParams("")).length === 0, "empty params -> empty");

console.log(`seo11dec: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
