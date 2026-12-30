"""Fern & Fable handmade decor site: one page per live Etsy listing (not the plans) + category pages.
Facts only from the live Etsy listing text (products.json). No prices. Real product photos, served from Etsy's image CDN."""
import json, html, pathlib, shutil, re
HERE = pathlib.Path(__file__).parent
OUT = HERE / "site"
SITE = "https://merlinwerlin.github.io/fernandfable/"
PLANS = "https://merlinwerlin.github.io/fernandfable-plans/"
SHOP = "https://www.etsy.com/shop/fernfableau"
UTM = "?utm_source=fernfable-site&utm_medium=web&utm_campaign=decor-pages"
E = html.escape
items = json.loads((HERE / "products.json").read_text(encoding="utf8"))
CATS = [
 ("lanterns", "Tealight lanterns", "Japanese temple lanterns, fairy houses and woodland lanterns",
  "Hand-stained, 3D-printed lanterns for LED tealights: Japanese temple and pagoda lanterns, a lotus, a fairy cottage, a mushroom house, an acorn and a forest tower."),
 ("switch-covers", "Light switch and powerpoint covers (AU/NZ)", "Fairy doors and barn doors for Australian and New Zealand switches",
  "Decorative covers that fit standard Australian and New Zealand light switches and power points: round and pointed fairy doors, barn yard and Dutch barn doors, and a Japanese gable frame."),
 ("bonsai-pots", "Bonsai pots and planters", "Japanese-inspired wood-look pots",
  "Hand-stained bonsai pots and a textured planter, with drainage holes, in a natural wood-look finish."),
 ("stands", "Record and headphone stands", "Stands for vinyl and headphones",
  "A record stand with LP-shaped ends and a sculptural headphone stand, both hand-stained."),
 ("crochet-patterns", "Crochet patterns (PDF)", "Digital crochet patterns",
  "Digital PDF crochet patterns: a Highland Cow granny square baby blanket and a bucket hat in 10 sizes."),
]
CAT = {c[0]: c for c in CATS}
BAN = re.compile(r"\b(safe|safety|certif|fire.?proof|non.?toxic|child.?safe|kids?|child)", re.I)
for p in items:
    for t in [p["intro"], *p["points"], p.get("light", "")]:
        assert not BAN.search(t), (p["slug"], t)
    p["photo"] = p["img"].replace("il_fullxfull", "il_794xN")
    p["etsy"] = f"https://fernfableau.etsy.com/listing/{p['id']}"  # Etsy Share & Save link: 4% back, don't add parameters

CSS = """*{box-sizing:border-box}body{margin:0;font:17px/1.6 Georgia,'Iowan Old Style',serif;color:#2b261f;background:#f7f3ec}
main{max-width:880px;margin:0 auto;padding:24px 20px 60px}a{color:#5d6b2f}h1{font-size:2.1rem;line-height:1.2;margin:.4em 0}
h2{font-size:1.35rem;margin-top:2em}nav.top{display:flex;gap:16px;flex-wrap:wrap;font:15px system-ui,sans-serif;margin-bottom:12px}
.brand{font:600 15px system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#5d6b2f;text-decoration:none}
.lede{font-size:1.15rem}.hero{width:100%;max-width:560px;border-radius:10px;display:block}.cap{font:13px system-ui,sans-serif;color:#6b6155}
.btn{display:inline-block;background:#5d6b2f;color:#fff;padding:12px 20px;border-radius:8px;text-decoration:none;font:600 16px system-ui,sans-serif;margin:12px 0}
.share{background:none;border:2px solid #5d6b2f;color:#5d6b2f;padding:10px 18px;border-radius:8px;font:600 16px system-ui,sans-serif;margin:12px 0 12px 8px;cursor:pointer}
.note{background:#fff;border-left:4px solid #5d6b2f;padding:10px 14px;border-radius:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px}.card{background:#fff;border-radius:10px;padding:12px;text-decoration:none;color:inherit;box-shadow:0 1px 3px #0001}
.card img{width:100%;border-radius:8px;aspect-ratio:1;object-fit:cover}.card b{display:block;margin-top:8px}
footer{margin-top:50px;font:14px system-ui,sans-serif;color:#6b6155}"""

