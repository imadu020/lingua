/* LINGUA — regression tests for the defects found by the 8 Dec 2026
   deep review (see REVIEW_8DEC.md):
   1. family aggregates in build-data.json must agree with the
      classification paths (an ingest off-by-one once falsified the
      counts/listings of 4,045 of 4,879 families);
   2. the Languages hub must not be overwritten by a letter page, and
      the sitemap must contain no malformed URLs;
   3. every language/family page carries exactly one H1;
   4. meta descriptions stay within 160 chars with no template artefacts.
   Run after ingest + build: node tests/review8dec.test.mjs */
import fs from "node:fs";
import path from "node:path";

const ROOT = path.dirname(new URL(import.meta.url).pathname) + "/..";
let pass = 0, fail = 0;
function ok(cond, msg) {
  if (cond) { pass++; } else { fail++; console.log("FAIL:", msg); }
}
function read(p) { return fs.readFileSync(path.join(ROOT, p), "utf8"); }
function exists(p) { return fs.existsSync(path.join(ROOT, p)); }

/* ---- 1. family truth vs classification paths ---- */
const data = JSON.parse(read("build-data.json"));
const langs = data.languages, fams = data.families;
const contains = {}, direct = {};
for (const r of Object.values(langs)) {
  for (const c of new Set(r.path)) contains[c] = (contains[c] || 0) + 1;
  if (r.path.length) {
    const p = r.path[r.path.length - 1];
    (direct[p] = direct[p] || []).push(r.code);
  }
}
let badCounts = 0, badDirect = 0, badParent = 0;
for (const [code, f] of Object.entries(fams)) {
  if (f.language_count !== (contains[code] || 0)) badCounts++;
  const want = (direct[code] || []).slice().sort();
  if (JSON.stringify(f.direct_languages.slice().sort()) !== JSON.stringify(want)) badDirect++;
  const wantParent = f.path.length ? f.path[f.path.length - 1] : null;
  if (f.parent !== wantParent) badParent++;
}
ok(badCounts === 0, `family language_count agrees with paths (${badCounts} wrong)`);
ok(badDirect === 0, `family direct_languages agree with paths (${badDirect} wrong)`);
ok(badParent === 0, `family parent agrees with paths (${badParent} wrong)`);
const listed = new Set();
for (const f of Object.values(fams)) for (const c of f.direct_languages) listed.add(c);
const unlisted = Object.values(langs).filter(r => !r.isolate && !listed.has(r.code)).length;
ok(unlisted === 0, `every non-isolate language is listed by its family (${unlisted} unlisted)`);
const meta = JSON.parse(read("assets/data/meta.json"));
ok(meta.top_family_count === 245, `top_family_count is the true 245 (got ${meta.top_family_count})`);

/* ---- 2. hub + sitemap ---- */
const hub = read("languages/index.html");
ok(/<title>List of All [\d,]+ Languages A–Z \| LINGUA<\/title>/.test(hub), "languages hub is the A–Z index, not a letter page (retitled 11 Dec)");
ok(hub.includes('href="/languages/symbols/"'), "hub links the symbols letter page");
ok(exists("languages/symbols/index.html"), "symbols letter page exists");
const sym = read("languages/symbols/index.html");
ok((sym.match(/href="\/language\//g) || []).length === 5, "symbols page lists exactly the 5 click-name languages");
const sm = read("sitemap.xml");
ok(!sm.includes("pages.dev/languages///"), "sitemap has no malformed /// URL");
ok(sm.includes("/languages/symbols/"), "sitemap includes the symbols page");

/* ---- 3. exactly one H1 (deterministic sample) ---- */
const langDirs = fs.readdirSync(path.join(ROOT, "language")).sort();
const famDirs = fs.readdirSync(path.join(ROOT, "family")).sort();
let h1bad = 0, h1checked = 0;
for (let i = 0; i < langDirs.length; i += 61) {
  h1checked++;
  if ((read(`language/${langDirs[i]}/index.html`).match(/<h1/g) || []).length !== 1) h1bad++;
}
for (let i = 0; i < famDirs.length; i += 61) {
  h1checked++;
  if ((read(`family/${famDirs[i]}/index.html`).match(/<h1/g) || []).length !== 1) h1bad++;
}
ok(h1bad === 0, `sampled pages carry exactly one H1 (${h1bad}/${h1checked} bad)`);

/* ---- 4. descriptions ---- */
let descBad = 0, descChecked = 0, artefact = 0;
for (let i = 0; i < langDirs.length; i += 37) {
  const m = read(`language/${langDirs[i]}/index.html`).match(/<meta name="description" content="([^"]*)"/);
  if (m) {
    descChecked++;
    if (m[1].length > 160) descBad++;
    if (m[1].includes(" ,")) artefact++;
  }
}
ok(descBad === 0, `sampled descriptions within 160 chars (${descBad}/${descChecked} over)`);
ok(artefact === 0, `no " ," template artefact in sampled descriptions (${artefact})`);

console.log(`\nLINGUA review-8dec tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
