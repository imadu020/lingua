/* LINGUA — search behaviour tests (added by the 8 Dec deep review).
   Loads the real assets/js/site.js with minimal DOM stubs and runs the
   queries a first-time visitor actually types, including endonyms and
   exonyms the datasets do not carry as names. Run: node tests/search.test.mjs */
import fs from "node:fs";
import path from "node:path";

const ROOT = path.dirname(new URL(import.meta.url).pathname) + "/..";
const indexJson = fs.readFileSync(path.join(ROOT, "assets/data/index.json"), "utf8");

globalThis.window = globalThis;
globalThis.document = {
  querySelectorAll: () => [],
  querySelector: () => null,
  addEventListener: () => {},
};
globalThis.fetch = () => Promise.resolve({ json: () => Promise.resolve(JSON.parse(indexJson)) });
globalThis.localStorage = { getItem: () => null, setItem: () => {} };
eval(fs.readFileSync(path.join(ROOT, "assets/js/site.js"), "utf8"));

let pass = 0, fail = 0;
function ok(cond, msg) {
  if (cond) { pass++; } else { fail++; console.log("FAIL:", msg); }
}

/* [query, expected top hit] — "Quechua" expects any Quechua variety first
   (Glottolog has no generic Quechua language record; it is a family). */
const cases = [
  ["Farsi", "Iranian Persian"],
  ["Francais", "French"],
  ["Français", "French"],
  ["中文", "Mandarin Chinese"],
  ["Castilian", "Spanish"],
  ["Cantonese", "Yue Chinese"],
  ["Deutsch", "German"],
  ["Español", "Spanish"],
  ["العربية", "Standard Arabic"],
  ["हिन्दी", "Hindi"],
  ["Bahasa Indonesia", "Standard Indonesian"],
  ["Panjabi", "Eastern Panjabi"],
  ["urd", "Urdu"],
  ["Persian", "Iranian Persian"],
  ["Urdu", "Urdu"],
  ["German", "German"],
  ["French", "French"],
  ["Spanish", "Spanish"],
];
for (const [q, want] of cases) {
  const hits = await window.LINGUA_search(q, 9);
  ok(hits.length && hits[0][1] === want, `search "${q}" top hit is ${want} (got ${hits.length ? hits[0][1] : "none"})`);
}
const qs = await window.LINGUA_search("Quechua", 9);
ok(qs.length && qs[0][1].includes("Quechua"), "search Quechua returns varieties");
const qsim = await window.LINGUA_search("Quechua simi", 9);
ok(qsim.length > 0, "search 'Quechua simi' returns varieties via token match");

console.log(`\nLINGUA search tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
