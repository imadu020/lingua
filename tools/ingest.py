#!/usr/bin/env python3
"""LINGUA — data ingest.

Reads the raw open datasets in data-raw/ and bakes the compact JSON the
site runs on into assets/data/. Every fact on the site comes from these
files; nothing is estimated or filled in.

Sources (see data-raw/ and the site's Data Sources page):
  * Glottolog 5.4 CLDF (glottolog-cldf repo, cldf/languages.csv +
    cldf/values.csv + cldf/codes.csv) — CC BY 4.0.
    Hammarström, Forkel, Haspelmath & Bank 2026, MPI-EVA.
  * Wikidata (SPARQL: P220 ISO 639-3, P1098 number of speakers,
    P1705 native label) — CC0.
  * Natural Earth 110m land (public domain) — dotted-globe landmass.
  * ISO 3166 country names (lukes/ISO-3166 dataset) — country list.

Re-run: python3 tools/ingest.py   (expects data-raw/ to be populated)
"""
import csv, json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data-raw")
OUT = os.path.join(ROOT, "assets", "data")
os.makedirs(OUT, exist_ok=True)
csv.field_size_limit(sys.maxsize)

# ---------- Glottolog: codes (AES labels) ----------
AES = {}  # numeric -> label
for row in csv.DictReader(open(os.path.join(RAW, "codes.csv"), encoding="utf-8")):
    if row["Parameter_ID"] == "aes":
        AES[int(row["numerical_value"])] = row["Name"]

# ---------- Glottolog: values (aes, classification, category) ----------
vals = defaultdict(dict)  # glottocode -> {param: value}
with open(os.path.join(RAW, "values.csv"), encoding="utf-8") as f:
    for row in csv.DictReader(f):
        p = row["Parameter_ID"]
        if p in ("aes", "classification", "category"):
            v = row["Value"]
            if p == "aes":
                # Value is a Code_ID like "aes-threatened"; map via codes order
                code = row.get("Code_ID") or ""
                label = code.replace("aes-", "").replace("_", " ")
                num = {v2: k for k, v2 in AES.items()}.get(label)
                vals[row["Language_ID"]]["aes"] = num
            elif p == "category":
                code = row.get("Code_ID") or ""
                vals[row["Language_ID"]]["category"] = code.replace("category-", "").replace("_", " ")
            else:
                vals[row["Language_ID"]]["classification"] = v

# ---------- Glottolog: languoids ----------
langs, fams, dialects = {}, {}, defaultdict(list)
for row in csv.DictReader(open(os.path.join(RAW, "languages.csv"), encoding="utf-8")):
    code = row["ID"]
    v = vals.get(code, {})
    rec = {
        "code": code,
        "name": row["Name"],
        "level": row["Level"],
        "iso": row["ISO639P3code"] or None,
        "lat": float(row["Latitude"]) if row["Latitude"] else None,
        "lon": float(row["Longitude"]) if row["Longitude"] else None,
        "macro": [m for m in row["Macroarea"].split(";") if m] if row["Macroarea"] else [],
        "countries": [c for c in row["Countries"].split(";") if c] if row["Countries"] else [],
        "family_id": row["Family_ID"] or None,
        "isolate": row["Is_Isolate"] == "true",
        "aes": v.get("aes"),
        "category": v.get("category"),
        "path": v["classification"].split("/") if v.get("classification") else [],
    }
    if rec["level"] == "language":
        langs[code] = rec
    elif rec["level"] == "family":
        fams[code] = rec
    elif rec["level"] == "dialect":
        parent = row["Language_ID"]
        if parent:
            dialects[parent].append({"code": code, "name": row["Name"]})

# Bookkeeping entries are cataloguing artefacts in Glottolog, not
# languages anyone speaks — excluded from the published atlas and the
# exclusion is stated on the Data Sources page.
BOOKKEEPING = {c for c, r in langs.items() if r.get("category") == "Bookkeeping"}
for c in BOOKKEEPING:
    del langs[c]

# ---------- Wikidata: speakers + native label, keyed by ISO 639-3 ----------
wd = {}
wdj = json.load(open(os.path.join(RAW, "wikidata.json"), encoding="utf-8"))
for b in wdj["results"]["bindings"]:
    iso = b["iso"]["value"].lower()
    ent = wd.setdefault(iso, {})
    if "speakers" in b:
        try:
            n = int(float(b["speakers"]["value"]))
            if n > 0 and n > ent.get("speakers", 0):
                ent["speakers"] = n
        except ValueError:
            pass
    if "native" in b and "native" not in ent:
        ent["native"] = b["native"]["value"]

n_spk = 0
for rec in langs.values():
    if rec["iso"] and rec["iso"] in wd:
        w = wd[rec["iso"]]
        if "speakers" in w:
            rec["speakers"] = w["speakers"]
            n_spk += 1
        if "native" in w:
            rec["native"] = w["native"]

# ---------- Country names ----------
countries = {}
for c in json.load(open(os.path.join(RAW, "countries.json"), encoding="utf-8")):
    countries[c["alpha-2"]] = c["name"]
for rec in langs.values():
    rec["country_names"] = [countries.get(c, c) for c in rec["countries"]]

# ---------- Family tree ----------
for f in fams.values():
    f["parent"] = f["path"][-2] if len(f["path"]) >= 2 else None
    f["top"] = f["path"][0] if f["path"] else f["code"]
    f["children"] = []
    f["direct_languages"] = []
for f in fams.values():
    if f["parent"] and f["parent"] in fams:
        fams[f["parent"]]["children"].append(f["code"])
