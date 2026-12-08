# Launch chain owed — LINGUA (built 8 Dec 2026, repo-complete, NOT live)

All steps need the owner's signed-in Chrome / fleet accounts, per the
standard fleet chain. Nothing here blocks the build; the site is
complete and verified locally (tests 21,457/21,457).

1. **GitHub repo** `imadu020/lingua` — create in the cloud browser
   (the fleet PAT cannot create repos), then push this repo (branch `main`).
2. **Cloudflare Pages** project `lingua` (legacy import flow,
   production branch `main`, framework None, build command EMPTY,
   output `/`) → confirms the live URL, assumed
   https://lingua.pages.dev. If the name is taken and a suffixed URL is
   issued instead, update `BASE` in build.py, rebuild, re-run tests,
   and re-push before continuing.
3. **IndexNow** — ping all sitemap URLs once live (key
   `718bf9ae5bede0245b5f648d85952e31`, key file already at repo root).
4. **GSC** — create property, verify, submit sitemap. (No verification
   meta is in the heads yet — add the account token to `head()` in
   build.py when the property is created, rebuild, push.)
5. **Bing** — add + verify, submit sitemap. (Same: add the msvalidate
   meta to `head()` when issued.)
6. **GA4** — create a property in account "Imad's Websites" (417567704),
   then add the gtag block to `head()` in build.py, rebuild, push.
7. **Adsterra** — register the site under its real live domain (step 2's
   confirmed URL; adult OFF; NO popunder/social bar) and collect:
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
