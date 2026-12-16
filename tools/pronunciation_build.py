#!/usr/bin/env python3
"""Build /pronunciation/ hub + one page per seeded word. Additive only:
never touches existing pages, design CSS or ads.js. Appends sitemap entries."""
import html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pronunciation_data import WORDS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://lingua-5bq.pages.dev"
DATE = "2026-12-14"

def slug(w):
    s = unicodedata.normalize("NFKD", w).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

NAV = """<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="34" height="34">LINGUA</a>
    <nav><a href="/languages/">Languages</a><a href="/countries/">Countries</a><a href="/families/">Families</a><a href="/pronunciation/">Pronunciation</a><a href="/most-spoken/">Most Spoken</a><a href="/vanishing/">Vanishing Voices</a><a href="/compare/">Compare</a><a href="/about/">About</a></nav>
  </div>
</header>"""

FOOT = """<footer class="site-foot">
  <div class="wrap">
    <div class="f-brand"><img src="/assets/img/logo.svg" alt="" width="24" height="24">LINGUA</div>
    <p>LINGUA is a language atlas of the world's 8,243 languages, built on Glottolog 5.4 data. Pronunciations here are guides: names have local variants, and we label them where they matter. Audio is your device's own voice (speech synthesis), not a recording.</p>
    <nav><a href="/languages/">Languages</a><a href="/countries/">Countries</a><a href="/families/">Families</a><a href="/pronunciation/">Pronunciation</a><a href="/most-spoken/">Most Spoken</a><a href="/vanishing/">Vanishing Voices</a><a href="/compare/">Compare</a><a href="/about/">About</a>
    <a href="/faq/">FAQ</a><a href="/privacy/">Privacy</a></nav>
    <p class="small">Part of the WebMint family of free tools</p>
  </div>
</footer>"""

CSS = """<style>
.pron{max-width:860px;margin:0 auto;padding:2rem 20px 3rem}
.pron h1{font-size:clamp(2rem,6vw,3.4rem)}
.pron .big{font-size:clamp(3rem,11vw,5.2rem);font-weight:750;letter-spacing:-.02em;line-height:1.05;margin:.4rem 0}
.pron .respell{font-size:clamp(1.6rem,6vw,2.4rem);color:var(--gold);font-weight:800}
.pron .ipa{font-size:1.15rem;color:var(--muted)}
.pron .card{background:var(--s1);border:1px solid var(--line);border-radius:var(--rad);padding:1.4rem 1.2rem;margin:1.2rem 0}
.pron .btns{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin:1rem 0}
.pron button{background:var(--gold);color:var(--gold-ink);border:0;border-radius:14px;padding:.8rem 1.3rem;font-size:1.05rem;font-weight:800;cursor:pointer;min-height:56px}
.pron button.alt{background:var(--s3);color:var(--text);border:1px solid var(--line2)}
.pron button:active{transform:scale(.97)}
.pron .urdu{font-size:1.15rem}.pron .urdu b{color:var(--gold)}
.pron input[type=search]{width:100%;padding:1rem;font-size:1.15rem;border-radius:12px;border:1px solid var(--line2);background:var(--s2);color:var(--text)}
.pron .chips{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}
.pron .chips a{border:1px solid var(--line2);border-radius:999px;padding:.45rem .9rem;color:var(--text);font-size:.95rem}
.pron .chips a:hover{border-color:var(--gold);text-decoration:none}
.pron h2{margin-top:2rem}.pron .note{color:var(--muted)}
.pron .ex{font-size:1.1rem;border-left:3px solid var(--gold);padding-left:1rem;margin:1rem 0}
</style>"""

SPEAK_JS = """<script>
function speak(text,lang,rate){
  try{
    var u=new SpeechSynthesisUtterance(text);u.lang=lang;u.rate=rate;
    var vs=speechSynthesis.getVoices();
    var v=vs.find(function(x){return x.lang&&x.lang.replace('_','-').toLowerCase()===lang.toLowerCase()})
       ||vs.find(function(x){return x.lang&&x.lang.toLowerCase().indexOf(lang.slice(0,2))===0});
    if(v)u.voice=v;
    speechSynthesis.cancel();speechSynthesis.speak(u);
  }catch(e){}
}
if('speechSynthesis' in window){speechSynthesis.getVoices();speechSynthesis.onvoiceschanged=function(){speechSynthesis.getVoices()};}
</script>"""

