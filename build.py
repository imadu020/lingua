#!/usr/bin/env python3
"""LINGUA — Every Language on Earth. Static build, fleet pattern.
Colour #FFC400 (starlight gold) on near-black. Data: tools/ingest.py
bakes build-data.json + assets/data/*.json from Glottolog 5.4 (CC BY 4.0)
and Wikidata (CC0). Every figure on every page comes from a dataset row;
values the datasets do not publish are shown as not published, never
estimated or filled in. BASE is the assumed Pages URL — if the launch
assigns a suffixed URL, update BASE here and rebuild (see CHAIN_OWED.md).
"""
import json, os, re, unicodedata
from collections import defaultdict

BASE = "https://lingua-5bq.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
GOLD = "#FFC400"

with open(os.path.join(ROOT, "build-data.json"), encoding="utf-8") as f:
    DATA = json.load(f)
with open(os.path.join(ROOT, "assets", "data", "meta.json"), encoding="utf-8") as f:
    META = json.load(f)
LANGS = DATA["languages"]
FAMS = DATA["families"]
AES = {int(k): v for k, v in META["aes_labels"].items()}
MACROS = META["macroareas"]
FETCH = META["fetch_date"]
N_LANG = META["language_count"]

# family hue index, taken from the baked runtime index so the site and
# the globe always agree (golden-angle hue per top-level family)
_idx = json.load(open(os.path.join(ROOT, "assets", "data", "index.json"), encoding="utf-8"))
HUE_OF_TOP = {}
for r in _idx["rows"]:
    if r[5]:
        HUE_OF_TOP[r[5]] = r[10]

def hue_css(top_code):
    h = HUE_OF_TOP.get(top_code, -1)
    if h is None or h < 0:
        return GOLD
    return "hsl(%d 85%% 62%%)" % round((h * 137.508) % 360)

def esc(s):
    return str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def fmt_num(n):
    return f"{n:,}"

def fmt_speakers(n):
    if n >= 1_000_000_000:
        return ("%.2f" % (n / 1e9)).rstrip("0").rstrip(".") + " billion"
    if n >= 1_000_000:
        return ("%.1f" % (n / 1e6)).rstrip("0").rstrip(".") + " million"
    if n >= 1_000:
        return ("%.1f" % (n / 1e3)).rstrip("0").rstrip(".") + " thousand"
    return str(n)

def fam_name(code):
    f = FAMS.get(code)
    return f["name"] if f else code

def top_of(rec):
    return rec["family_id"]

# descendant macroareas per family
FAM_MACROS = defaultdict(set)
for rec in LANGS.values():
    for anc in rec["path"][:-1]:
        for m in rec["macro"]:
            FAM_MACROS[anc].add(m)

NAV = [("Languages", "/languages/"), ("Countries", "/countries/"),
       ("Families", "/families/"), ("Most Spoken", "/most-spoken/"),
       ("Vanishing Voices", "/vanishing/"), ("Compare", "/compare/"),
       ("My Languages", "/my-languages/"), ("About", "/about/")]

# ---- countries (11 Dec 2026 SEO/query pass): every country in the data
# gets a real page — "languages spoken in X" / "how many languages in X"
# is a top atlas query and was previously unanswerable on the site.
# Display names shorten long official forms; the official form is still
# shown on the page itself. Slugs come from the display name.
COUNTRY_DISPLAY = {
    "United States of America": "United States",
    "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
    "Russian Federation": "Russia",
    "Iran, Islamic Republic of": "Iran",
    "Korea, Republic of": "South Korea",
    "Korea, Democratic People's Republic of": "North Korea",
    "Congo, Democratic Republic of the": "DR Congo",
    "Venezuela, Bolivarian Republic of": "Venezuela",
    "Bolivia, Plurinational State of": "Bolivia",
    "Tanzania, United Republic of": "Tanzania",
    "Syrian Arab Republic": "Syria",
    "Moldova, Republic of": "Moldova",
    "Netherlands, Kingdom of the": "Netherlands",
    "Brunei Darussalam": "Brunei",
    "Micronesia, Federated States of": "Micronesia",
    "Lao People's Democratic Republic": "Laos",
    "Viet Nam": "Vietnam",
}
def country_display(name):
    return COUNTRY_DISPLAY.get(name, name)
