# Launch chain — LINGUA (built 8 Dec 2026; LIVE 8 Dec 2026)

Live URL: https://lingua-5bq.pages.dev (SUFFIXED — assigned by Cloudflare
Pages; BASE fixed to it in build.py + tests, rebuilt, tests 21,457/21,457).

Done:
1. ✅ **GitHub repo** `imadu020/lingua` — created, pushed branch `main`
   (BASE-fix commit 2527e6dc; ls-remote verified remote main == local HEAD).
2. ✅ **Cloudflare Pages** project `lingua` (production branch `main`,
   framework None, output `/`) → live at https://lingua-5bq.pages.dev.
   BASE in build.py updated from https://lingua.pages.dev to
   https://lingua-5bq.pages.dev, site rebuilt (13,170 URLs), tests
   re-run green before push. Live-verified: homepage 200 (title
   "LINGUA — Every Language on Earth | Hear the Earth Speak"),
   /language/stan1293/ 200, sitemap.xml 200 with 13,170 lingua-5bq URLs,
   robots.txt + IndexNow key file live.
3. ✅ **IndexNow** — submitted 8 Dec 2026 (homepage + representative
   sitemap URLs, 57 URLs; key `718bf9ae5bede0245b5f648d85952e31`,
   key file at repo root) → HTTP 202 Accepted.

Still owed:
4. **GSC** — create property, verify, submit sitemap. (No verification
   meta is in the heads yet — add the account token to `head()` in
   build.py when the property is created, rebuild, push.)
5. **Bing** — add + verify, submit sitemap. (Same: add the msvalidate
   meta to `head()` when issued.)
6. **GA4** — create a property in account "Imad's Websites" (417567704),
   then add the gtag block to `head()` in build.py, rebuild, push.
7. **Adsterra** — ✅ DONE 10 Dec 2026 (website 6268073; keys wired per
   ADS_WIRE_10DEC.md). Original step text kept below for the record:
   register the site under its real live domain
   (https://lingua-5bq.pages.dev; adult OFF; NO popunder/social bar) and collect:
   - 728×90 banner invoke key → `page-top` slot
   - 300×250 banner invoke key → `page-bottom` slot and the `in-content`
     slot (homepage) — they may share the key or use their own
   - Native banner invoke key + container id → `page-bottom` slot
   - Smartlink (direct link) URL → paste into the ONE constant
     `ADS_CONFIG.smartlink` in `assets/js/ads.js`, and add the labelled
     footer "Sponsored" link in build.py `foot()` with the same URL.
   Paste the invoke snippets into the matching commented placeholders in
   `assets/js/ads.js` `ADS_CONFIG.slots`, rebuild, push. NEVER invent keys.
   `noteGenuineDownload()` in ads.js is inert until the real Smartlink
   URL is pasted into that one constant. (LINGUA has no genuine
   downloads in v1, so the hook stays unused until a download exists.)
8. **WebMint hub card** — add LINGUA to webmintpk.pages.dev (colour
   #FFC400) and bump the hub service worker version.
9. **Sibling directories** — sibling sites add LINGUA to their fleet
   directories on their next rebuild (its own footer already links the
   WebMint hub family line plus FarWorlds and QuakeLive).
10. **Masterpiece launch moment** — this is the fleet's first
    Awwwards/Product-Hunt-shaped object: after the live URL is fixed,
    prepare the PH launch pack and consider an Awwwards submission
    (owner's call). Growth lane picks it up in the full-fleet rounds.
11. **Data refresh cadence** — Glottolog releases roughly annually:
    re-fetch the CLDF tables + Wikidata query (URLs in README.md),
    re-run `python3 tools/ingest.py`, `python3 build.py`,
    `node tests/atlas.test.mjs`, update the fetch date/counts in
    README.md and build.py outputs via meta.json, push.
