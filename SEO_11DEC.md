# LINGUA — Enhancement + SEO/Query Pass (11 Dec 2026)

Live: https://lingua-5bq.pages.dev · Repo: imadu020/lingua (main)
All completions agent-claimed, awaiting Imad's rendered-eye verdict.
Live GSC/Bing query data is PARKED (websites login unavailable) — this
pass used keyword/competitor research instead, stated honestly.

## Deep review findings (this pass)
- The atlas answered "find a language" well but could not answer the
  questions people actually search: most spoken languages, languages by
  country, extinct/sign languages, isolates. 244 countries sat in the
  data with only 6 region pages (ranked gap from REVIEW_8DEC).
- Stranger-test defect: Compare placeholder suggested "Livonian", which
  is not in the atlas — the example itself failed search. Fixed to Basque.
- Homepage meta description was 202 chars; titles were brand-first, not
  query-led; language pages did not link their countries; Compare
  pairings were unshareable; My Languages had no way to take the
  collection away (no own-result artefact).

## Keyword / competitor evidence (web research, 11 Dec)
- "how many languages in the world" / "most spoken languages" — ranked
  by Ethnologue-derived listicles (Magoosh, World Population Clock,
  infographic sites); Ethnologue itself paywalled. LINGUA's wedge:
  every language free, with the counting limits stated on-page.
- "largest language families" — Wikipedia (Glottolog 5.3 table:
  Atlantic-Congo 1,408) ranks; LINGUA now ranks its own 5.4 data.
- "how many endangered / extinct languages" — Glottolog-based articles
  (Geography Worlds, Access Multilingual) using the same AES data.
- "languages spoken in Pakistan" (and every country) — Wikipedia lists
  rank; LINGUA now has a data page per country (Pakistan: 83 languages
  in Glottolog vs Ethnologue's ~80 — different catalogues, stated).

## Built (all from the baked dataset; nothing invented)
- `/countries/` hub (all 244 ranked; PNG 890 first) + `/country/<slug>/`
  ×244: count, endangered/extinct, top families, biggest voices
  (worldwide-total caveat), full linked list, breadcrumb schema.
  Display names shorten official forms (United States, South Korea,
  DR Congo, Laos…); official form shown on the page.
- `/most-spoken/` — top 100 by published speaker count (Mandarin
  918M, English 753M…), ItemList schema, "Read this ranking honestly"
  section (counts exist for only 1,696 of 8,243; native/second-language
  mixing explained). No ranking promised beyond the published figures.
- `/extinct-languages/` (1,175), `/sign-languages/` (228),
  `/language-isolates/` (183) — full lists with honest framing.
- `/families/` retitled "Largest Language Families in the World,
  Ranked" + top-20 ranked table with atlas share.
- Query-led titles: home ("How Many Languages Are There? All 8,243…"),
  languages hub, vanishing ("Endangered Languages: How Many Are
  Dying?"), compare, every language page ("{Name} Language — Speakers,
  Family & Where It Is Spoken"), every family page (with language count).
- Homepage "questions everyone asks" answer cards linking the new
  pages; nav gains Countries + Most Spoken; footer gains Extinct /
  Sign / Isolates; language pages link country pages + "Compare X
  with…"; region pages list their countries ranked; FAQ +4 questions
  (most spoken, most-languages country, sign languages, isolates)
  with FAQ schema regenerated.
- Compare: shareable `/compare/?a=<code>&b=<code>` (restores pairing,
  syncs URL, copy-link button), preset pairings (Mandarin/English,
  Urdu/Hindi, Basque/English).
- My Languages: download collection as CSV (built on-device, exactly
  the saved rows; fires the existing genuine-download Smartlink hook
  once per session, as designed in CHAIN_OWED) + clear collection.
- Technical: theme-color, og:image:alt, twitter:image, sitemap
  lastmod, sitemap 13,170 → 13,419 URLs, no duplicates.
- Ads: `assets/js/ads.js` byte-untouched (0 diff lines); new pages use
  the standard page-top/page-bottom slots only; no popunder/social bar.
- Halal screen: language-atlas content only; nothing in the screened
  categories. Identity kept: #FFC400 starlight gold on near-black.

## Own-result verification (tests/seo11dec.test.mjs, 73/73)
Real site.js/compare.js run in Node against the real index:
"Urdu" → Urdu first; "Farsi" → Iranian Persian first; CSV export of a
saved [Urdu, Basque, bogus] collection = header + exactly the 2 real
rows with dataset-true fields; compare params round-trip. Counts on
every new page asserted against build-data.json (Pakistan, PNG,
extinct, sign, isolates, most-spoken order + exactly 100 rows).
Full suites: atlas 21,706/21,706 · review8dec 14/14 · search 20/20 ·
seo11dec 73/73.

## Top how-to queries for the tutorial-video lane
1. how many languages are there in the world
2. what is the most spoken language in the world
3. which country has the most languages
4. how many languages are spoken in Pakistan
5. how many endangered languages are there
(Also: largest language family in the world; how many sign languages
are there; what is a language isolate — Basque explained.)

## Deferrals (honest)
- GSC/Bing property + sitemap submission still owed (CHAIN_OWED 4–5);
  GA4 still owed (6); WebMint hub card (8). Login-dependent, parked.
- Speaker counts for 6,547 languages and endonyms for ~87% remain
  unpublished in open data — pages say so; not fixable by assertion.
- Rendered-device mobile pass + Imad's verdict remain the acceptance
  tests. Rank #1 is the aim, never promised.

## Ship record
- Commit `b5ad5ca8a` pushed to origin/main (ls-remote verified
  b5ad5ca8adb8aea36d3e355a8b36402b04fc2e43). Cloudflare Pages deployed;
  live-verified 200 with new titles/content on home, /countries/,
  /country/pakistan/ ("83 languages are listed as spoken in Pakistan"),
  /country/papua-new-guinea/, /most-spoken/, /extinct-languages/,
  /sign-languages/, /language-isolates/, /families/, /compare/,
  /language/urdu1245/, /vanishing/, /my-languages/; live sitemap
  carries 13,419 URLs.
- IndexNow: all 13,419 sitemap URLs submitted in 4 batches
  (254 new/hub first) → HTTP 200 on every batch.