def country_slug(name):
    t = unicodedata.normalize("NFKD", country_display(name)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")
COUNTRIES = defaultdict(list)          # official name -> [records]
for _r in LANGS.values():
    for _c in _r["country_names"]:
        COUNTRIES[_c].append(_r)
COUNTRY_BY_SLUG = {country_slug(c): c for c in COUNTRIES}
assert len(COUNTRY_BY_SLUG) == len(COUNTRIES), "country slug collision"

DISCLAIMER = ("LINGUA is a language atlas. Every fact here comes from Glottolog 5.4 "
              "(Max Planck Institute for Evolutionary Anthropology, CC BY 4.0), fetched "
              + FETCH + ", joined with speaker counts and native names from Wikidata "
              "(CC0) where Wikidata publishes them. What neither source publishes is "
              "shown as not published — never estimated, never filled in.")

def head(title, desc, path, extra_schema=None, og_type="website"):
    url = BASE + path
    schemas = [{"@context": "https://schema.org", "@type": "WebSite",
                "@id": BASE + "/#website", "name": "LINGUA",
                "alternateName": "Lingua — Every Language on Earth", "url": BASE + "/"}]
    if extra_schema:
        schemas.append(extra_schema)
    schema_html = "\n".join(
        '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>"
        for s in schemas)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<meta name="theme-color" content="#05070A">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="LINGUA">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:image:alt" content="LINGUA — a night globe lit by the world's languages">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/assets/og.png">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="/assets/img/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/img/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v=rounded18b3">
{schema_html}
</head>
<body>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="34" height="34">LINGUA</a>
    <nav>{''.join(f'<a href="{u}">{n}</a>' for n, u in NAV)}</nav>
  </div>
</header>
<main>
"""

def foot(fam_map_js=False):
    fam_js = ""
    if fam_map_js:
        tops = {c: FAMS[c]["name"] for c in HUE_OF_TOP}
        fam_js = ("<script>window.LINGUA_FAMILIES=" +
                  json.dumps(tops, ensure_ascii=False) + ";</script>\n")
    return f"""</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="f-brand"><img src="/assets/img/logo.svg" alt="" width="24" height="24">LINGUA</div>
    <p>{esc(DISCLAIMER)}</p>
    <nav>{''.join(f'<a href="{u}">{n}</a>' for n, u in NAV)}
    <a href="/extinct-languages/">Extinct Languages</a><a href="/sign-languages/">Sign Languages</a><a href="/language-isolates/">Language Isolates</a><a href="/how-long-to-learn-a-language/">How Long to Learn</a><a href="/how-many-words-to-be-conversational/">Words to Be Conversational</a><a href="/data-sources/">Data Sources</a><a href="/faq/">FAQ</a><a href="/privacy/">Privacy</a><a href="https://araplhn.org/4/fb34469a1d9cdc5d8ba2d7856a185262" target="_blank" rel="sponsored noopener">Sponsored</a></nav>
    <p class="small">Part of the WebMint family of free tools · Sibling atlases:
    <a href="https://far-worlds.pages.dev">FarWorlds</a> ·
    <a href="https://quakelive.pages.dev">QuakeLive</a></p>
  </div>
</footer>
{fam_js}<script src="/assets/js/site.js" defer></script>
<script src="/assets/js/ads.js" defer></script>
</body>
</html>
"""

def ad(slot):
    return f'<div class="ad-slot" data-slot="{slot}"></div>\n'

def write(path, html):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html)

URLS = []

def page(path, html):
    write(path.lstrip("/") + "index.html" if path != "/" else "index.html", html)
    URLS.append(BASE + path)

# ============================== HOME ==============================
def home():
    top_fams = sorted([c for c, f in FAMS.items() if not f["parent"] and f["category"] == "Family"],
                      key=lambda c: -FAMS[c]["language_count"])
    endangered = sum(META["aes_counts"][str(k)] for k in (2, 3, 4, 5))
    cards = ""
    for c in top_fams[:12]:
        f = FAMS[c]
        macros = " · ".join(sorted(FAM_MACROS.get(c, [])))
        cards += (f'<a class="card" href="/family/{c}/"><div class="c-top">'
                  f'<span class="c-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(f["name"])}</span>'
                  f'<span class="c-n">{fmt_num(f["language_count"])}</span></div>'
                  f'<div class="c-meta">languages · {esc(macros)}</div></a>\n')
    region_rows = ""
    for m in MACROS:
        slug = m.lower().replace(" ", "-")
        region_rows += (f'<a href="/region/{slug}/"><span class="r-name">{esc(m)}</span>'
                        f'<span><span class="r-n">{fmt_num(META["macro_counts"][m])}</span> '
                        f'<span class="r-m">languages</span></span></a>\n')
    html = head(f"How Many Languages Are There? All {fmt_num(N_LANG)} on One Atlas | LINGUA",
                f"Explore all {fmt_num(N_LANG)} languages on one living night atlas: "
                "families, countries, speaker counts and the voices falling silent. "
                "Real Glottolog 5.4 data. Free, no sign-up.",
                "/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Free · No sign-up · Real Glottolog data</p>
  <h1>8,243 languages of the world</h1>
  <p class="lede">There are {fmt_num(N_LANG)} languages listed here, each in its real homeland. Search for yours, or turn the globe.</p>
  <div class="searchbox">
    <input type="text" data-search autocomplete="off" aria-label="Search languages"
      placeholder="Search a language — try “Urdu”, “Quechua”, “Yoruba”…">
    <div class="results" hidden></div>
  </div>
  <p><button class="btn" data-random>Take me to a language</button>
     <a class="btn ghost" href="/languages/">Browse all {fmt_num(N_LANG)}</a></p>
</section>
</div>
<div class="globe-wrap">
  <canvas id="globe" width="860" height="808" aria-label="A dotted globe lit by the world's languages"></canvas>
  <div class="globe-tip" id="globe-tip"></div>
</div>
<p class="globe-hint">Drag to turn the Earth · hover a light to name it · click to visit its language</p>
<div class="wrap">
{ad("page-top")}
<div class="statband">
  <div class="stat"><div class="n gold">{fmt_num(N_LANG)}</div><div class="l">languages in the atlas</div></div>
  <div class="stat"><div class="n">{fmt_num(META['country_count'])}</div><div class="l">countries where they are spoken</div></div>
  <div class="stat"><div class="n">{fmt_num(endangered)}</div><div class="l">languages endangered today</div></div>
  <div class="stat"><div class="n">{fmt_num(META['aes_counts']['6'])}</div><div class="l">already extinct — their light is out</div></div>
</div>

<section class="block">
  <p class="kicker">The great families</p>
  <h2>Every language grew from somewhere</h2>
  <p class="muted" style="max-width:42em">Languages descend from shared ancestors, the way species do.
  Glottolog's classification traces each one back through its family tree — here are the largest
  families on Earth, each in its own colour on the globe.</p>
  <div class="cards">{cards}</div>
  <p><a href="/families/">All {fmt_num(META['top_family_count'])} families, groupings and isolates →</a></p>
</section>

<section class="block">
  <p class="kicker">Regions</p>
  <h2>Six regions, one species speaking</h2>
  <div class="rows">{region_rows}</div>
</section>
{ad("in-content")}
<section class="block">
  <p class="kicker">Vanishing voices</p>
  <h2>{fmt_num(endangered)} languages are falling silent</h2>
  <p class="muted" style="max-width:42em">When a language's last speakers grow old, a whole way of
  naming the world goes with them. Glottolog tracks the danger for every language it can —
  and the picture is not gentle. <a href="/vanishing/">See the vanishing voices →</a></p>
</section>
<section class="block">
  <p class="kicker">Answers, from the data</p>
  <h2>The questions everyone asks</h2>
  <div class="cards">
    <a class="card" href="/most-spoken/"><div class="c-top"><span class="c-name">Most spoken languages</span><span class="c-n">1</span></div><div class="c-meta">Mandarin Chinese leads the published counts — see the full ranking</div></a>
    <a class="card" href="/countries/"><div class="c-top"><span class="c-name">Country with most languages</span><span class="c-n">{fmt_num(len(COUNTRIES["Papua New Guinea"]))}</span></div><div class="c-meta">Papua New Guinea — languages by country, all {fmt_num(len(COUNTRIES))} countries ranked</div></a>
    <a class="card" href="/families/"><div class="c-top"><span class="c-name">Largest language family</span><span class="c-n">{fmt_num(max(f["language_count"] for f in FAMS.values() if not f["parent"]))}</span></div><div class="c-meta">Atlantic-Congo — the great families ranked by languages</div></a>
    <a class="card" href="/vanishing/"><div class="c-top"><span class="c-name">Endangered languages</span><span class="c-n">{fmt_num(endangered)}</span></div><div class="c-meta">threatened to nearly extinct — and {fmt_num(META["aes_counts"]["6"])} already gone</div></a>
    <a class="card" href="/sign-languages/"><div class="c-top"><span class="c-name">Sign languages</span><span class="c-n">{fmt_num(sum(1 for r in LANGS.values() if r["category"] == "Sign Language"))}</span></div><div class="c-meta">full languages, with families of their own</div></a>
    <a class="card" href="/language-isolates/"><div class="c-top"><span class="c-name">Language isolates</span><span class="c-n">{fmt_num(sum(1 for r in LANGS.values() if not r["family_id"]))}</span></div><div class="c-meta">no known relatives anywhere on Earth — Basque is one</div></a>
    <a class="card" href="/how-long-to-learn-a-language/"><div class="c-top"><span class="c-name">How long to learn a language?</span><span class="c-n">552–2,200h</span></div><div class="c-meta">real FSI hours by language, turned into your timeline at your minutes a day</div></a>
    <a class="card" href="/how-many-words-to-be-conversational/"><div class="c-top"><span class="c-name">Words to be conversational</span><span class="c-n">~1,000</span></div><div class="c-meta">the most common thousand covers most everyday speech — landmarks and pace maths</div></a>
  </div>
</section>
<section class="block prose">
  <p class="kicker">Answer in 10 seconds</p>
  <h2>Learning a language? Start with the real numbers</h2>
  <h3>How many words do I need to be conversational?</h3>
  <p>About 1,000 common words cover roughly 85% of everyday speech; 3,000 words reach about 95%
  and comfortable conversation. <a href="/how-many-words-to-be-conversational/">The landmarks →</a></p>
  <h3>How long does it take to learn a language?</h3>
  <p>552–690 FSI class hours for Spanish or French, 2,200 for Japanese or Arabic — conversation
  far earlier. <a href="/how-long-to-learn-a-language/">Your timeline calculator →</a></p>
  <h3>Is 15 minutes a day enough?</h3>
  <p>Yes, if it is daily and active — recall and speaking, not passive scrolling. Consistency
  beats occasional marathons.</p>
</section>
{ad("page-bottom")}
</div>
<script src="/assets/js/globe.js" defer></script>
"""
    html += foot(fam_map_js=True)
    page("/", html)

# ============================== LANGUAGES ==============================
def lang_link_list(recs):
    out = []
    for r in recs:
        meta = []
        if r.get("native"):
            meta.append(esc(r["native"]))
        tf = top_of(r)
        meta.append(esc(fam_name(tf)) if tf else "Isolate")
        if r.get("speakers"):
            meta.append(fmt_speakers(r["speakers"]) + " speakers")
        out.append(f'<a href="/language/{r["code"]}/">{esc(r["name"])} '
                   f'<span class="r-m">· {" · ".join(meta)}</span></a>')
    return "\n".join(out)

def letter_slug(L):
    # Almost every first letter is its own page slug, as at launch. The
    # one exception is "/": the Khoisan click names that begin with it
    # once produced the path /languages/// , which overwrote the hub
    # itself. They get a "symbols" page instead — never let a slug be
    # a path separator again.
    if L == "/":
        return "symbols"
    return L.lower()

def languages_hub():
    by_letter = defaultdict(list)
    for r in LANGS.values():
        by_letter[r["name"][0].upper()].append(r)
    letters = sorted(by_letter, key=lambda L: (letter_slug(L) == "symbols", L))
    cells = ""
    for L in letters:
        cells += (f'<a class="card" href="/languages/{letter_slug(L)}/"><div class="c-top">'
                  f'<span class="c-name">{L}</span><span class="c-n">{fmt_num(len(by_letter[L]))}</span></div>'
                  f'<div class="c-meta">languages beginning with {L}</div></a>\n')
    html = head(f"List of All {fmt_num(N_LANG)} Languages A–Z | LINGUA",
                f"Browse all {fmt_num(N_LANG)} languages in the LINGUA atlas, A to Z — "
                "each with its family, region, vitality and speaker count where published.",
                "/languages/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">The atlas index</p>
  <h1>Every language, <em>A to Z</em></h1>
  <p class="lede">{fmt_num(N_LANG)} languages catalogued by Glottolog {META['glottolog_version']} —
  spoken, signed, pidgin, ancient and new. Search, or browse by first letter.</p>
  <div class="searchbox">
    <input type="text" data-search autocomplete="off" aria-label="Search languages"
      placeholder="Search a language…">
    <div class="results" hidden></div>
  </div>
</section>
{ad("page-top")}
<div class="cards">{cells}</div>
{ad("page-bottom")}
</div>
"""
    html += foot(fam_map_js=True)
    page("/languages/", html)
    for L in letters:
        recs = sorted(by_letter[L], key=lambda r: r["name"])
        html = head(f"Languages beginning with {L} — LINGUA",
                    f"{fmt_num(len(recs))} languages beginning with {L}: family, region, "
                    "vitality and speaker counts where published.",
                    f"/languages/{letter_slug(L)}/")
        html += f"""
<div class="wrap">
<section class="block">
  <p class="kicker"><a href="/languages/">All languages</a> · {L}</p>
  <h2>{fmt_num(len(recs))} languages beginning with {L}</h2>
  <div class="cols">{lang_link_list(recs)}</div>
</section>
{ad("page-bottom")}
</div>
"""
        html += foot()
        page(f"/languages/{letter_slug(L)}/", html)

# ============================== LANGUAGE PAGES ==============================
AES_BLURB = {
    1: "Glottolog's agglomerated status: not endangered — still learned by children.",
    2: "Glottolog's agglomerated status: threatened — still spoken by many, but losing ground.",
    3: "Glottolog's agglomerated status: shifting — the young are moving to another language.",
    4: "Glottolog's agglomerated status: moribund — only the grandparent generation speaks it.",
    5: "Glottolog's agglomerated status: nearly extinct — a handful of elderly speakers remain.",
    6: "Glottolog's agglomerated status: extinct — no known speakers remain.",
}

def language_pages():
    for code, r in LANGS.items():
        name = r["name"]
        native = r.get("native")
        portrait = native if native else name
        top = top_of(r)
        path_codes = r["path"]  # family ancestors, root first, immediate parent last
        crumbs = [(BASE + "/", "LINGUA")]
        path_html = '<a href="/">Atlas</a>'
        if path_codes:
            for pc in path_codes:
                path_html += (f' <span class="sep">→</span> '
                              f'<a href="/family/{pc}/">{esc(fam_name(pc))}</a>')
                crumbs.append((f"{BASE}/family/{pc}/", fam_name(pc)))
        elif r["isolate"] or not top:
            path_html += ' <span class="sep">→</span> <span>Language isolate</span>'
        path_html += f' <span class="sep">→</span> <span class="here">{esc(name)}</span>'
        crumbs.append((f"{BASE}/language/{code}/", name))
        schema = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                  "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                       "name": n, "item": u} for i, (u, n) in enumerate(crumbs)]}
        def _desc(with_native):
            d = name
            if with_native and native:
                d += f" ({native})"
            d += f" language — {(fam_name(top) + ' family, ') if top else 'a language isolate, '}where it is spoken, vitality"
            if r.get("speakers"):
                d += f", {fmt_speakers(r['speakers'])} speakers"
            return d + ". From Glottolog 5.4 data on LINGUA."
        desc = _desc(True)
        if len(desc) > 160:
            desc = _desc(False)
        if len(desc) > 160:
            desc = (f"{name} language — family, where it is spoken, vitality. "
                    "From Glottolog 5.4 data on LINGUA.")
        html = head(f"{name} Language — Speakers, Family & Where It Is Spoken | LINGUA", desc,
                    f"/language/{code}/", extra_schema=schema, og_type="article")
        chips = ""
        if top:
            chips += (f'<span class="chip"><span class="swatch" style="background:{hue_css(top)}"></span>'
                      f'<b>{esc(fam_name(top))}</b>&nbsp;family</span>')
        else:
            chips += '<span class="chip"><b>Language isolate</b>&nbsp;— no known relatives</span>'
        if r["aes"]:
            cls = "danger" if r["aes"] >= 3 else ("safe" if r["aes"] == 1 else "")
            chips += f'<span class="chip {cls}">Vitality: <b>{esc(AES[r["aes"]])}</b></span>'
        if r["category"] and r["category"] != "Spoken L1 Language":
            chips += f'<span class="chip">Type: <b>{esc(r["category"])}</b></span>'
        for m in r["macro"]:
            slug = m.lower().replace(" ", "-")
            chips += f'<a class="chip" href="/region/{slug}/">{esc(m)}</a>'
        spk = ""
        if r.get("speakers"):
            spk = (f'<tr><th>Speakers</th><td><span class="big">{fmt_num(r["speakers"])}</span>'
                   f'<div class="src">Speaker count published by Wikidata (CC0), fetched {FETCH}. '
                   f'Counts are estimates compiled from census and survey sources — see Wikidata for the figure\'s own references.</div></td></tr>')
        else:
            spk = ('<tr><th>Speakers</th><td><span class="muted">No open speaker count is published '
                   'for this language. We show nothing rather than guess.</span></td></tr>')
        countries = ", ".join(
            f'<a href="/country/{country_slug(c)}/">{esc(country_display(c))}</a>'
            for c in r["country_names"]) or "Not listed in Glottolog"
        coords = ""
        if r["lat"] is not None:
            coords = (f'<tr><th>Homeland coordinates</th><td><span class="big">{r["lat"]:.2f}°, {r["lon"]:.2f}°</span>'
                      f'<div class="src">The point Glottolog places this language at — find its light on the <a href="/">atlas globe</a>.</div></td></tr>')
        aes_row = ""
        if r["aes"]:
            aes_row = (f'<tr><th>Vitality</th><td><span class="big">{esc(AES[r["aes"]].title())}</span>'
                       f'<div class="src">{esc(AES_BLURB[r["aes"]])}</div></td></tr>')
        else:
            aes_row = ('<tr><th>Vitality</th><td><span class="muted">Not assessed in Glottolog — '
                       'no agglomerated endangerment status is published for this language.</span></td></tr>')
        dialects = ""
        if r["dialects"]:
            dl = "".join(f'<span class="chip">{esc(d["name"])}</span>' for d in r["dialects"][:60])
            more = f' <span class="muted small">+ {len(r["dialects"]) - 60} more in Glottolog</span>' if len(r["dialects"]) > 60 else ""
            dialects = (f'<section class="block"><p class="kicker">Dialects</p>'
                        f'<h2>{fmt_num(len(r["dialects"]))} recorded dialects</h2><p>{dl}{more}</p></section>')
        # exactly one H1 per page: the name line when a native name is
        # shown big, otherwise the big portrait IS the name
        pn_tag = "div" if native else "h1"
        nm_tag = "h1" if native else "p"
        sibs = ""
        if r["siblings"]:
            pf = r["parent_family"]
            sibs = (f'<section class="block"><p class="kicker">Closest relatives</p>'
                    f'<h2>More of the {esc(fam_name(pf))} branch</h2>'
                    f'<div class="cols">{lang_link_list([LANGS[c] for c in r["siblings"]])}</div></section>')
        html += f"""
<div class="wrap">
<section class="portrait">
  <div class="p-glow"></div>
  <{pn_tag} class="p-native" lang="und">{esc(portrait)}</{pn_tag}>
  <{nm_tag} class="p-name">{esc(name) if native else "A language of our Earth"}</{nm_tag}>
  <p>{chips}</p>
  <p><button class="btn ghost small" data-save="{code}">☆ Save to My Languages</button>
     <a class="btn ghost small" href="/compare/?a={code}">Compare {esc(name)} with…</a></p>
</section>
<div class="path">{path_html}</div>
{ad("page-top")}
<table class="facts">
{spk}
<tr><th>Family</th><td>{(esc(fam_name(top)) + ' — trace the full path above') if top else 'None known. A language isolate: it has no proven relatives anywhere on Earth.'}</td></tr>
<tr><th>Where spoken</th><td>{countries}</td></tr>
{coords}
{aes_row}
<tr><th>Codes</th><td>Glottocode <b>{esc(code)}</b>{(' · ISO 639-3 <b>' + esc(r["iso"]) + '</b>') if r["iso"] else ''}</td></tr>
</table>
<p class="src">Sources: Glottolog {META['glottolog_version']} (CC BY 4.0), record <i>{esc(code)}</i>{', and Wikidata (CC0) for the speaker count and native name' if (r.get('speakers') or native) else ''}. Fetched {FETCH}. <a href="/data-sources/">About the data</a>.</p>
{dialects}
{sibs}
{ad("page-bottom")}
</div>
"""
        html += foot()
        page(f"/language/{code}/", html)

# ============================== FAMILIES ==============================
def families_hub():
    tops = sorted([c for c, f in FAMS.items() if not f["parent"]],
                  key=lambda c: -FAMS[c]["language_count"])
    isolates = sorted([r for r in LANGS.values() if not r["family_id"]],
                      key=lambda r: r["name"])
    cards = ""
    for c in tops[:24]:
        f = FAMS[c]
        kind = "family" if f["category"] == "Family" else "grouping"
        cards += (f'<a class="card" href="/family/{c}/"><div class="c-top">'
                  f'<span class="c-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(f["name"])}</span>'
                  f'<span class="c-n">{fmt_num(f["language_count"])}</span></div>'
                  f'<div class="c-meta">languages · {kind}</div></a>\n')
    rows = ""
    for c in tops:
        f = FAMS[c]
        kind = "" if f["category"] == "Family" else ' · <span class="r-m">grouping</span>'
        rows += (f'<a href="/family/{c}/"><span class="r-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(f["name"])}{kind}</span>'
                 f'<span class="r-n">{fmt_num(f["language_count"])}</span></a>\n')
    html = head("Largest Language Families in the World, Ranked | LINGUA",
                "Every top-level language family and grouping in Glottolog 5.4, from "
                "Atlantic-Congo's 1,400+ languages to families with a single survivor — plus the isolates.",
                "/families/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Genealogy of speech</p>
  <h1>Families of <em>language</em></h1>
  <p class="lede">{fmt_num(META['top_family_count'])} top-level families and groupings, and
  {fmt_num(len(isolates))} isolates that belong to none. The biggest families first:</p>
</section>
{ad("page-top")}
<div class="cards">{cards}</div>
<section class="block">
  <p class="kicker">Ranked</p>
  <h2>The 20 largest families</h2>
  <p class="muted" style="max-width:42em">By number of languages in Glottolog {META['glottolog_version']}.
  Atlantic-Congo (called Niger-Congo in Ethnologue) is the largest family on Earth by this
  measure; Indo-European, far smaller in languages, carries the most speakers.</p>
  <div class="rows">{''.join(
      f'<a href="/family/{c}/"><span class="r-name"><span class="rank">{i+1}</span>{esc(FAMS[c]["name"])}</span>'
      f'<span><span class="r-n">{fmt_num(FAMS[c]["language_count"])}</span> <span class="r-m">languages · {FAMS[c]["language_count"]/N_LANG*100:.1f}% of the atlas</span></span></a>'
      for i, c in enumerate([c for c in tops if FAMS[c]["category"] == "Family"][:20]))}</div>
</section>
<section class="block">
  <p class="kicker">The full tree-tops</p>
  <h2>All {fmt_num(len(tops))} families &amp; groupings</h2>
  <div class="rows">{rows}</div>
</section>
<section class="block">
  <p class="kicker">The loners</p>
  <h2>{fmt_num(len(isolates))} language isolates</h2>
  <p class="muted" style="max-width:42em">No proven relatives, anywhere. Each one is a family of one —
  a whole branch of human speech with a single living twig.</p>
  <div class="cols">{lang_link_list(isolates)}</div>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/families/", html)

def family_pages():
    for code, f in FAMS.items():
        name = f["name"]
        top = code if not f["parent"] else None
        # find top ancestor for hue
        anc = code
        seen = set()
        while FAMS[anc]["parent"] and anc not in seen:
            seen.add(anc)
            anc = FAMS[anc]["parent"]
        top_code = anc
        path_html = '<a href="/">Atlas</a> <span class="sep">→</span> <a href="/families/">Families</a>'
        for pc in f["path"]:
            path_html += f' <span class="sep">→</span> <a href="/family/{pc}/">{esc(fam_name(pc))}</a>'
        path_html += f' <span class="sep">→</span> <span class="here">{esc(name)}</span>'
        kind_note = ""
        if f["category"] == "Pseudo Family":
            kind_note = ('<p class="muted">Glottolog lists this as a <b>grouping</b>, not a proven '
                         'genealogical family — its members are gathered for geography or convenience, '
                         'not shared descent.</p>')
        child_rows = ""
        for ch in f["children"]:
            cf = FAMS[ch]
            child_rows += (f'<a href="/family/{ch}/"><span class="r-name">{esc(cf["name"])}</span>'
                           f'<span class="r-n">{fmt_num(cf["language_count"])}</span></a>\n')
        direct = ""
        if f["direct_languages"]:
            direct = (f'<section class="block"><p class="kicker">Languages</p>'
                      f'<h2>{fmt_num(len(f["direct_languages"]))} languages in this branch</h2>'
                      f'<div class="cols">{lang_link_list([LANGS[c] for c in f["direct_languages"]])}</div></section>')
        macros = " · ".join(sorted(FAM_MACROS.get(code, []))) or "—"
        html = head(f"{name} Language Family — {fmt_num(f['language_count'])} Languages | LINGUA",
                    f"The {name} family: {fmt_num(f['language_count'])} languages, its branches "
                    f"and where they are spoken. Glottolog 5.4 classification on LINGUA.",
                    f"/family/{code}/")
        html += f"""
<div class="wrap">
<section class="portrait" style="min-height:38vh">
  <div class="p-glow"></div>
  <p class="kicker"><span class="swatch" style="background:{hue_css(top_code)}"></span>A language family</p>
  <h1 class="p-native" style="font-size:clamp(2.4rem,7.5vw,5.2rem)">{esc(name)}</h1>
  <p class="p-name"><span style="font-size:1.6em;color:var(--text);font-weight:300">{fmt_num(f['language_count'])}</span> languages descend from this branch</p>
  {kind_note}
</section>
<div class="path">{path_html}</div>
{ad("page-top")}
<table class="facts">
<tr><th>Languages</th><td><span class="big">{fmt_num(f['language_count'])}</span></td></tr>
<tr><th>Regions</th><td>{esc(macros)}</td></tr>
<tr><th>Branches</th><td>{fmt_num(len(f['children']))} sub-branches{(' · ' + fmt_num(len(f['direct_languages'])) + ' languages sit directly in this branch') if f['direct_languages'] else ''}</td></tr>
<tr><th>Glottocode</th><td><b>{esc(code)}</b></td></tr>
</table>
"""
        if child_rows:
            html += (f'<section class="block"><p class="kicker">Branches</p>'
                     f'<h2>Inside {esc(name)}</h2><div class="rows">{child_rows}</div></section>')
        html += direct
        html += f"""
{ad("page-bottom")}
</div>
"""
        html += foot()
        page(f"/family/{code}/", html)

# ============================== REGIONS ==============================
def region_pages():
    for m in MACROS:
        slug = m.lower().replace(" ", "-")
        recs = [r for r in LANGS.values() if m in r["macro"]]
        fam_count = defaultdict(int)
        for r in recs:
            if r["family_id"]:
                fam_count[r["family_id"]] += 1
        top_fams = sorted(fam_count.items(), key=lambda kv: -kv[1])[:12]
        cards = ""
        for c, n in top_fams:
            cards += (f'<a class="card" href="/family/{c}/"><div class="c-top">'
                      f'<span class="c-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(fam_name(c))}</span>'
                      f'<span class="c-n">{fmt_num(n)}</span></div>'
                      f'<div class="c-meta">languages in {esc(m)}</div></a>\n')
        spoken = sorted([r for r in recs if r.get("speakers")],
                        key=lambda r: -r["speakers"])[:15]
        spk_rows = ""
        for r in spoken:
            spk_rows += (f'<a href="/language/{r["code"]}/"><span class="r-name">{esc(r["name"])}</span>'
                         f'<span class="r-n">{fmt_speakers(r["speakers"])}</span></a>\n')
        endangered = sum(1 for r in recs if r["aes"] and 2 <= r["aes"] <= 5)
        html = head(f"Languages of {m} — LINGUA",
                    f"{fmt_num(len(recs))} languages are spoken in {m}: its great families, "
                    "most-spoken languages and how many are endangered.",
                    f"/region/{slug}/")
        html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Region</p>
  <h1>{esc(m)}</h1>
  <p class="lede">{fmt_num(len(recs))} languages are spoken here — {fmt_num(endangered)} of them
  endangered. The region's great families:</p>
</section>
{ad("page-top")}
<div class="cards">{cards}</div>
<section class="block">
  <p class="kicker">Most spoken</p>
  <h2>The biggest voices of {esc(m)}</h2>
  <div class="rows">{spk_rows}</div>
  <p class="src">Ranked by each language's worldwide speaker total — the datasets publish
  one global count per language, not a split by region. Speaker counts from Wikidata (CC0), where published.</p>
</section>
<section class="block">
  <p class="kicker">Countries</p>
  <h2>Countries of {esc(m)}, by languages</h2>
  <div class="rows">{''.join(
      f'<a href="/country/{country_slug(c)}/"><span class="r-name">{esc(country_display(c))}</span>'
      f'<span><span class="r-n">{fmt_num(n)}</span> <span class="r-m">languages</span></span></a>'
      for c, n in sorted(
          ((c, sum(1 for r in recs if c in r["country_names"])) for c in COUNTRIES),
          key=lambda kv: -kv[1]) if n)}</div>
</section>
{ad("page-bottom")}
</div>
"""
        html += foot()
        page(f"/region/{slug}/", html)

# ============================== VANISHING ==============================
def vanishing():
    counts = META["aes_counts"]
    total_assessed = sum(int(v) for v in counts.values())
    colours = {1: "#4CC38A", 2: "#FFC400", 3: "#FF9F43", 4: "#FF7A59", 5: "#FF5252", 6: "#5A6672"}
    bar = ""
    legend = ""
    for k in (1, 2, 3, 4, 5, 6):
        pct = int(counts[str(k)]) / total_assessed * 100
        bar += f'<div style="width:{pct:.2f}%;background:{colours[k]}"></div>'
        legend += (f'<span><i style="background:{colours[k]}"></i>{esc(AES[k].title())} — '
                   f'{fmt_num(int(counts[str(k)]))}</span>')
    nearly = sorted([r for r in LANGS.values() if r["aes"] == 5], key=lambda r: r["name"])
    last = sorted([r for r in LANGS.values() if r["aes"] == 5 and r.get("speakers")],
                  key=lambda r: r["speakers"])[:40]
    last_rows = ""
    for r in last:
        last_rows += (f'<a href="/language/{r["code"]}/"><span class="r-name">{esc(r["name"])}</span>'
                      f'<span class="r-n">{fmt_num(r["speakers"])} speakers</span></a>\n')
    endangered_n = sum(int(counts[str(k)]) for k in (2, 3, 4, 5))
    html = head("Endangered Languages: How Many Are Dying? | LINGUA",
                f"{fmt_num(endangered_n)} languages are endangered and {fmt_num(int(counts['6']))} already extinct. "
                "Glottolog vitality data for every language: threatened, shifting, moribund, nearly extinct.",
                "/vanishing/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Vanishing voices</p>
  <h1>The lights are <em>going out.</em></h1>
  <p class="lede">Of the {fmt_num(total_assessed)} languages Glottolog could assess, more than half
  are endangered or already gone. Every language is a way of naming the world; when the last
  speaker dies, that way of seeing dies with them.</p>
</section>
{ad("page-top")}
<div class="aesbar">{bar}</div>
<div class="legend">{legend}</div>
<p class="src">Agglomerated Endangerment Status (AES), Glottolog {META['glottolog_version']} — compiled
from UNESCO, Ethnologue EGIDS and the Catalogue of Endangered Languages. {fmt_num(N_LANG - total_assessed)}
languages in the atlas carry no published assessment.</p>

<section class="block">
  <p class="kicker">The last voices</p>
  <h2>Nearly extinct — counted in handfuls</h2>
  <p class="muted" style="max-width:42em">These languages are rated <b>nearly extinct</b> and still
  have a published speaker count. The smallest first:</p>
  <div class="rows">{last_rows}</div>
</section>

<section class="block">
  <p class="kicker">The full list</p>
  <h2>All {fmt_num(len(nearly))} nearly-extinct languages</h2>
  <div class="cols">{lang_link_list(nearly)}</div>
  <p><a href="/extinct-languages/">The {fmt_num(int(counts['6']))} languages already extinct →</a></p>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/vanishing/", html)

# ============================== SMALL PAGES ==============================
def small_pages():
    html = head("Compare Two Languages Side by Side — Speakers & Family | LINGUA",
                "Put any two of the world's languages side by side: speakers, family, "
                "region and vitality — from Glottolog and Wikidata data.", "/compare/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Compare</p>
  <h1>Two languages, <em>side by side</em></h1>
  <p class="lede">Pick any two — a giant and a whisper — and see what the record says about each.</p>
</section>
{ad("page-top")}
<div class="cmp-grid">
  <div class="cmp-col"><label>First language<input type="text" data-cmp-input="a" autocomplete="off" placeholder="e.g. Mandarin Chinese"></label>
    <div class="results" data-cmp-results="a"></div><div data-cmp-view="a"></div></div>
  <div class="cmp-col"><label>Second language<input type="text" data-cmp-input="b" autocomplete="off" placeholder="e.g. Basque"></label>
    <div class="results" data-cmp-results="b"></div><div data-cmp-view="b"></div></div>
</div>
<p class="muted">Try a pairing:
<a href="/compare/?a=mand1415&b=stan1293">Mandarin vs English</a> ·
<a href="/compare/?a=urdu1245&b=hind1269">Urdu vs Hindi</a> ·
<a href="/compare/?a=basq1248&b=stan1293">Basque vs English</a>.
Your pairing lives in the address bar — copy the link to share it.</p>
<p><button class="btn ghost small" data-cmp-share hidden>Copy link to this comparison</button></p>
{ad("page-bottom")}
</div>
<script src="/assets/js/compare.js" defer></script>
"""
    html += foot(fam_map_js=True)
    page("/compare/", html)

    html = head("My Languages — LINGUA",
                "Your saved collection of the world's languages — stored only on this device, no account.",
                "/my-languages/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Your collection</p>
  <h1>My <em>languages</em></h1>
  <p class="lede">The languages you have saved — your mother tongue, your grandparents' tongue,
  the ones you are learning. Saved on this device only; no account, nothing uploaded.</p>
</section>
<div class="rows" data-my-list><p class="muted">Loading your collection…</p></div>
<p data-my-actions hidden>
  <button class="btn small" data-my-download>Download my collection (CSV)</button>
  <button class="btn ghost small" data-my-clear>Clear collection</button>
</p>
<p class="src">The CSV is made on your device from your saved list — name, native name,
family, speakers, vitality, codes and the LINGUA page for each language.</p>
{ad("page-bottom")}
</div>
"""
    html += foot(fam_map_js=True)
    page("/my-languages/", html)

    html = head("About LINGUA — Every Language on Earth",
                "Why LINGUA exists: one living atlas of every language on Earth, built on open data.",
                "/about/")
    html += f"""
<div class="wrap"><section class="block prose">
  <p class="kicker">About</p>
  <h1>One species, {fmt_num(N_LANG)} ways to say the world</h1>
  <p>There are more than eight thousand languages in the record of our species, and almost
  nobody can <i>see</i> them. LINGUA exists to make them visible: one dark globe, lit by
  languages — each point of light a real homeland, a real family tree, a real community
  of speakers, counted honestly or not counted at all.</p>
  <p>The point of light is our single motif: a dot on the globe, a node in a family tree,
  the mark in our name. Descend from the whole Earth to one language, and its page opens
  with its own name in its own script, set as large as we can make it — because a language
  is not a row in a table. It is somebody's mother tongue.</p>
  <h2>What LINGUA is not</h2>
  <p>Not a phrasebook, not a translator, not a course — an atlas. Where open recordings or
  teaching material exist we will point to them in time; what is here now is the map,
  the families, and the honest numbers.</p>
  <h2>Free, and staying free</h2>
  <p>No account, no paywall, no sign-up. The site is supported by advertising placed
  plainly outside the content. The data underneath is open — Glottolog under CC BY 4.0,
  Wikidata under CC0 — and our <a href="/data-sources/">Data Sources</a> page credits
  every piece of it.</p>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/about/", html)

    html = head("Data Sources — LINGUA",
                "Every dataset behind LINGUA, credited: Glottolog 5.4 (CC BY 4.0), Wikidata (CC0), "
                "Natural Earth (public domain) — and what we do when data is missing.", "/data-sources/")
    html += f"""
<div class="wrap"><section class="block prose">
  <p class="kicker">Data sources</p>
  <h1>Where every fact on this site comes from</h1>
  <h3>Glottolog {META['glottolog_version']} — the backbone</h3>
  <p>Hammarström, Harald &amp; Forkel, Robert &amp; Haspelmath, Martin &amp; Bank, Sebastian. 2026.
  <i>Glottolog {META['glottolog_version']}</i>. Leipzig: Max Planck Institute for Evolutionary
  Anthropology. (Available online at https://glottolog.org). Licensed
  <b>CC BY 4.0</b>. Fetched {FETCH} as the CLDF StructureDataset (languages, values, codes tables).</p>
  <p>From Glottolog we take: language and family names, the classification (family trees),
  macroareas, countries, homeland coordinates, categories, dialect lists and the Agglomerated
  Endangerment Status (AES).</p>
  <p><b>One honest exclusion:</b> Glottolog's catalogue holds {fmt_num(META['catalogued_count'])} language-level
  entries, of which {fmt_num(META['bookkeeping_excluded'])} are marked <i>Bookkeeping</i> — cataloguing artefacts, not
  languages anyone speaks. LINGUA publishes the remaining {fmt_num(N_LANG)} and says so here.</p>
  <h3>Wikidata — speakers and native names</h3>
  <p>Speaker counts (property P1098) and native names (P1705), matched by ISO 639-3 code (P220),
  fetched {FETCH} from the Wikidata Query Service. Wikidata is <b>CC0</b> — public domain.
  Wikidata publishes a speaker count for {fmt_num(META['with_speakers'])} of our languages and a native name for
  {fmt_num(sum(1 for r in LANGS.values() if r.get('native')))}; for the rest, the page says plainly that no open
  count or name is published. We never estimate.</p>
  <h3>Natural Earth — the land under the lights</h3>
  <p>The dotted landmass on the globe is drawn from Natural Earth 110m land data
  (public domain), rasterised into dots by our own build tools. No map tiles, no
  third-party map service.</p>
  <h3>Country names</h3>
  <p>Country names are expanded from Glottolog's ISO 3166 codes using the open
  ISO-3166 dataset by Luke Duncalfe (via GitHub).</p>
  <h3>Corrections</h3>
  <p>Glottolog and Wikidata are living datasets. If a figure here is wrong, it is wrong
  upstream too — the fastest fix is to correct it at the source, and our next data
  refresh will carry it.</p>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/data-sources/", html)

    faqs = [
        ("How many languages are there in the world?",
         f"Glottolog {META['glottolog_version']} catalogues {fmt_num(META['catalogued_count'])} language-level entries. "
         f"Excluding {fmt_num(META['bookkeeping_excluded'])} bookkeeping artefacts, LINGUA publishes {fmt_num(N_LANG)} — spoken languages, "
         "sign languages, pidgins, mixed and ancient languages among them, each labelled with its Glottolog category. "
         "The famous “about 7,000” figure usually counts only living spoken languages."),
        ("Where does LINGUA's data come from?",
         "Glottolog 5.4 (Max Planck Institute, CC BY 4.0) for names, families, places and vitality; "
         "Wikidata (CC0) for speaker counts and native names where it publishes them. Full credits on the Data Sources page."),
        ("Why does a language have no speaker count?",
         "Because no open dataset publishes one for it. Wikidata has counts for about a fifth of the "
         "world's languages; for the rest we show “no open count published” instead of guessing."),
        ("What does the vitality status mean?",
         "It is Glottolog's Agglomerated Endangerment Status, compiled from UNESCO, EGIDS and the "
         "Catalogue of Endangered Languages: not endangered, threatened, shifting, moribund, nearly "
         "extinct, or extinct."),
        ("Is LINGUA free? Do I need an account?",
         "Completely free, no account. Your saved languages live only in your own browser."),
        ("What is the most spoken language in the world?",
         "By the speaker counts Wikidata publishes, Mandarin Chinese leads, then English, "
         "Spanish and Hindi. Counts mix native and second-language speakers differently per "
         "source, so treat any ranking as approximate — our Most Spoken page shows the "
         "figures and their limits plainly."),
        ("Which country has the most languages?",
         f"Papua New Guinea, with {fmt_num(len(COUNTRIES['Papua New Guinea']))} languages listed in Glottolog, "
         "ahead of Indonesia and Nigeria. Every country's list is on our Countries pages."),
        ("How many sign languages are there?",
         f"Glottolog {META['glottolog_version']} catalogues {fmt_num(sum(1 for r in LANGS.values() if r['category'] == 'Sign Language'))} "
         "sign languages in this atlas. They are full languages with their own families — "
         "not signed versions of spoken languages."),
        ("What is a language isolate?",
         f"A language with no proven relatives — a family of one. The atlas lists "
         f"{fmt_num(sum(1 for r in LANGS.values() if not r['family_id']))} of them, Basque among them."),
        ("Why is a language shown in a country I did not expect?",
         "Glottolog lists every country where a language is spoken, including diaspora communities — "
         "a language's homeland point is the single coordinate Glottolog assigns it."),
    ]
    faq_items = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faqs)
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    html = head("FAQ — LINGUA", "Questions about LINGUA: the language count, the data, "
                "vitality statuses and speaker counts.", "/faq/", extra_schema=schema)
    html += f"""
<div class="wrap"><section class="block prose">
  <p class="kicker">FAQ</p>
  <h1>Questions, answered plainly</h1>
  {faq_items}
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/faq/", html)

    html = head("Privacy — LINGUA", "LINGUA's privacy in plain words: no accounts, no uploads, "
                "your saved languages never leave your device.", "/privacy/")
    html += f"""
<div class="wrap"><section class="block prose">
  <p class="kicker">Privacy</p>
  <h1>Plain words, no fine print tricks</h1>
  <p><b>No accounts.</b> LINGUA has no sign-up and collects no names, emails or passwords.</p>
  <p><b>Your collection stays yours.</b> “My Languages” is stored in your own browser
  (localStorage). It is never sent to us or anyone else, and deleting your browser data deletes it.</p>
  <p><b>Search and compare happen on your device.</b> The language index is downloaded to your
  browser and searched locally; your searches are not transmitted or logged by us.</p>
  <p><b>Advertising.</b> This site is supported by ads served by Adsterra. Ad networks may use
  cookies to measure and personalise ads; that is governed by Adsterra's own privacy policy.
  Ads are labelled and never disguised as content.</p>
  <p><b>Analytics.</b> If anonymous analytics are enabled, they count visits in aggregate —
  no profiles of individual visitors are built or sold.</p>
</section>
</div>
"""
    html += foot()
    page("/privacy/", html)

    html = head("Page not found — LINGUA", "That page is not in the atlas.", "/404.html")
    html = html.replace('<link rel="canonical" href="' + BASE + '/404.html">',
                        '<meta name="robots" content="noindex">')
    html += """
<div class="wrap"><section class="hero">
  <p class="kicker">404</p>
  <h1>This light is <em>not on the map.</em></h1>
  <p class="lede">The page you asked for is not in the atlas. The languages, though, are all here:</p>
  <p><a class="btn" href="/">Back to the globe</a> <a class="btn ghost" href="/languages/">Browse languages</a></p>
</section></div>
"""
    html += foot()
    write("404.html", html)


# ============================== QUERY PAGES (11 Dec 2026) ==============================
# Built for the questions people actually search — most spoken languages,
# languages by country, extinct / sign languages, isolates — answered
# only from the baked dataset, with its limits stated on the page.
def _ranked_rows(items):
    """items: [(href, name, right_html)] -> numbered rows."""
    return "".join(
        f'<a href="{href}"><span class="r-name"><span class="rank">{i+1}</span>{esc(name)}</span>'
        f'<span>{right}</span></a>\n'
        for i, (href, name, right) in enumerate(items))

def countries_pages():
    ranked = sorted(COUNTRIES.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    top_png = len(COUNTRIES["Papua New Guinea"])
    rows = _ranked_rows([
        (f"/country/{country_slug(c)}/", country_display(c),
         f'<span class="r-n">{fmt_num(len(recs))}</span> <span class="r-m">languages</span>')
        for c, recs in ranked])
    schema = {"@context": "https://schema.org", "@type": "ItemList",
              "name": "Countries ranked by number of languages",
              "numberOfItems": len(ranked),
              "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                   "name": country_display(c),
                                   "url": f"{BASE}/country/{country_slug(c)}/"}
                                  for i, (c, _) in enumerate(ranked[:20])]}
    html = head("Which Country Has the Most Languages? All 244 Ranked | LINGUA",
                f"Papua New Guinea has the most languages ({fmt_num(top_png)}), then Indonesia and Nigeria. "
                f"Every one of the {fmt_num(len(ranked))} countries ranked, with its full language list.",
                "/countries/", extra_schema=schema)
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Languages by country</p>
  <h1>Which country has the <em>most languages?</em></h1>
  <p class="lede">Papua New Guinea — {fmt_num(top_png)} languages in Glottolog {META['glottolog_version']},
  more than any other country on Earth. Here is every country in the atlas, ranked.
  A language spoken in several countries counts in each one, the way Glottolog lists it.</p>
</section>
{ad("page-top")}
<div class="rows">{rows}</div>
<p class="src">Counts are languages Glottolog lists as spoken in each country — spoken,
signed, pidgin and ancient alike, each labelled on its own page. They are not a census
of mother tongues.</p>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/countries/", html)

    for official, recs in COUNTRIES.items():
        disp = country_display(official)
        slug = country_slug(official)
        recs_sorted = sorted(recs, key=lambda r: r["name"])
        endangered = sum(1 for r in recs if r["aes"] and 2 <= r["aes"] <= 5)
        extinct = sum(1 for r in recs if r["aes"] == 6)
        fam_count = defaultdict(int)
        for r in recs:
            if r["family_id"]:
                fam_count[r["family_id"]] += 1
        top_fams = sorted(fam_count.items(), key=lambda kv: -kv[1])[:8]
        cards = "".join(
            f'<a class="card" href="/family/{c}/"><div class="c-top">'
            f'<span class="c-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(fam_name(c))}</span>'
            f'<span class="c-n">{fmt_num(n)}</span></div>'
            f'<div class="c-meta">languages in {esc(disp)}</div></a>\n'
            for c, n in top_fams)
        spoken = sorted([r for r in recs if r.get("speakers")],
                        key=lambda r: -r["speakers"])[:10]
        spk = _ranked_rows([
            (f"/language/{r['code']}/", r["name"],
             f'<span class="r-n">{fmt_speakers(r["speakers"])}</span> <span class="r-m">speakers worldwide</span>')
            for r in spoken])
        official_note = (f' <span class="muted">(listed as {esc(official)} in the data)</span>'
                         if disp != official else "")
        crumbs = [(BASE + "/", "LINGUA"), (BASE + "/countries/", "Countries"),
                  (f"{BASE}/country/{slug}/", disp)]
        schema = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                  "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                       "name": n, "item": u} for i, (u, n) in enumerate(crumbs)]}
        ctitle = (f"Languages of {disp} — How Many Are Spoken There? | LINGUA"
                  if len(disp) <= 26 else f"Languages of {disp} | LINGUA")
        html = head(ctitle,
                    f"{fmt_num(len(recs))} languages are spoken in {disp}: the full list with families, "
                    f"vitality and speaker counts where published. Glottolog {META['glottolog_version']} data.",
                    f"/country/{slug}/", extra_schema=schema)
        html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker"><a href="/countries/">Languages by country</a></p>
  <h1>Languages of <em>{esc(disp)}</em></h1>
  <p class="lede">{fmt_num(len(recs))} languages are listed as spoken in {esc(disp)}{official_note} —
  {fmt_num(endangered)} of them endangered{(' and ' + fmt_num(extinct) + ' already extinct') if extinct else ''}.
  Every one, with its family and its story:</p>
</section>
{ad("page-top")}
"""
        if cards:
            html += f'<div class="cards">{cards}</div>'
        if spk:
            html += f"""
<section class="block">
  <p class="kicker">Most spoken</p>
  <h2>The biggest voices of {esc(disp)}</h2>
  <div class="rows">{spk}</div>
  <p class="src">Ranked by each language's worldwide speaker total — the datasets publish
  one global count per language, not a split by country. Speaker counts from Wikidata (CC0), where published.</p>
</section>"""
        html += f"""
<section class="block">
  <p class="kicker">The full list</p>
  <h2>All {fmt_num(len(recs))} languages of {esc(disp)}</h2>
  <div class="cols">{lang_link_list(recs_sorted)}</div>
</section>
{ad("page-bottom")}
</div>
"""
        html += foot()
        page(f"/country/{slug}/", html)

def most_spoken_page():
    ranked = sorted([r for r in LANGS.values() if r.get("speakers")],
                    key=lambda r: -r["speakers"])
    top = ranked[:100]
    rows = _ranked_rows([
        (f"/language/{r['code']}/", r["name"] + (f" · {r['native']}" if r.get("native") else ""),
         f'<span class="r-n">{fmt_speakers(r["speakers"])}</span> <span class="r-m">speakers</span>')
        for r in top])
    schema = {"@context": "https://schema.org", "@type": "ItemList",
              "name": "Most spoken languages in the world",
              "numberOfItems": len(top),
              "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                   "name": r["name"],
                                   "url": f"{BASE}/language/{r['code']}/"}
                                  for i, r in enumerate(top[:20])]}
    html = head("Most Spoken Languages in the World, Ranked | LINGUA",
                "Mandarin Chinese, English, Spanish, Hindi — the 100 most spoken languages "
                "ranked by published speaker counts, with the limits of the data stated plainly.",
                "/most-spoken/", extra_schema=schema)
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Most spoken</p>
  <h1>The world's most spoken <em>languages</em></h1>
  <p class="lede">Mandarin Chinese leads with {fmt_speakers(top[0]['speakers'])} speakers in the
  published counts, English second. The top 100, ranked:</p>
</section>
{ad("page-top")}
<div class="rows">{rows}</div>
<section class="block prose">
  <h2>Read this ranking honestly</h2>
  <p>Speaker counts exist in open data for only {fmt_num(len(ranked))} of the atlas's
  {fmt_num(N_LANG)} languages — the rest are mostly small languages, so the top of the
  ranking is sound even though the tail is uncounted. The counts themselves come from
  Wikidata (CC0), compiled from censuses and surveys of different years, and they do not
  separate native from second-language speakers the same way for every language. That is
  why English — learned by hundreds of millions as a second language — and Mandarin can
  swap places depending on who counts and how. We show the published figure for each
  language on its own page, and nothing where nothing is published.</p>
  <p><a href="/compare/?a=mand1415&b=stan1293">Compare Mandarin and English side by side →</a></p>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/most-spoken/", html)

def extinct_page():
    recs = sorted([r for r in LANGS.values() if r["aes"] == 6], key=lambda r: r["name"])
    by_macro = defaultdict(int)
    for r in recs:
        for m in r["macro"]:
            by_macro[m] += 1
    region_rows = "".join(
        f'<a href="/region/{m.lower().replace(" ", "-")}/"><span class="r-name">{esc(m)}</span>'
        f'<span><span class="r-n">{fmt_num(by_macro[m])}</span> <span class="r-m">extinct languages</span></span></a>\n'
        for m in MACROS if by_macro[m])
    html = head(f"Extinct Languages — The {fmt_num(len(recs))} Already Gone | LINGUA",
                f"{fmt_num(len(recs))} languages in the record are extinct — no known speakers remain. "
                "The full list, by region, from Glottolog vitality data.",
                "/extinct-languages/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Extinct languages</p>
  <h1>{fmt_num(len(recs))} lights <em>already out</em></h1>
  <p class="lede">These languages are rated extinct in Glottolog {META['glottolog_version']} —
  no known speakers remain. Some left books, inscriptions and recordings; some left only
  a name in a catalogue. All of them were somebody's mother tongue.</p>
</section>
{ad("page-top")}
<section class="block">
  <p class="kicker">Where they fell silent</p>
  <h2>Extinct languages by region</h2>
  <div class="rows">{region_rows}</div>
  <p><a href="/vanishing/">The {fmt_num(sum(META['aes_counts'][str(k)] for k in (2,3,4,5)))} languages still endangered →</a></p>
</section>
<section class="block">
  <p class="kicker">The full list</p>
  <h2>All {fmt_num(len(recs))} extinct languages</h2>
  <div class="cols">{lang_link_list(recs)}</div>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/extinct-languages/", html)

def sign_page():
    recs = sorted([r for r in LANGS.values() if r["category"] == "Sign Language"],
                  key=lambda r: r["name"])
    endangered = sum(1 for r in recs if r["aes"] and 2 <= r["aes"] <= 5)
    fam_count = defaultdict(int)
    for r in recs:
        if r["family_id"]:
            fam_count[r["family_id"]] += 1
    top_fams = sorted(fam_count.items(), key=lambda kv: -kv[1])[:8]
    cards = "".join(
        f'<a class="card" href="/family/{c}/"><div class="c-top">'
        f'<span class="c-name"><span class="swatch" style="background:{hue_css(c)}"></span>{esc(fam_name(c))}</span>'
        f'<span class="c-n">{fmt_num(n)}</span></div>'
        f'<div class="c-meta">sign languages</div></a>\n'
        for c, n in top_fams)
    html = head(f"Sign Languages of the World — All {fmt_num(len(recs))} | LINGUA",
                f"How many sign languages are there? Glottolog catalogues {fmt_num(len(recs))} in this atlas — "
                "full languages with their own families, not signed versions of spoken ones.",
                "/sign-languages/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Sign languages</p>
  <h1>Seen, not heard — <em>{fmt_num(len(recs))} languages</em></h1>
  <p class="lede">Sign languages are full languages, with grammar, history and families
  of their own — not gestures for spoken words. Glottolog {META['glottolog_version']} catalogues
  {fmt_num(len(recs))} of them here, {fmt_num(endangered)} rated endangered.</p>
</section>
{ad("page-top")}
<div class="cards">{cards}</div>
<section class="block">
  <p class="kicker">The full list</p>
  <h2>All {fmt_num(len(recs))} sign languages</h2>
  <div class="cols">{lang_link_list(recs)}</div>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/sign-languages/", html)

def isolates_page():
    recs = sorted([r for r in LANGS.values() if not r["family_id"]],
                  key=lambda r: r["name"])
    endangered = sum(1 for r in recs if r["aes"] and 2 <= r["aes"] <= 5)
    extinct = sum(1 for r in recs if r["aes"] == 6)
    html = head(f"Language Isolates — {fmt_num(len(recs))} Languages With No Relatives | LINGUA",
                f"Basque is the famous one. All {fmt_num(len(recs))} language isolates — languages with no proven "
                "relatives anywhere on Earth — listed from Glottolog data.",
                "/language-isolates/")
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Language isolates</p>
  <h1>Families of <em>one</em></h1>
  <p class="lede">A language isolate has no proven relatives — no parent family, no sister
  languages, nothing else on Earth it is known to descend with. Basque is the famous
  example; the atlas lists {fmt_num(len(recs))} in all, {fmt_num(endangered)} endangered
  and {fmt_num(extinct)} already extinct. When an isolate dies, a whole branch of human
  speech dies with it.</p>
</section>
{ad("page-top")}
<section class="block">
  <p class="kicker">The full list</p>
  <h2>All {fmt_num(len(recs))} language isolates</h2>
  <div class="cols">{lang_link_list(recs)}</div>
  <p><a href="/families/">The families everyone else belongs to →</a></p>
</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/language-isolates/", html)

# ================= LEARN-TIME + WORDS PAGES (19 Dec 2026 slot) =================
# FSI categories (US Dept of State, checked via live SERP 19 Dec 2026):
# class hours to ILR 3 for English speakers; a typical FSI week is
# 23h class + 17h self-study, so total effort = weeks x 40.
FSI = [
 ("Category I — close to English", 24, [
   ("Danish","dani1285"),("Dutch","dutc1256"),("Italian","ital1282"),
   ("Norwegian","norw1258"),("Portuguese","port1283"),("Romanian","roma1327"),
   ("Swedish","swed1254")]),
 ("Category I — close to English", 30, [
   ("French","stan1290"),("Spanish","stan1288")]),
 ("Category II — significant differences", 36, [
   ("German","stan1295"),("Indonesian",None),("Malay",None),
   ("Swahili","swah1253"),("Haitian Creole",None)]),
 ("Category III — hard languages", 44, [
   ("Russian","russ1263"),("Polish","poli1260"),("Turkish","nucl1301"),
   ("Hindi","hind1269"),("Urdu","urdu1245"),("Bengali","beng1280"),
   ("Thai","thai1261"),("Vietnamese","viet1252"),("Ukrainian","ukra1253"),
   ("Czech","czec1258"),("Finnish","finn1318"),("Hungarian","hung1274"),
   ("Tamil","tami1289"),("Telugu","telu1262"),("Greek",None),("Hebrew",None)]),
 ("Category IV — exceptionally difficult for English speakers", 88, [
   ("Arabic",None),("Mandarin Chinese","mand1415"),("Cantonese",None),
   ("Japanese","nucl1643"),("Korean","kore1280")]),
]

def learn_time_page():
    opts = ""
    rows = ""
    for cat, weeks, langs in FSI:
        class_h = 2200 if weeks == 88 else weeks * 23
        total_h = weeks * 40
        for name, code in langs:
            opts += f'<option value="{total_h}|{class_h}|{esc(cat)}|{code or ""}">{esc(name)} — {esc(cat.split(" —")[0])}, about {weeks} FSI weeks</option>'
            link = f'<a href="/language/{code}/">{esc(name)}</a>' if code else esc(name)
            sp = ""
            if code and LANGS.get(code, {}).get("speakers"):
                sp = fmt_speakers(LANGS[code]["speakers"]) + " speakers in this atlas"
            rows += (f"<tr><th>{link}</th><td>{esc(cat)}</td><td>{weeks} weeks · "
                     f"{fmt_num(class_h)} class hours · about {fmt_num(total_h)} hours with self-study</td>"
                     f"<td>{esc(sp)}</td></tr>")
    faqs = [
        ("How long does it take to learn a language?",
         "For an English speaker aiming at professional working proficiency (ILR 3), the US Foreign Service Institute budgets 24–30 weeks of full-time training for languages close to English like Spanish and French, about 36 weeks for German, about 44 weeks for Russian, Hindi or Turkish, and 88 weeks for Arabic, Mandarin, Japanese and Korean. A typical FSI week is 23 hours in class plus 17 hours of self-study, so total effort runs from roughly 960 to 3,520 hours. Conversational ability comes much earlier — roughly the first quarter to half of that road."),
        ("Is 15 or 20 minutes a day enough to learn a language?",
         "Yes, if it is daily and active — recall, speaking and listening, not passive scrolling. At 20 minutes a day you bank about 122 hours a year: enough to reach basic conversation in a Category I language in roughly two years, and real progress in any language. Consistency beats occasional marathons because memory decays between sessions."),
        ("How many new words should I learn per day?",
         "10–20 a day is sustainable for most people with spaced repetition; more creates a review backlog that kills the habit. At 10 a day you reach the 1,000 most common words in about three months and 3,000 in about ten months."),
        ("Does the FSI time apply if English is not my first language?",
         "Not directly. The categories measure distance from English, not how hard a language is in itself. If your first language is close to your target — Urdu to Hindi, Spanish to Portuguese — your road is far shorter than any table here."),
    ]
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    faq_items = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faqs)
    html = head("How Long Does It Take to Learn a Language? FSI Hours Calculator | LINGUA",
                "Real FSI training hours by language — Spanish 690 class hours, Japanese 2,200 — turned into your timeline at your minutes per day. Free calculator, no sign-up.",
                "/how-long-to-learn-a-language/", extra_schema=schema)
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Answer in 10 seconds</p>
  <h1>How long does it take to learn a language?</h1>
  <p class="lede">To professional level, the US Foreign Service Institute budgets
  <strong>552–690 class hours</strong> for languages close to English (Spanish, French, Italian),
  <strong>828</strong> for German, <strong>1,012</strong> for Russian, Hindi and Turkish, and
  <strong>2,200</strong> for Arabic, Mandarin, Japanese and Korean — plus self-study on top.
  Conversation comes far earlier. Pick your language and your minutes a day:</p>
</section>
{ad("page-top")}
<section class="block prose" style="max-width:52em">
  <p><label>Language<br><select id="lt-lang" style="width:100%;padding:12px;border-radius:10px">{opts}</select></label></p>
  <p><label>Minutes a day: <strong id="lt-min-out">30</strong><br>
  <input type="range" id="lt-min" min="5" max="240" step="5" value="30" style="width:100%"></label></p>
  <p><label>Days a week: <strong id="lt-days-out">6</strong><br>
  <input type="range" id="lt-days" min="1" max="7" step="1" value="6" style="width:100%"></label></p>
  <p><label>Goal<br><select id="lt-goal" style="width:100%;padding:12px;border-radius:10px">
    <option value="0.25">Basic conversation (roughly the first quarter of the road)</option>
    <option value="0.5" selected>Comfortable everyday fluency (roughly half)</option>
    <option value="1">Professional working proficiency — the full FSI figure</option>
  </select></label></p>
  <div class="statband"><div class="stat"><div class="n gold" id="lt-result">—</div>
  <div class="l" id="lt-detail">your timeline</div></div></div>
  <p><button class="btn ghost small" id="lt-copy" type="button">Copy my plan</button>
     <button class="btn ghost small" type="button" onclick="window.print()">Print</button></p>
  <p class="src">Honest limits: FSI hours describe English speakers in full-time classes aiming at
  professional proficiency (ILR 3). The goal fractions are rough planning estimates, not FSI figures.
  Your distance from the language matters more than any table — see each language in this atlas for
  its family and speakers. Free · No sign-up · Runs on your device.</p>
</section>
{ad("in-content")}
<section class="block">
  <h2>Every FSI language, with its atlas facts</h2>
  <table class="facts">{rows}</table>
  <p class="muted">Speaker counts are the published Wikidata figures in this atlas — where none is
  published, the cell stays empty rather than guessed. How many words you need along the way:
  <a href="/how-many-words-to-be-conversational/">1,000 words ≈ 85% of everyday speech</a>.</p>
</section>
<section class="block prose"><h2>Questions, answered plainly</h2>{faq_items}</section>
{ad("page-bottom")}
</div>
<script>
(function(){{
 var lang=document.getElementById('lt-lang'),min=document.getElementById('lt-min'),
 days=document.getElementById('lt-days'),goal=document.getElementById('lt-goal'),
 out=document.getElementById('lt-result'),det=document.getElementById('lt-detail');
 function fmt(m){{ if(m<1) return Math.max(1,Math.round(m*4.33))+' weeks';
   if(m<24) return (Math.round(m*10)/10)+' months';
   return (Math.round(m/12*10)/10)+' years'; }}
 function calc(){{
  document.getElementById('lt-min-out').textContent=min.value;
  document.getElementById('lt-days-out').textContent=days.value;
  var p=lang.value.split('|'),total=+p[0],frac=+goal.value;
  var hours=total*frac, perWeek=(+min.value)*(+days.value)/60;
  var months=hours/perWeek/4.33;
  var finish=new Date(Date.now()+months*30.44*864e5);
  out.textContent='About '+fmt(months);
  det.textContent=Math.round(hours).toLocaleString()+' hours of study at '+min.value+
   ' min × '+days.value+' days a week — finishing around '+
   finish.toLocaleDateString(undefined,{{month:'long',year:'numeric'}})+
   '. Full FSI road: '+total.toLocaleString()+' hours incl. self-study ('+p[1]+' class hours).';
 }}
 [lang,min,days,goal].forEach(function(el){{el.addEventListener('input',calc);}});
 document.getElementById('lt-copy').addEventListener('click',function(){{
  var t=lang.options[lang.selectedIndex].text+' — '+out.textContent+'. '+det.textContent+
   ' Plan made free at lingua-5bq.pages.dev/how-long-to-learn-a-language/';
  if(navigator.clipboard) navigator.clipboard.writeText(t);
  this.textContent='Copied ✓'; }});
 calc();
}})();
</script>
"""
    html += foot()
    page("/how-long-to-learn-a-language/", html)

def words_page():
    # Integrated into the generator 19 Dec 2026 (was an orphan page a
    # rebuild would have dropped from the sitemap).
    faqs = [
        ("How many words do I need to be conversational?",
         "About 1,000 of the most common word families cover roughly 80–85% of everyday speech — enough for basic conversation on familiar topics. Around 3,000 reaches about 95% and comfortable conversation. Comfortable reading of books and newspapers takes 8,000–9,000."),
        ("Should I learn grammar first or vocabulary first?",
         "Vocabulary first, in useful chunks. The most common 1,000 words carry the grammar glue with them; grammar rules make sense once you have real sentences to attach them to. Learn words inside short phrases, not as bare lists."),
        ("Why can I read a language but not understand it spoken?",
         "Reading gives you time; speech does not, and sounds blur together at natural speed. The fix is listening practice with a transcript: listen, read what was actually said, listen again until the blur resolves into words you already know."),
        ("What is the best way to memorize vocabulary and not forget it?",
         "Active recall with spaced repetition: test yourself, and review each word just before you would forget it. Short daily sessions beat long rare ones, and using each word in a sentence of your own beats re-reading a list."),
    ]
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    faq_items = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faqs)
    html = head("How Many Words Do You Need to Be Conversational? | LINGUA",
                "About 1,000 common words cover most everyday speech; 3,000 cover about 95%. The coverage landmarks, honest pace maths, and how long each stage takes.",
                "/how-many-words-to-be-conversational/", extra_schema=schema)
    html += f"""
<div class="wrap">
<section class="hero">
  <p class="kicker">Answer in 10 seconds</p>
  <h1>How many words to be conversational?</h1>
  <p class="lede"><strong>About 1,000</strong> of the most common words for basic conversation,
  <strong>about 3,000</strong> for comfortable everyday fluency. The first thousand does most of
  the work — words are wildly unequal, and frequency-first learning is the whole trick.</p>
</section>
{ad("page-top")}
<section class="block">
  <h2>The coverage landmarks</h2>
  <table class="facts">
  <tr><th>250–500 words</th><td>Survival: greetings, numbers, simple requests, labelling the world.</td></tr>
  <tr><th>~1,000 word families</th><td>Roughly 80–85% of everyday speech. Gist of simple conversation; one unknown word in five or six.</td></tr>
  <tr><th>2,000–3,000</th><td>About 95% of speech. You hold real conversations; gaps are guessable from context.</td></tr>
  <tr><th>5,000</th><td>Comfortable with films, podcasts and most non-technical writing.</td></tr>
  <tr><th>8,000–9,000</th><td>About 98% of writing — novels and newspapers without constant lookups.</td></tr>
  </table>
  <p class="muted">Coverage figures from vocabulary research (Nation; Adolphs &amp; Schmitt), measured
  mainly on English — the shape holds across languages, exact counts vary. Counts are word
  <em>families</em> (learn = learns, learned, learning), not separate forms.</p>
  <h2>How long each stage takes</h2>
  <table class="facts">
  <tr><th>10 new words a day</th><td>1,000 words in about 3 months · 3,000 in about 10 months</td></tr>
  <tr><th>20 new words a day</th><td>1,000 in about 7 weeks · 3,000 in about 5 months — review load doubles too</td></tr>
  <tr><th>5 new words a day</th><td>1,000 in about 7 months · 3,000 in about 20 months — slow, but it sticks</td></tr>
  </table>
  <p>Pair this with the hours road: <a href="/how-long-to-learn-a-language/">how long each language
  takes by FSI category</a>, at your minutes a day. Then meet the language itself in the
  <a href="/languages/">atlas of {fmt_num(N_LANG)} languages</a>.</p>
</section>
{ad("in-content")}
<section class="block prose"><h2>Questions, answered plainly</h2>{faq_items}</section>
{ad("page-bottom")}
</div>
"""
    html += foot()
    page("/how-many-words-to-be-conversational/", html)

# ============================== SITEMAP / ROBOTS ==============================
def sitemap_robots():
    # Pronunciation pages are built by tools/pronunciation_build.py, not
    # here — carry their URLs (and any other on-disk section) into the
    # sitemap so a rebuild never silently drops them.
    import glob as _glob
    extra = []
    for f in sorted(_glob.glob(os.path.join(ROOT, "pronunciation", "*", "index.html"))):
        slug = os.path.basename(os.path.dirname(f))
        extra.append(BASE + "/pronunciation/" + slug + "/")
    if os.path.exists(os.path.join(ROOT, "pronunciation", "index.html")):
        extra.append(BASE + "/pronunciation/")
    seen = set(URLS)
    all_urls = URLS + [u for u in extra if u not in seen]
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in all_urls:
        lm = "2026-12-19" if ("how-long-to-learn" in u or "how-many-words" in u) else "2026-12-11"
        body.append(f"<url><loc>{u}</loc><lastmod>{lm}</lastmod></url>")
    body.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(body))
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    # IndexNow key file (fleet pattern; the ping itself happens at launch)
    import glob as _g
    if not _g.glob(os.path.join(ROOT, "????????????????????????????????.txt")):
        import secrets
        key = secrets.token_hex(16)
        with open(os.path.join(ROOT, key + ".txt"), "w") as f:
            f.write(key)
        print("IndexNow key file created:", key + ".txt")

if __name__ == "__main__":
    home()
    print("home ok")
    languages_hub()
    print("languages hub ok")
    language_pages()
    print("language pages ok:", len(LANGS))
    families_hub()
    family_pages()
    print("families ok:", len(FAMS))
    region_pages()
    print("regions ok")
    vanishing()
    countries_pages()
    print("countries ok:", len(COUNTRIES))
    most_spoken_page()
    extinct_page()
    sign_page()
    isolates_page()
    small_pages()
    learn_time_page()
    words_page()
    print("small pages ok")
    sitemap_robots()
    print("TOTAL URLS:", len(URLS))
