# Adsterra wiring — 10 Dec 2026 (CHAIN_OWED step 7, DONE)

Adsterra website **6268073** (lingua-5bq.pages.dev, Approved). Keys wired
into `assets/js/ads.js` `ADS_CONFIG` (full keys in
`~/workspace/adsterra-inventory/ADSTERRA_KEYS_9DEC.md`, site 51):

- `page-top` → Banner 728×90, placement 32774900, bauval.org
- `page-bottom` → Banner 300×250, placement 32774858, bauval.org
- `page-bottom` → Native Banner, placement 32774827, bauval.org
- `in-content` → the same 300×250 placement (per CHAIN_OWED step 7)
- Smartlink, placement 32774849 → `ADS_CONFIG.smartlink` + labelled footer
  "Sponsored" link (build.py `foot()` nav). LINGUA has no genuine downloads
  in v1, so `noteGenuineDownload()` stays unused, as recorded in CHAIN_OWED.

NO Popunder, NO Social Bar (fleet rule). Site rebuilt with `python3 build.py`;
the only page change is the footer Sponsored link.

Tests: atlas 21,457/21,457 (the one pre-wiring "smartlink empty" assertion
updated to assert the wired state) · review-8dec 14/14 · search 20/20.
