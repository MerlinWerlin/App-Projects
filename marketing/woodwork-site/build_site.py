"""Fern & Fable woodworking plans site: one page per live plan + category guides. Facts only from the live Etsy text."""
import json, re, html, pathlib, shutil
from PIL import Image
HERE = pathlib.Path(__file__).parent
OUT = HERE / "site"
SITE = "https://merlinwerlin.github.io/fernandfable-plans/"
E = html.escape
plans = json.loads((HERE / "plans.json").read_text(encoding="utf8"))
NAMES = {"four-board-bench": "Four-Board Outdoor Bench", "garden-bar": "Garden Bar", "king-bed-slat-headboard": "King Bed with Slat Headboard",
         "cushion-deck-box": "Cushion Deck Box", "floating-king-bed": "Floating King Bed", "slat-back-daybed": "Slat-Back Daybed",
         "end-of-bed-shoe-bench": "End-of-Bed Shoe Bench", "stacking-lp-crates": "Stacking LP Record Crates", "bird-feeding-table": "Bird Feeding Table",
         "z-brace-garden-gate": "Z-Brace Garden Gate", "tree-bench": "Hexagon Tree Bench", "cantilever-record-tower": "Cantilever Record Tower",
         "honeycomb-wall-shelves": "Honeycomb Wall Shelves", "three-bin-store": "Three Wheelie Bin Store", "cross-panel-side-table": "Cross-Panel Side Table"}
CATS = [
 ("record-storage-plans", "DIY record storage plans", "Vinyl and LP storage you can build",
  "Woodworking plans for record storage: towers, crates, consoles, racks and stands for vinyl LPs.",
  ["flip-bin-record-stand","zigzag-record-tower","v-cradle-record-rack","record-console","x-leg-record-table","tilted-record-cubby","stacking-lp-crates","cantilever-record-tower","hifi-record-bench","lp-speaker-stands"]),
 ("garden-plans", "Garden and outdoor woodworking plans", "Benches, planters, stores and more for outside",
  "Woodworking plans for the garden: benches, planters, a log store, deck box, bird table, gate, bin store and shed.",
  ["four-board-bench","garden-bar","planter-bench","plant-ladder","log-store","arbour-bench","cushion-deck-box","spiral-plant-stand","tree-bench","z-brace-garden-gate","bird-feeding-table","three-bin-store","lean-to-tool-shed","cubby-house-sandpit"]),
 ("clothesline-plans", "DIY clothesline and airer plans", "Timber washing lines and a wall airer you can build",
  "Woodworking plans for drying washing: a fold-down wall airer, a Y-post clothesline, a timber hoist clothesline and a pergola clothesline.",
  ["fold-down-wall-airer","y-post-clothesline","timber-hoist-clothesline","pergola-clothesline"]),
 ("bed-plans", "DIY bed and bedroom plans", "Beds, a daybed and an end-of-bed bench",
  "Woodworking plans for the bedroom: a floating king bed, a king bed with slat headboard, a daybed and an end-of-bed bench.",
  ["floating-king-bed","king-bed-slat-headboard","slat-back-daybed","end-of-bed-shoe-bench"]),
 ("furniture-plans", "Living room and home furniture plans", "Tables, shelves and storage for inside",
  "Woodworking plans for the home: coffee and side tables, a leaning bookcase, wall shelves, a kitchen island and a bookshelf.",
  ["waterfall-stack-table","leaning-bookcase","cross-panel-side-table","cat-nook-side-table","rolling-kitchen-island","honeycomb-wall-shelves","dollhouse-bookshelf"]),
]
BAN = re.compile(r"\b(kg|lb|lbs|load|strong|sturd|holds? up|weight|wind|safe|safety|certif|rated|bear|kids?|child)", re.I)
by = {p["slug"]: p for p in plans}
assert sorted(s for c in CATS for s in c[4]) == sorted(by), set(by) ^ {s for c in CATS for s in c[4]}
for p in plans:
    p["title"] = NAMES.get(p["slug"], p["name"])
    p["inside"] = [b for b in p["inside"] if not BAN.search(b)]
    p["intro"] = p["intro"].replace("cubby house for the kids with", "cubby house with")
    p["intro"] = " ".join(x for x in re.split(r"(?<=[.!?]) ", p["intro"]) if not re.search(r"\b(kids|safe\w*|certif\w*)\b", x, re.I))
    p["intro"] = re.sub(r"\bsturdy,? ", "", p["intro"]).replace("  ", " ").replace("Build a outdoor", "Build an outdoor")
    m = re.search(r"\((\d+) pages?\)", p["insideTitle"], re.I)
    p["insideH"] = f"What's inside the PDF ({m.group(1)} pages)" if m else "What's inside the PDF"
    p["beginner"] = p["skill"].lower().startswith("beginner.")
    p["cat"] = next(c for c in CATS if p["slug"] in c[4])
    p["etsy"] = p["url"] + "?utm_source=fernfable-site&utm_medium=web&utm_campaign=plan-pages"