# Opens the phone's own share menu; on browsers without one it copies the page address. No tracking.
SHARE = """<script>(()=>{const b=document.querySelector('.share'),u=document.querySelector('link[rel=canonical]').href,t=document.querySelector('h1').textContent,l=b.textContent;
if(!navigator.share&&!navigator.clipboard)return;b.hidden=false;
b.onclick=async()=>{try{if(navigator.share)await navigator.share({title:t,url:u});else{await navigator.clipboard.writeText(u);b.textContent='Link copied';setTimeout(()=>b.textContent=l,2500)}}catch(e){if(e.name!=='AbortError'){b.textContent='Copy the address above';setTimeout(()=>b.textContent=l,2500)}}}})()</script>"""

def page(path, title, desc, body, ld=None, img=None):
    url = SITE + path
    up = "../" * path.count("/")
    lds = "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in (ld or []))
    nav = "".join(f'<a href="{up}{c[0]}/">{E(c[1].split(" (")[0])}</a>' for c in CATS) + f'<a href="{PLANS}">Woodworking plans</a>'
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">{f'<meta property="og:image" content="{img}">' if img else ''}
<style>{CSS}</style>{lds}</head><body><main><a class=brand href="{up or './'}">Fern &amp; Fable</a><nav class=top>{nav}</nav>
{body}<footer>Fern &amp; Fable: handmade decor from Australia, sold on Etsy. Most pieces are 3D printed in wood-filled material and stained by hand, so colour and texture vary a little from piece to piece. <a href="https://fernfableau.etsy.com" rel=noopener>Etsy shop</a> · <a href="https://www.pinterest.com/fernandfableau/" rel=noopener>Pinterest</a> · <a href="{up}">Home</a></footer></main></body></html>"""
    f = OUT / path / "index.html"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc, encoding="utf8")
    return url

def cards(ps, up):
    return '<div class=grid>' + "".join(f'<a class=card href="{up}{p["cat"]}/{p["slug"]}/"><img src="{p["photo"]}" alt="{E(p["name"])}" loading=lazy><b>{E(p["name"])}</b></a>' for p in ps) + '</div>'

if OUT.exists():
    for x in OUT.iterdir():
        if x.name != ".git": shutil.rmtree(x) if x.is_dir() else x.unlink()
OUT.mkdir(exist_ok=True)
urls = []
for p in items:
    c = CAT[p["cat"]]
    pts = "".join(f"<li>{E(x)}</li>" for x in p["points"])
    light = f'<p class=note>{E(p["light"])}</p>' if p.get("light") else ""
    dig = '<p class=note>This is a digital PDF pattern. No finished item is shipped.</p>' if p.get("digital") else ""
    fit = '<p class=note>Made for standard Australian and New Zealand fittings only. Check your switch or power point size before ordering.</p>' if p["cat"] == "switch-covers" else ""
    same = [q for q in items if q["cat"] == p["cat"] and q["slug"] != p["slug"]][:6]
    body = f"""<p class=cap><a href="../../">Home</a> &rsaquo; <a href="../">{E(c[1])}</a></p><h1>{E(p['name'])}</h1>
