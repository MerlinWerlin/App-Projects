"""Build plans.json from the woodwork project's live Etsy listings (read-only source)."""
import json, re, pathlib
W = pathlib.Path(r"C:/Users/jared/Desktop/Woodworking project plans/woodworking-plans")
ids = dict(re.findall(r"^\| ([a-z0-9-]+) \| (\d{8,}) \|", (W/"etsy-upload/_joint-audit/ETSY-LISTING-IDS.md").read_text(encoding="utf8"), re.M))
ids.update({"cantilever-record-tower":"4638173722","honeycomb-wall-shelves":"4638177445","hifi-record-bench":"4638178713",
            "lp-speaker-stands":"4638178330","three-bin-store":"4638179684","dollhouse-bookshelf":"4638182759","lean-to-tool-shed":"4638182338",
            "cubby-house-sandpit":"4638426157","fold-down-wall-airer":"4638426685","y-post-clothesline":"4638424670",
            "timber-hoist-clothesline":"4638425098","pergola-clothesline":"4638425524"})
r2 = json.loads((W/"etsy-upload/_publish_round2.json").read_text(encoding="utf8"))
def parse(txt):
    sec = {}; cur = None
    for line in txt.splitlines():
        if line.startswith("## "):
            h = line[3:].split()[0].upper(); cur = h if h in ("TITLE","DESCRIPTION") else None
            if cur: sec[cur] = []
            continue
        if re.fullmatch(r"[A-Z][A-Z ()]+", line.strip()) and line.strip() in ("TITLE","PRICE","DESCRIPTION") or line.startswith("TAGS"):
            cur = line.split()[0]; sec[cur] = []; continue
        if cur: sec[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in sec.items()}
out = []; miss = []
for slug, lid in ids.items():
    f = W/"etsy-upload"/slug/"3-listing-text.txt"
    if f.exists():
        s = parse(f.read_text(encoding="utf8")); title, price, desc = s.get("TITLE",""), s.get("PRICE",""), s.get("DESCRIPTION","")
    elif slug in r2:
        e = r2[slug]; title, desc = e.get("title",""), e.get("desc",""); price = e.get("price","")
    else:
        miss.append(slug); continue
    lines = desc.splitlines()
    para = []
    for l in lines:
        if not l.strip(): break
        para.append(l.strip())
    intro = " ".join(para)
    grab = lambda key: next((l.split(":",1)[1].strip() for l in lines if l.startswith(key+":")), "")
    inside_hdr = next((l for l in lines if l.startswith("WHAT'S INSIDE") or l.startswith("WHAT’S INSIDE")), "")
    inside = []
    if inside_hdr:
        i = lines.index(inside_hdr)+1
        while i < len(lines) and lines[i].strip().startswith("•"):
            inside.append(lines[i].strip().lstrip("•").strip()); i += 1
    editions = [l.strip()[2:].strip() for l in lines if l.strip().startswith("- ")]
    ph = W/"etsy-upload"/slug/"2-listing-photos"
    photo = next((x for x in (ph/"upload-jpg"/"00-main-square.jpg", ph/"00-main-square.jpg") if x.exists()), ph/"none")
    out.append({"slug": slug, "etsyId": lid, "url": f"https://www.etsy.com/listing/{lid}",
                "etsyTitle": title, "name": title.split("|")[0].replace("Woodworking Plan PDF","").replace("Plans PDF","").replace("Plan PDF","").replace("PDF","").strip(" -"),
                "price": price or "", "intro": intro, "size": grab("SIZE"), "cost": grab("COST"), "skill": grab("SKILL"),
                "insideTitle": inside_hdr, "inside": inside, "editions": editions,
                "photo": str(photo) if photo.exists() else ""})
pathlib.Path(__file__).with_name("plans.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
print(len(out), "plans; missing:", miss)
for p in out: print(f"{p['slug'][:24]:24} | {p['name'][:40]:40} | {p['price']:8} | skill:{p['skill'][:30]!r} | inside:{len(p['inside'])} | photo:{bool(p['photo'])}")