def head(title, desc, url, schema=""):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:type" content="article">
<meta property="og:site_name" content="LINGUA"><meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/og-image.png">
<meta name="theme-color" content="#05070A">
<link rel="stylesheet" href="/assets/css/style.css">{CSS}
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
{schema}</head><body>"""

EXAMPLES = {
 "Names": "The commentator said “{w}” clearly, and the whole stadium understood.",
 "Places": "We are flying to {w} next month — I practised saying it first.",
 "Words": "She used the word “{w}” in her essay, and pronounced it perfectly.",
 "Food": "I ordered the {w} and said it the right way this time.",
}

def word_page(w, ipa, respell, urdu, cat, note, say, related):
    s = slug(w); url = f"{BASE}/pronunciation/{s}/"
    title = f"How to Pronounce {w} — {respell} | LINGUA"
    desc = f"{w} is pronounced {respell} ({ipa}). Hear it slow and normal in US and UK English, with a Roman Urdu respelling: {urdu}."
    say_text = say or w
    faq = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
      {"@type":"Question","name":f"How do you pronounce {w}?",
       "acceptedAnswer":{"@type":"Answer","text":f"{w} is pronounced {respell}, IPA {ipa}. {note}"}},
      {"@type":"Question","name":f"How is {w} written in Roman Urdu?",
       "acceptedAnswer":{"@type":"Answer","text":f"In Roman Urdu respelling, {w} reads as: {urdu}."}}]}
    schema = f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>'
    rel = "".join(f'<a href="/pronunciation/{slug(r)}/">{html.escape(r)}</a>' for r in related)
    body = f"""{NAV}<main><article class="pron">
<p class="small"><a href="/">Home</a> &rsaquo; <a href="/pronunciation/">Pronunciation</a> &rsaquo; {html.escape(w)}</p>
<p class="kicker">How to pronounce</p>
<div class="big">{html.escape(w)}</div>
<div class="respell">{html.escape(respell)}</div>
<p class="ipa">IPA {html.escape(ipa)} · {cat}</p>
<div class="btns">
<button onclick="speak({json.dumps(say_text)},'en-US',0.95)">▶ Listen (US)</button>
<button class="alt" onclick="speak({json.dumps(say_text)},'en-GB',0.95)">▶ Listen (UK)</button>
<button class="alt" onclick="speak({json.dumps(say_text)},'en-US',0.55)">🐢 Slow</button>
<button class="alt" onclick="speak({json.dumps('Say it with me. '+say_text+'. '+say_text)},'en-US',0.7)">Repeat with me</button>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<div class="card">
<p class="urdu">Roman Urdu mein: <b>{html.escape(urdu)}</b></p>
<p class="note">{html.escape(note)}</p>
<p class="ex">{html.escape(EXAMPLES[cat].format(w=w))}</p>
<button class="alt" onclick="speak({json.dumps(EXAMPLES[cat].format(w=say_text))},'en-US',0.9)">▶ Hear the example sentence</button>
</div>
<h2>Questions, answered</h2>
<h3>How do you pronounce {html.escape(w)}?</h3>
<p>{html.escape(w)} is pronounced <strong>{html.escape(respell)}</strong> (IPA {html.escape(ipa)}). {html.escape(note)}</p>
<h3>How is {html.escape(w)} written in Roman Urdu?</h3>
<p>Roman Urdu respelling: <strong>{html.escape(urdu)}</strong>. Capital letters in the English respelling mark the stressed syllable.</p>
<h2>More hard-to-say {cat.lower()}</h2>
<div class="chips">{rel}</div>
<p><a href="/pronunciation/">← Pronounce any word</a> · <a href="/languages/">Explore 8,243 languages</a></p>
<div class="ad-slot" data-slot="page-bottom"></div>
</article></main>{FOOT}{SPEAK_JS}
<script src="/assets/js/site.js" defer></script><script src="/assets/js/ads.js" defer></script>
</body></html>"""
    return s, url, head(title, desc, url, schema) + body

def hub_page(entries):
    url = f"{BASE}/pronunciation/"
    title = "How to Pronounce Any Word — Hear It Slow, US & UK | LINGUA"
    desc = f"Type any word or name and hear it pronounced slow and normal, US and UK. {len(entries)} hard words and names with IPA and Roman Urdu respelling: Haaland, Curaçao, Czechia, Worcestershire."
    data = [{"w":w,"s":slug(w),"r":r,"u":u,"c":c,"say":say or w} for w,ipa,r,u,c,note,say in entries]
    cats = {}
    for e in data: cats.setdefault(e["c"], []).append(e)
    sections = ""
    for cat in ["Names","Places","Words","Food"]:
        chips = "".join(f'<a href="/pronunciation/{e["s"]}/">{html.escape(e["w"])}</a>' for e in cats.get(cat,[]))
        sections += f"<h2>{cat} people mispronounce</h2><div class=\"chips\">{chips}</div>"
    schema = ('<script type="application/ld+json">' + json.dumps({
      "@context":"https://schema.org","@type":"WebApplication","name":"LINGUA Pronunciation",
      "url":url,"applicationCategory":"EducationalApplication","operatingSystem":"Any",
      "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}, ensure_ascii=False) + "</script>")
    body = f"""{NAV}<main><div class="pron">