<img class=hero src="{p['photo']}" alt="{E(p['name'])}">
<p class=lede>{E(p['intro'])}</p>{light}{fit}{dig}
<a class=btn href="{E(p['etsy'])}" rel=noopener>See it on Etsy</a><button class=share type=button hidden>Send to a friend</button>{SHARE}
<h2>Details</h2><ul>{pts}</ul>
{f'<h2>More {E(c[1].split(" (")[0].lower())}</h2>' + cards(same, "../../") if same else ''}"""
    desc = f"{p['name']}: {p['intro'][:130].rsplit(' ',1)[0]}..."
    ld = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": p["name"], "description": p["intro"], "image": p["img"],
           "publisher": {"@type": "Organization", "name": "Fern & Fable"}, "url": f"https://www.etsy.com/listing/{p['id']}"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fern & Fable", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": c[1], "item": f"{SITE}{c[0]}/"},
            {"@type": "ListItem", "position": 3, "name": p["name"], "item": f"{SITE}{c[0]}/{p['slug']}/"}]}]
    urls.append(page(f"{p['cat']}/{p['slug']}/", f"{p['name']} | Fern & Fable", desc, body, ld, p["photo"]))
for key, h1, sub, desc in CATS:
    ps = [p for p in items if p["cat"] == key]
    extra = ""
    if key == "lanterns":
        extra = "<h2>Which tealight fits?</h2><p>Every lantern is made for an LED tealight, not a real flame, and the tealight isn't included. Sizes from the listings: the fairy cottage fits up to 38 mm across, the lotus under 42 mm, and the acorn up to 50 mm across and 50 mm high.</p>"
    if key == "switch-covers":
        extra = "<h2>Sizes at a glance</h2><p>Vertical covers (fairy doors, arched barn and Dutch barn door) have an 80 × 125 mm inner cut-out for standard AU/NZ vertical switches and power points. The horizontal barn yard and Hikari covers have a 125 × 80 mm cut-out for horizontal power points. The square barn door has a 90 × 90 mm opening.</p>"
    body = f"<p class=cap><a href=\"../\">Home</a></p><h1>{E(h1)}</h1><p class=lede>{E(desc)}</p>{cards(ps, '../')}{extra}"
    urls.append(page(f"{key}/", f"{h1} | Fern & Fable", desc, body))
ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Fern & Fable", "url": SITE,
       "sameAs": [SHOP, "https://www.pinterest.com/fernandfableau/"]}
body = ("<h1>Fern &amp; Fable handmade decor</h1><p class=lede>Lanterns, fairy-door switch covers, bonsai pots and stands, made in Australia and stained by hand, "
        "plus crochet patterns. Everything is sold through our Etsy shop.</p>" +
        "".join(f'<h2><a href="{c[0]}/">{E(c[1])}</a></h2><p>{E(c[2])}.</p>{cards([p for p in items if p["cat"] == c[0]][:4], "")}' for c in CATS) +
        f'<h2><a href="{PLANS}">Woodworking plans (PDF)</a></h2><p>Step-by-step plans for record storage, garden projects, clotheslines, beds and furniture.</p>')
urls.insert(0, page("", "Fern & Fable: Handmade Lanterns, Fairy Door Switch Covers and Bonsai Pots", "Handmade tealight lanterns, fairy-door light switch covers for AU/NZ, bonsai pots, record stands and crochet patterns from Fern & Fable on Etsy.", body, [ORG]))
(OUT / "llms.txt").write_text("\n".join(["# Fern & Fable handmade decor", "", "> Handmade lanterns, fairy-door switch covers, bonsai pots, stands and crochet patterns from an Australian Etsy shop. Prices and stock are on Etsy.", ""] +
    sum([[f"## {c[1]}", f"{SITE}{c[0]}/", c[3], ""] + [f"- [{p['name']}]({SITE}{p['cat']}/{p['slug']}/): {p['intro']} Buy: https://fernfableau.etsy.com/listing/{p['id']}" for p in items if p["cat"] == c[0]] + [""] for c in CATS], []) +
    ["## More", f"- [Fern & Fable on Etsy](https://fernfableau.etsy.com)", f"- [Woodworking plans (PDF)]({PLANS}llms.txt)", ""]), encoding="utf8")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf8")
KEY = "312b0e34adcbf754230d51cadef7735b"
(OUT / f"{KEY}.txt").write_text(KEY, encoding="utf8")
(OUT / ".nojekyll").write_text("", encoding="utf8")
print(len(urls), "pages")