CSS = """*{box-sizing:border-box}body{margin:0;font:17px/1.6 Georgia,'Iowan Old Style',serif;color:#2b261f;background:#faf6ef}
main{max-width:860px;margin:0 auto;padding:24px 20px 60px}a{color:#7a4a1e}h1{font-size:2.1rem;line-height:1.2;margin:.4em 0}
h2{font-size:1.35rem;margin-top:2em}nav.top{display:flex;gap:16px;flex-wrap:wrap;font:15px system-ui,sans-serif;margin-bottom:12px}
.brand{font:600 15px system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#7a4a1e;text-decoration:none}
.lede{font-size:1.15rem}.hero{width:100%;max-width:520px;border-radius:10px;display:block}.cap{font:13px system-ui,sans-serif;color:#6b6155}
.btn{display:inline-block;background:#7a4a1e;color:#fff;padding:12px 20px;border-radius:8px;text-decoration:none;font:600 16px system-ui,sans-serif;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}.card{background:#fff;border-radius:10px;padding:12px;text-decoration:none;color:inherit;box-shadow:0 1px 3px #0001}
.card img{width:100%;border-radius:8px;aspect-ratio:1;object-fit:cover}.card b{display:block;margin-top:8px}.card span{font:14px system-ui,sans-serif;color:#6b6155}
dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 16px}dt{font-weight:bold}dd{margin:0}footer{margin-top:50px;font:14px system-ui,sans-serif;color:#6b6155}"""
def page(path, title, desc, body, ld=None, img=None):
    url = SITE + path
    up = "../" * path.count("/")
    lds = "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in (ld or []))
    nav = "".join(f'<a href="{up}{c[0]}/">{E(c[1].split(" plans")[0].replace("DIY ",""))}</a>' for c in CATS) + f'<a href="{up}beginner-woodworking-plans/">Beginner plans</a>'
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">{f'<meta property="og:image" content="{SITE}{img}">' if img else ''}
<style>{CSS}</style>{lds}</head><body><main><a class=brand href="{up or './'}">Fern &amp; Fable plans</a><nav class=top>{nav}</nav>
{body}<footer>Fern &amp; Fable woodworking plans. Every plan is a digital PDF sold on Etsy; no physical item is shipped. Product photos are AI-generated renderings of the finished designs. <a href="{up}">All plans</a></footer></main></body></html>"""
    f = OUT / path / "index.html"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc, encoding="utf8")
    return url
def cards(slugs, up):
    return '<div class=grid>' + "".join(f'<a class=card href="{up}plans/{s}/"><img src="{up}img/{s}.jpg" alt="{E(by[s]["title"])} (AI rendering)" loading=lazy><b>{E(by[s]["title"])}</b><span>{E(by[s]["skill"].split(".")[0])}</span></a>' for s in slugs) + '</div>'

if OUT.exists():
    for x in OUT.iterdir():
        if x.name != ".git": shutil.rmtree(x) if x.is_dir() else x.unlink()
(OUT / "img").mkdir(parents=True)
urls = []
for p in plans:
    im = Image.open(p["photo"]).convert("RGB"); im.thumbnail((800, 800)); im.save(OUT / "img" / f"{p['slug']}.jpg", quality=82)
    dl = "".join(f"<dt>{k}</dt><dd>{E(v)}</dd>" for k, v in (("Size", p["size"]), ("Skill", p["skill"]), ("Materials cost", p["cost"])) if v)
    ins = "".join(f"<li>{E(b)}</li>" for b in p["inside"])
    eds = "".join(f"<li>{E(b)}</li>" for b in p["editions"])
    desc = f"{p['title']} woodworking plan (PDF): {p['intro'][:120].rsplit(' ',1)[0]}..."
    body = f"""<h1>{E(p['title'])} woodworking plan</h1>
