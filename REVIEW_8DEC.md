# LINGUA — Deep Review + Masterpiece Confirmation Pass (8 Dec 2026)

Programme item #26. LINGUA was built to the masterpiece standard on 8 Dec
but had never received the deep-review standard. Three review workers
(truth reconciliation, stranger walk + own-result, SEO + competitors)
audited the live site and the catalogue; every defect below was fixed at
the data/generator source and the whole catalogue rebuilt. Evidence files:
`~/workspace/lingua-review/worker-a-truth.md`, `worker-b-ux.md`,
`worker-c-seo-competitors.md`.

## Phase 1 — Deep review

### Inventory / truth (Worker A)
- Counts exact: 8,243 language pages, 4,879 family pages, 13,170 sitemap
  URLs; displayed totals true (8,243 languages, 244 countries, 1,175
  extinct, 4,197 endangered, all region and vanishing figures).
- Per-page facts: stratified sample of 60 language pages (10 per
  macroarea), ~480 field checks (name, speakers vs Wikidata, countries,
  family, AES, ISO, coordinates) — **0 mismatches, 0% error rate**.
- **Family data was wrong globally.** An off-by-one in `tools/ingest.py`
  (`path[-2]` instead of `path[-1]`, and descendant counts taken over
  `path[:-1]`) falsified the baked family tree:
  - 4,045 of 4,879 families (82.9%) carried a false `language_count`,
    always understated (Atlantic-Congo 1,407 shown vs 1,409 true;
    Nivkh 0 shown vs 2 true).
  - 475 non-isolate languages appeared in no family's listing
    (e.g. Novial was listed by no family page at all).
  - 2,284 family pages falsely claimed "0 languages descend from this
    branch" (only 2 families truly have none).
  - `parent` was wrong for all 4,634 non-top families, so the branch
    tree was untraversable and "704 top-level families" was an artefact
    of the bug (true figure: 245). Region pages, which count from the
    language side, contradicted the family pages (Atlantic-Congo
    "1,408 in Africa" vs "1,407" total).