<p class="kicker">Free · No sign-up · Your device's voice</p>
<h1>How do you <em style="color:var(--gold);font-style:normal">pronounce</em> it?</h1>
<p class="note">Type any word or name. Hear it slow and normal, in US and UK English.
For {len(entries)} famously hard words and names we also give IPA and a Roman Urdu respelling —
the names the whole world searched in 2026: Haaland, Curaçao, Czechia, Mbappé.</p>
<div class="card">
<label for="q"><strong>Word or name</strong></label>
<input type="search" id="q" placeholder="Try: Worcestershire, Haaland, gauche…" autocomplete="off">
<div id="result" style="margin-top:1rem"></div>
<div class="btns">
<button id="b-us">▶ Listen (US)</button>
<button class="alt" id="b-uk">▶ Listen (UK)</button>
<button class="alt" id="b-slow">🐢 Slow</button>
</div>
<p class="small note">Audio uses your phone or computer's built-in voice, so it works offline after the page loads. Seeded words below have checked IPA; other words are spoken as written.</p>
</div>
<div class="ad-slot" data-slot="in-content"></div>
{sections}
<h2>Why names are hard</h2>
<p>English spelling hides sounds: the 'ce' in Worcestershire is silent, the 'ç' in Curaçao is an 's',
and Haaland's double 'a' is a Norwegian 'å'. Capital letters in our respellings mark the stressed
syllable, and where a name has a local variant we say so instead of pretending there is one answer.</p>
<p><a href="/languages/">Explore 8,243 languages</a> · <a href="/countries/">Countries</a> · <a href="/how-many-words-to-be-conversational/">How many words to be conversational?</a></p>
<div class="ad-slot" data-slot="page-bottom"></div>
</div></main>{FOOT}{SPEAK_JS}
<script>
var WORDS={json.dumps(data, ensure_ascii=False)};
var q=document.getElementById('q'),res=document.getElementById('result'),cur=null;
function find(v){{v=v.trim().toLowerCase();return WORDS.find(function(e){{return e.w.toLowerCase()===v}})||null}}
function show(){{
  var v=q.value.trim();cur=find(v);
  if(!v){{res.innerHTML='';return}}
  if(cur){{res.innerHTML='<div class="respell">'+cur.r+'</div><p class="urdu">Roman Urdu: <b>'+cur.u+'</b> · <a href="/pronunciation/'+cur.s+'/">Full page for '+cur.w+' →</a></p>'}}
  else{{res.innerHTML='<p class="note">Not in our checked list yet — press Listen and your device will say it as written.</p>'}}
}}
q.addEventListener('input',show);
q.addEventListener('keydown',function(e){{if(e.key==='Enter'){{speak(cur?cur.say:q.value,'en-US',0.95)}}}});
document.getElementById('b-us').onclick=function(){{if(q.value.trim())speak(cur?cur.say:q.value,'en-US',0.95)}};
document.getElementById('b-uk').onclick=function(){{if(q.value.trim())speak(cur?cur.say:q.value,'en-GB',0.95)}};
document.getElementById('b-slow').onclick=function(){{if(q.value.trim())speak(cur?cur.say:q.value,'en-US',0.55)}};
var p=new URLSearchParams(location.search).get('q');if(p){{q.value=p;show()}}
</script>
<script src="/assets/js/site.js" defer></script><script src="/assets/js/ads.js" defer></script>
</body></html>"""
    return url, head(title, desc, url, schema) + body

def main():
    entries = WORDS
    slugs = [slug(e[0]) for e in entries]
    assert len(slugs) == len(set(slugs)), "duplicate slugs"
    urls = []
    hub_url, hub_html = hub_page(entries)
    d = os.path.join(ROOT, "pronunciation"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(hub_html)
    urls.append(hub_url)
    by_cat = {}
    for e in entries: by_cat.setdefault(e[4], []).append(e[0])
    for i, e in enumerate(entries):
        same = [x for x in by_cat[e[4]] if x != e[0]]
        related = same[i % max(1,len(same)):][:8] if same else []
        if len(related) < 8: related += [x for x in same if x not in related][:8-len(related)]
        s, url, page = word_page(*e, related)
        dd = os.path.join(d, s); os.makedirs(dd, exist_ok=True)
        open(os.path.join(dd, "index.html"), "w", encoding="utf-8").write(page)
        urls.append(url)
    # sitemap append (precedent: how-many-words page appended the same way)
    sm_path = os.path.join(ROOT, "sitemap.xml")
    sm = open(sm_path, encoding="utf-8").read()
    add = "".join(f"<url><loc>{u}</loc><lastmod>{DATE}</lastmod></url>\n"
                  for u in urls if f"<loc>{u}</loc>" not in sm)
    if add:
        sm = sm.replace("</urlset>", add + "</urlset>")
        open(sm_path, "w", encoding="utf-8").write(sm)
    print(f"words={len(entries)} pages={len(urls)} sitemap_added={add.count('<url>')}")
    print("\n".join(urls))

if __name__ == "__main__":
    main()