<img class=hero src="../../img/{p['slug']}.jpg" alt="{E(p['title'])}, AI rendering of the finished design"><p class=cap>AI rendering of the finished design.</p>
<p class=lede>{E(p['intro'])}</p>
<a class=btn href="{E(p['etsy'])}" rel=noopener>See the plan and price on Etsy</a>
{f'<h2>At a glance</h2><dl>{dl}</dl>' if dl else ''}
{f'<h2>{E(p["insideH"])}</h2><ul>{ins}</ul>' if ins else ''}
{f'<h2>Editions</h2><ul>{eds}</ul>' if eds else ''}
<a class=btn href="{E(p['etsy'])}" rel=noopener>Get the {E(p['title'])} plan on Etsy</a>
<h2>More {E(p['cat'][1][0].lower()+p['cat'][1][1:])}</h2>{cards([s for s in p['cat'][4] if s != p['slug']][:6], '../../')}"""
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": f"{p['title']} woodworking plan (PDF)", "description": p["intro"],
           "image": f"{SITE}img/{p['slug']}.jpg", "brand": {"@type": "Brand", "name": "Fern & Fable"}, "url": p["url"]}]
    urls.append(page(f"plans/{p['slug']}/", f"{p['title']} Woodworking Plan (PDF) | Fern & Fable", desc, body, ld, f"img/{p['slug']}.jpg"))
for path, h1, sub, desc, slugs in CATS:
    body = f"<h1>{E(h1)}</h1><p class=lede>{E(desc)} Each plan is a step-by-step PDF with a shopping list, cut list and drawings, sold on Etsy.</p>{cards(slugs, '../')}"
    urls.append(page(f"{path}/", f"{h1} (PDF) | Fern & Fable", desc, body))
beg = [p["slug"] for p in plans if p["beginner"]]
body = ("<h1>Beginner woodworking plans</h1><p class=lede>These plans are marked Beginner in their Etsy listings. Each listing says which tools you need, "
        "so check the Skill line on the plan page before you start.</p>" + cards(beg, "../"))
urls.append(page("beginner-woodworking-plans/", "Beginner Woodworking Plans (PDF) | Fern & Fable", "Woodworking plans marked Beginner in their listings, with the tools each one needs.", body))
body = ("<h1>Woodworking plans by Fern &amp; Fable</h1><p class=lede>Step-by-step PDF plans for furniture, record storage and garden projects. "
        "Most come in editions sized to the timber sold in your country, in inches or millimetres.</p>" +
        "".join(f'<h2><a href="{c[0]}/">{E(c[1])}</a></h2>{cards(c[4], "")}' for c in CATS))
urls.insert(0, page("", "Woodworking Plans (PDF) for Furniture, Records and Garden | Fern & Fable", "Step-by-step woodworking plans in PDF: record storage, garden benches and planters, beds and furniture. Metric and imperial editions.", body))
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf8")
KEY = "312b0e34adcbf754230d51cadef7735b"
(OUT / f"{KEY}.txt").write_text(KEY, encoding="utf8")
(OUT / "google64fc2cf9ad130184.html").write_text("google-site-verification: google64fc2cf9ad130184.html", encoding="utf8")  # Search Console, keep
(OUT / ".nojekyll").write_text("", encoding="utf8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf8")
print(len(urls), "pages;", len(beg), "beginner")