### Stranger walk + own-result (Worker B)
- **CRITICAL: the Languages hub was destroyed.** The letter group for
  names beginning with "/" (//Ani, //Gana, //Xegwi, /Gwi, /Xam) was
  written to `/languages///`, overwriting `/languages/` itself. The
  header nav link and the homepage "Browse all 8,243" button dead-ended
  on a 5-language page titled "Languages beginning with /" with a
  malformed canonical; the sitemap carried the same malformed URL.
- Search (20 real visitor queries): 13 pass, 2 partial, **5 fail** —
  "Farsi" → nothing; unaccented "Francais" → only "Francais Tirailleur"
  (French missed); "中文" → nothing; "Castilian" → nothing;
  "Quechua simi" → nothing. Causes: no alternate-name data anywhere,
  native names matched prefix-only, no diacritic folding, ISO substring
  noise. Native/endonym labels exist for only 1,090 of 8,243 languages
  (13%) in the source join — a data limit, stated honestly.
- Compare tool failed silently on no-match (no "no language matches"
  message; the main search box has one).
- Region pages presented worldwide speaker totals as regional
  ("English 753.4 million" under "The biggest voices of Africa").
- Ads: none wired (Adsterra keys are a console-chain item, CHAIN_OWED),
  but empty `.ad-slot` divs shipped on ~13,122 pages and removed
  themselves only after 4.5 s — a layout shift on every page, and no
  height reserve for future units.
- Mobile (CSS-level audit): tap targets under 44px — header nav ≈24px,
  brand ≈34px, `.cols a` ≈36px, breadcrumb links ≈25px, region chips
  ≈27px, footer nav ≈25px, `.btn.small` ≈40px. Inputs pass (≥16px);
  no whole-page horizontal overflow at 360/390/412.
- Silent failures: the globe swallowed fetch errors (dark disc, no
  explanation); My Languages could render blank if the index failed.
- Passes: all other sampled pages 200 with correct canonicals to
  https://lingua-5bq.pages.dev; a 40-link internal sample all 200;
  **CC BY attribution present on home, language, family and about
  surfaces** (footer credit + per-page source line with record code).

### SEO + competitors (Worker C)
- **Duplicate titles: 0. Duplicate descriptions: 0.** Missing
  titles/descriptions: 0. Canonical violations: 0 of 13,122 (all exactly
  self-referential). OG/Twitter complete on all 13,170 pages (one shared
  og:image). robots.txt correct.
- **H1 failure: 13,158 of 13,170 pages (99.91%) had no H1 at all** —
  language and family names rendered as `<div class="p-native">`.
- 23 language descriptions exceeded 160 chars (max 324), and the
  description template leaked a punctuation artefact
  ("vitality , 753.4 million speakers").
- Competitors: Ethnologue (7,170 living languages, 29th ed.) has been
  hard-paywalled since 2019 ($480/yr Essentials; free Starter summaries;
  LMIC residents get free Essentials). Glottolog 5.4 — LINGUA's own
  source — is free CC BY with 8,243 language-level records; WALS covers
  2,650 languages with 142 typological features, frozen. **The wedge
  "every language, free" holds, narrowly**: LINGUA's differentiation is
  experience (globe, plain language, compare/save) plus the Wikidata
  speaker join, not data exclusivity. The 8,243 figure includes extinct,
  sign, pidgin and other categories and must not be marketed as ~1,000
  more *living* languages than Ethnologue.
- Ranked gaps (ideas only): speaker-data completeness (LINGUA has a
  count for 1,696 of 8,243; Ethnologue is near-universal), per-language
  bibliography (Glottolog's 471k references), typology features,
  country pages (244 countries in data, only 6 macroarea pages),
  distribution maps vs a single point, editorial depth, dialect/alt-name
  data, data download/API, correction channel.

## Phase 2 — Fixes (all at source; full rebuild)

1. **Family truth** — `tools/ingest.py`: `parent`/`parent_family` now
   `path[-1]`; descendant counts now taken over the full `path`.
   Re-ran ingest (fully offline from `data-raw/`; every non-family
   figure byte-stable: 8,243 languages, AES and macro counts unchanged)
   and verified the rebaked data independently: families with wrong
   count/direct-listing/parent = **0 / 0 / 0**; unlisted non-isolate
   languages = **0**; Atlantic-Congo 1,409; Nivkh lists its 2 languages;
   families with 0 descendants = the true 2; top-level families = 245.
2. **Languages hub** — `build.py letter_slug()`: the "/" group now gets
   `/languages/symbols/`; the hub survives (verified: hub title, symbols
   card, symbols page lists exactly the 5 languages, all other letter
   groups — Ö, !, À, Ä, ' — keep their own pages); sitemap clean at
   13,170 URLs with no `///`.
3. **Breadcrumbs** — language and family pages used `path[:-1]`, hiding
   the immediate parent family from the trail; now the full path (Urdu
   now links its Hindi branch, which reciprocally lists it).
4. **H1** — language pages: the name line (or the portrait itself when
   no native name exists) is now the single H1; family pages: the family
   name is the H1. Verified across all 13,122 catalogue pages: exactly
   one H1 each.
5. **Descriptions** — rebuilt construction removes the " ," artefact
   (0 occurrences in a full-catalogue scan) and caps length at 160
   (longest now exactly 160; was 324).
6. **Search** — `assets/js/site.js` rewritten matching: diacritic
   folding, exact-name/native tier above prefix tiers (so "Français"
   tops French, not Francais Tirailleur), native substring matching,
   multi-token AND matching ("Quechua simi" now returns varieties), a
   small factual alias map for names the datasets don't carry
   (Farsi→Iranian Persian, Castilian→Spanish, Cantonese→Yue Chinese,
   中文/普通话/汉语→Mandarin Chinese), and exact ISO/code matches ranked
   first ("urd" → Urdu first). Verified by loading the real site.js in
   Node against the real index: **20/20 queries pass** (was 13/20).
   Compare now shows a "No language matches" message; the globe and
   My Languages now say so when their data cannot load.
7. **Region honesty** — "biggest voices" lists now state they are
   ranked by worldwide speaker totals, because the datasets publish one
   global count per language, not a regional split.
8. **Ads** — unfilled slots now never render (`display:none` until
   `filled`), so the 4.5 s self-removal shift is gone; filled slots
   reserve their unit heights (118px top, 278px bottom/in-content).
   No keys exist yet — wiring remains the CHAIN_OWED console item,
   exactly as before; no formats changed, nothing over content.
9. **Mobile** — tap targets raised to ≥44px by CSS arithmetic: header
   nav, brand (min-height 44px), `.cols a`, breadcrumb links, link
   chips, footer nav, `.btn.small`; `table.facts` header column narrows
   to 118px under 640px so values are not crushed at 360px. Inputs were
   already ≥16px; no horizontal overflow found. Verified CSS/code-level
   (no headless layout engine in this VM) — a rendered-device pass
   remains owner-browser-owed, as with sibling sites.
10. **Interface/animation** — unchanged identity (#FFC400 on near-black)
    and confirmed at standard: one motion approach, transitions killed
    under `prefers-reduced-motion`, globe honours reduced motion, the
    hero still opens with the working globe + search.

## Tests
- Existing suite: **21,457 / 21,457 pass** after rebuild.
- New `tests/search.test.mjs`: **20 / 20** (the real site.js, real index).
- New `tests/review8dec.test.mjs`: **14 / 14** — family aggregates vs
  paths (full, not sampled), hub/sitemap integrity, H1 and description
  samples.
- Total: **21,491 checks green.**

## Honest deferrals
- Speaker counts exist for only 20.6% of languages and endonym labels
  for 13% — limits of the open datasets; pages already say "not
  published" rather than guessing. Closing this is a data programme,
  not a fix.
- Ranked competitor gaps (bibliography, typology, country pages,
  distribution maps, data download) are recorded above, not built in
  this pass.
- Adsterra invoke keys remain unpasted (CHAIN_OWED console chain);
  slots are inert and shift-free until then.
- Rendered-device mobile pass and the owner's rendered-eye verdict
  remain the final acceptance tests, collected asynchronously.