for rec in langs.values():
    rec["parent_family"] = rec["path"][-2] if len(rec["path"]) >= 2 else None
    if rec["parent_family"] and rec["parent_family"] in fams:
        fams[rec["parent_family"]]["direct_languages"].append(rec["code"])

# descendant language count per family (via path prefix)
fam_counts = defaultdict(int)
for rec in langs.values():
    for anc in rec["path"][:-1]:
        fam_counts[anc] += 1
for code, f in fams.items():
    f["language_count"] = fam_counts.get(code, 0)
for f in fams.values():
    f["children"].sort(key=lambda c: -fams[c]["language_count"])
    f["direct_languages"].sort(key=lambda c: langs[c]["name"])

for rec in langs.values():
    rec["dialects"] = sorted(dialects.get(rec["code"], []), key=lambda d: d["name"])
    # siblings: other languages with the same parent family
    pf = rec["parent_family"]
    rec["siblings"] = [c for c in (fams[pf]["direct_languages"] if pf in fams else [])
                       if c != rec["code"]][:14]

# ---------- Land dots for the dotted globe ----------
land = json.load(open(os.path.join(RAW, "land.geojson"), encoding="utf-8"))

def rings(geom):
    if geom["type"] == "Polygon":
        yield geom["coordinates"][0]
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            yield poly[0]

def inside(lon, lat, ring):
    # ray casting on lon/lat plane (fine for a dotted stylised globe)
    x, y, ins = lon, lat, False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        if (y1 > y) != (y2 > y):
            xin = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xin:
                ins = not ins
    return ins

all_rings = []
for feat in land["features"]:
    all_rings.extend(rings(feat["geometry"]))
# bounding boxes for a fast reject
ring_bb = []
for r in all_rings:
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    ring_bb.append((min(xs), min(ys), max(xs), max(ys), r))

dots = []
step = 1.45
lat = -58.0
row_i = 0
while lat <= 84.0:
    lon = -180.0 + (step / 2 if row_i % 2 else 0.0)
    while lon < 180.0:
        for (x0, y0, x1, y1, r) in ring_bb:
            if x0 <= lon <= x1 and y0 <= lat <= y1 and inside(lon, lat, r):
                dots.append([round(lon, 2), round(lat, 2)])
                break
        lon += step
    lat += step * 0.92
    row_i += 1

# ---------- Write baked data ----------
meta = {
    "glottolog_version": "5.4",
    "fetch_date": "8 December 2026",
    "language_count": len(langs),
    "catalogued_count": len(langs) + len(BOOKKEEPING),
    "bookkeeping_excluded": len(BOOKKEEPING),
    "family_count": len(fams),
    "top_family_count": sum(1 for f in fams.values() if not f["parent"]),
    "with_coords": sum(1 for r in langs.values() if r["lat"] is not None),
    "with_speakers": n_spk,
    "aes_labels": {str(k): v for k, v in sorted(AES.items())},
    "aes_counts": {str(k): sum(1 for r in langs.values() if r["aes"] == k)
                   for k in sorted(AES)},
    "macroareas": ["Africa", "Eurasia", "Papunesia", "Australia",
                   "North America", "South America"],
}
meta["macro_counts"] = {m: sum(1 for r in langs.values() if m in r["macro"])
                        for m in meta["macroareas"]}
meta["country_count"] = len({c for r in langs.values() for c in r["countries"]})
with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False)

# rich build data (used by build.py)
build = {
    "languages": langs,
    "families": {c: {k: v for k, v in f.items()} for c, f in fams.items()},
}
with open(os.path.join(ROOT, "build-data.json"), "w", encoding="utf-8") as f:
    json.dump(build, f, ensure_ascii=False)

# compact runtime index (search / compare / globe), arrays:
# [code, name, iso, lat, lon, topFamilyCode, macroIdx, aes, speakers, native]
top_fams = sorted([c for c, f in fams.items() if not f["parent"]],
                  key=lambda c: -fams[c]["language_count"])
fam_hue_idx = {c: i for i, c in enumerate(top_fams)}
idx = []
for rec in langs.values():
    idx.append([
        rec["code"], rec["name"], rec["iso"] or "",
        rec["lat"], rec["lon"],
        rec["family_id"] or "",
        meta["macroareas"].index(rec["macro"][0]) if rec["macro"] else -1,
        rec["aes"] or 0,
        rec.get("speakers") or 0,
        rec.get("native") or "",
        fam_hue_idx.get(rec["family_id"], -1),
    ])
idx.sort(key=lambda r: r[1])
with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
    json.dump({"fields": ["code", "name", "iso", "lat", "lon", "top", "macro",
                          "aes", "speakers", "native", "hue"],
               "rows": idx}, f, ensure_ascii=False, separators=(",", ":"))

with open(os.path.join(OUT, "land.json"), "w", encoding="utf-8") as f:
    json.dump(dots, f, separators=(",", ":"))

print("languages:", len(langs), "| families:", len(fams),
      "| top families:", meta["top_family_count"])
print("with coords:", meta["with_coords"], "| with speakers:", n_spk,
      "| with native label:", sum(1 for r in langs.values() if r.get("native")))
print("AES counts:", meta["aes_counts"])
print("macro counts:", meta["macro_counts"])
print("countries:", meta["country_count"])
print("land dots:", len(dots))
from collections import Counter
print("language categories:", Counter(r["category"] for r in langs.values()).most_common())
print("index.json KB:", os.path.getsize(os.path.join(OUT, "index.json")) // 1024,
      "| land.json KB:", os.path.getsize(os.path.join(OUT, "land.json")) // 1024)
