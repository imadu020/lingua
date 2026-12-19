# LINGUA — Every Language on Earth

A living atlas of the world's languages: a night globe constellated by
languages, descending globe → family → one language, whose page opens
with its native script as a full-screen typographic portrait. The point
of light is the single motif. Colour **#FFC400** (starlight gold) on
near-black. Static site for Cloudflare Pages; no build step at deploy
(build output is the repo root).

**Status: built 8 Dec 2026, repo-complete, NOT live.** Launch chain is
itemised in `CHAIN_OWED.md`.

## The numbers (all from the data, fetched 8 Dec 2026)

- **8,243 languages** published (Glottolog 5.4 catalogues 8,623
  language-level entries; 380 Bookkeeping artefacts excluded, stated on
  the Data Sources page)
- **4,879 family / subgroup pages**, 704 top-level families & groupings,
  183 language isolates
- **8,081 languages** carry homeland coordinates (the globe's lights)
- **1,696 languages** with a Wikidata speaker count, **1,090** with a
  Wikidata native name — everything else says "not published", never a guess
- 13,170 URLs in the sitemap; tests: `node tests/atlas.test.mjs` — 21,457 checks

## Data pipeline

```
# data-raw/ is gitignored; re-fetch:
#   Glottolog CLDF 5.4  — github.com/glottolog/glottolog-cldf  cldf/{languages,values,codes}.csv + cldf-metadata.json  (CC BY 4.0)
#   Wikidata SPARQL     — P220 (ISO 639-3) + P1098 (speakers) + P1705 (native label)  (CC0)
#   Natural Earth 110m land geojson (public domain); ISO-3166 country names (lukes dataset)
python3 tools/ingest.py       # -> assets/data/*.json + build-data.json
python3 tools/make_assets.py  # -> logo, favicons, OG image
python3 build.py              # -> the whole site
node tests/atlas.test.mjs
```

Licences: Glottolog **CC BY 4.0** (Hammarström, Forkel, Haspelmath &
Bank 2026, Glottolog 5.4, MPI-EVA) — credited on every page footer and
the Data Sources page. Wikidata **CC0**. Natural Earth public domain.

## Layout

- `build.py` — generator (BASE URL lives here; fix after Pages assigns
  the real URL, then rebuild)
- `tools/ingest.py` — dataset → baked JSON
- `assets/data/` — `index.json` (compact runtime index), `land.json`
  (dotted-globe land), `meta.json`
- `assets/js/globe.js` — canvas orthographic globe (no tiles, no WebGL)
- `assets/js/site.js` — lazy search, My Languages (localStorage)
- `assets/js/compare.js`, `assets/js/ads.js` (fleet ad pattern, keys empty)
- `language/<glottocode>/`, `family/<glottocode>/`, `region/`, `languages/<letter>/`

## Learn-time guides (19 Dec 2026)
- How long does it take to learn a language? FSI hours calculator: https://lingua-5bq.pages.dev/how-long-to-learn-a-language/
- How many words to be conversational? https://lingua-5bq.pages.dev/how-many-words-to-be-conversational/
