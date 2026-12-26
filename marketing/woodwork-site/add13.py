"""Add the 31 plans that went live 26 Dec 2026. Facts only from each plan's Etsy listing text."""
import json,re,pathlib
H=pathlib.Path(__file__).parent; W=pathlib.Path(r"C:/Users/jared/Desktop/Woodworking project plans/woodworking-plans/etsy-upload")
# site slug, Etsy ID, source folder, name (two site slugs differ on purpose: no "possum-proof" claim, no Esky brand name)
IDS="""bike-shelter 4648597681 bike-shelter Bike Shelter
garden-bar-cart 4648590622 garden-bar-cart Garden Bar Cart
backyard-beehive 4648598801 backyard-beehive Backyard Beehive
hexagon-picnic-table 4648599151 hexagon-picnic-table Hexagon Picnic Table
raised-garden-bed-mesh-lid 4648592282 possum-proof-veggie-box Raised Garden Bed with Hinged Mesh Lid
surfboard-rack 4648592536 surfboard-rack Surfboard Rack
wishing-well-planter 4648600393 wishing-well-planter Wishing Well Planter
cooler-cabinet 4648593516 esky-cabinet Cooler Cabinet
folding-camp-table 4648593804 folding-camp-table Folding Camp Table
folding-sawhorses 4648594052 folding-sawhorses Folding Sawhorses
nest-box-set 4648602281 nest-box-set Nest Box Set
monitor-stand-drawer 4648594918 monitor-stand-drawer Monitor Stand with Drawer
umbrella-stand 4648602835 umbrella-stand Umbrella Stand
stacking-stools 4648605524 stacking-stools Stacking Stools with Cushions
window-flower-boxes 4648620717 window-flower-boxes Window Flower Box
window-shutters 4648621107 window-shutters Board and Batten Window Shutters
picket-fence-gate 4648614002 picket-fence-gate Picket Fence and Gate
hanging-basket-tree 4648769507 hanging-basket-tree Hanging Basket Tree
clamp-rack 4648770097 clamp-rack Wall-Mounted Clamp Racks
letterbox-on-post 4648846026 letterbox-on-post Wooden Letterbox on a Post
tub-rack 4648846610 tub-rack Storage Tub Rack
window-catio 4648855455 window-catio Window Catio
router-table-cabinet 4648856135 router-table-cabinet Rolling Router Table Cabinet
fold-down-workbench 4648856451 fold-down-workbench Fold-Down Workbench
solid-workbench 4648857009 solid-workbench Garage Workbench with Vise
bike-wall-hanger 4648857317 bike-wall-hanger Bike Wall Hanger
umbrella-stand-planter 4648849506 umbrella-stand-planter Patio Umbrella Planter Box
fire-pit-table-lid 4648849912 fire-pit-table-lid Fire Pit Table Lid
veranda-post-table 4648858857 veranda-post-table Porch Post Table
fishing-rod-rack 4648850930 fishing-rod-rack Fishing Rod Rack
mitre-saw-station 4648859953 mitre-saw-station Miter Saw Station"""
# listings that give sizes or costs over several lines, joined by hand
FIX={"letterbox-on-post":{"size":"Roof width × roof length × height: US 16-5/8 × 18-1/2 × 50-11/16 in · AU 430 × 475 × 1285 mm · UK 447 × 490 × 1291 mm · EU, DE 456 × 485 × 1283 mm"},
 "tub-rack":{"size":"Example rack for 12 tubs, width × depth × height: US 66 × 26-1/2 × 71 in · AU 1469 × 580 × 1650 mm · UK 1496 × 661 × 1483 mm · EU, DE 1370 × 533 × 1934 mm. Yours depends on your tubs","cost":"materials for the example about US $68–119 · AU $186.50–239 · UK £84.50–116 · EU, DE €121–186. Wall screws or fixings, drill bits and sandpaper about US $24–48 · AU $31–69 · UK £18–40 · EU, DE €21–46. Tubs and tools not included"},
 "window-catio":{"size":"Roof width × depth × height, with the sill at 865 mm (33-3/4 in): US 50 × 24-1/4 × 80-7/8 in · AU 1316 × 624 × 2079 mm · UK 1330 × 638 × 2084 mm · EU, DE 1280 × 658 × 2080 mm"},
 "router-table-cabinet":{"size":"Length × depth × height: US 40 × 22 × 36 in · AU, UK, EU, DE 1000 × 560 × 900 mm","cost":"materials about US $310.50–524 · AU $516–777 · UK £248.50–467 · EU, DE €368.50–662. Switch, varnish, wax, hole saw, drill bits and sandpaper about US $70–139 · AU $121–241 · UK £75–142 · EU, DE €88–181. Router, bits and tools not included"},
 "fold-down-workbench":{"size":"Open, length × depth × height: US 60 × 29-5/8 × 36 in · AU, UK, EU, DE 1500 × 743 × 900 mm. Folded, from the wall: US 10-1/4 in · AU 253 mm · UK 259 mm · EU, DE 271 mm","cost":"materials about US $136.50–230 · AU $232–364 · UK £123.50–216 · EU, DE €213–346. Oil or varnish, drill bits and sandpaper about US $34–69 · AU $50–94 · UK £25–51 · EU, DE €27–54. Tools not included"},
 "solid-workbench":{"size":"Length × depth × height: US 70 × 27-1/2 × 34-1/2 in · AU 1750 × 700 × 880 mm · UK 1750 × 725 × 880 mm · EU, DE 1750 × 658 × 880 mm","cost":"materials about US $98.50–163 · AU $306.50–392 · UK £133.30–189 · EU, DE €199.20–273.40. Vise, oil or varnish, drill bits and small parts about US $81–233 · AU $113–327 · UK £69–183 · EU, DE €93–225. Tools not included"},
 "bike-wall-hanger":{"size":"Width × depth × height: US 28 × 18-1/4 × 8 in · AU 700 × 469 × 203 mm · UK 700 × 468 × 218 mm · EU, DE 720 × 468 × 218 mm","cost":"materials about US $34–69 · AU $63–95 · UK £42–67 · EU, DE €44–78. Bit holder, stain, oil, plugs, drill bits and sandpaper about US $34–73 · AU $57–113 · UK £30–67 · EU, DE €36–75. Tools not included"},
 "umbrella-stand-planter":{"size":"At the rim, width × depth × height: US 28-1/4 × 28-1/4 × 18-1/4 in · AU 720 × 720 × 462 mm · UK 720 × 720 × 470 mm · EU, DE 720 × 720 × 469 mm"},
 "fire-pit-table-lid":{"size":"Across both halves, small / medium / large: US 34 / 45 / 56 in · AU 860 / 1150 / 1440 mm · UK, EU, DE 890 / 1190 / 1490 mm"},
 "veranda-post-table":{"size":"Across × height: US 32-1/2 × 42 in · AU 820 × 1043 mm · UK 820 × 1059 mm · EU, DE 810 × 1057 mm"},
 "clamp-rack":{"size":"One rack, width × depth × height: US 36-1/2 × 5-3/4 × 5-1/2 in · AU 860 × 149 × 140 mm · UK 910 × 150 × 144 mm · EU, DE 1020 × 148 × 140 mm","cost":"both racks about US $34–58 · AU $68–91 · UK £33–48 · EU, DE €38–64. Long bit holder, drill bits, plugs, sandpaper and oil about US $25–60 · AU $35–89 · UK £20–58 · EU, DE €25–66. Tools not included"},
 "bike-shelter":{"size":"Roof width × roof length × height: US 82 × 94-9/16 × 82-5/8 in · AU 2057 × 2364 × 2099 mm · UK 2065 × 2364 × 2115 mm · EU, DE 2098 × 2307 × 2115 mm"},
 "backyard-beehive":{"size":"Roof: US 21-1/8 × 25-1/8 in · AU 536 × 638 mm · UK 564 × 566 mm · EU 564 × 632 mm · DE 564 × 614 mm. Height: US 46-3/4 in · AU 1161 mm · UK 1121 mm · EU 1178 mm · DE 1213 mm",
  "cost":"materials about US $185–294 · AU $421–572 · UK £254–340 · EU €240–335 · DE €256–359. Frames and other hive parts are extra: about US $210–280 · AU $285–420 · UK £96–164 · EU €98–157 · DE €107–164"},
 "hexagon-picnic-table":{"size":"Across the flats: US 86-7/8 in · AU 2227 mm · UK 2317 mm · EU, DE 2227 mm. Corner to corner: US 100-5/16 in · AU 2572 mm · UK 2676 mm · EU, DE 2572 mm. Table 29-1/2 in / 745 mm high"},
 "raised-garden-bed-mesh-lid":{"size":"Length × depth: US 54-1/2 × 29-1/2 in · AU 1428 × 750 mm · UK 1470 × 750 mm · EU, DE 1443 × 750 mm. Rim about 33-1/2 in / 850 mm high"},
 "nest-box-set":{"size":"Biggest of the three bodies, width × depth without the roof: US 7-1/4 × 7 in · AU 184 × 178 mm · UK 194 × 185 mm · EU, DE 200 × 176 mm"},
 "window-flower-boxes":{"size":"Made to your window, any length: US 26–74 in · AU 660–1920 mm · UK, EU, DE 660–1860 mm. Height × how far it sticks out: US 7-1/8 × 12-1/2 in · AU 184 × 334 mm · UK 204 × 335 mm · EU, DE 204 × 332 mm"},
 "window-shutters":{"size":"Made to your window, any height: US 20–72 in · AU, UK, EU, DE 500–1800 mm. Width of one shutter with 3 / 4 / 5 boards: US 10-3/4 / 14-3/8 / 18 in · AU 278 / 372 / 466 mm · UK, EU, DE 308 / 412 / 516 mm","cost":"materials for the pair in the plan about US $50–79 · AU $84–119 · UK £59–84 · EU, DE €62–94. Stain, sealant, drill bits and sandpaper about US $78–121 · AU $99–155 · UK £59–97 · EU, DE €43–73. Tools not included"},
 "picket-fence-gate":{"size":"Each panel, middle of post to middle of post: US 8 ft · AU, UK 2400 mm · EU, DE 2500 mm. Height with caps: US 37-3/4 in · AU 930 mm · UK, EU, DE 940 mm. Gate opening: US 40-1/2 in · AU 1048 mm · UK 1025 mm · EU, DE 950 mm","cost":"example with 4 panels and a gate about US $442–681 · AU $873–1,345 · UK £427–771 · EU, DE €582–984. Paint, drill bits and tools not included"},
 "folding-camp-table":{"size":"Open, length × depth × height: US 27-13/16 × 20 × 16-11/16 in · AU 712 × 500 × 423 mm · UK 762 × 500 × 441 mm · EU, DE 672 × 490 × 400 mm. Folded: about 4 in / 103 to 110 mm thick"}}
old=json.loads((H/"plans.json").read_text(encoding="utf8")); slugs={l.split()[0] for l in IDS.splitlines()}
out=[p for p in old if p["slug"] not in slugs]
for l in IDS.splitlines():
    s,i,src,name=l.split(" ",3); t=(W/src/"3-listing-text.txt").read_text(encoding="utf8")
    sec=dict(re.findall(r"^## (\w+)[^\n]*\n(.*?)(?=^## |\Z)",t,re.M|re.S)); L=[x.strip() for x in sec["Description"].strip().splitlines()]
    def grab(k):
        for n,x in enumerate(L):
            if re.match(k+r"\b",x):
                if ":" in x: return x.split(":",1)[1].strip()
                return L[n+1]
        return ""
    ih=next(n for n,x in enumerate(L) if x.startswith("WHAT'S INSIDE") or x.startswith("INSIDE THE")); ins=[]
    for x in L[ih+1:]:
        if not x.startswith("•"): break
        ins.append(x.lstrip("• "))
    pages=re.search(r"\d+",L[ih]).group()
    ph=W/src/"2-listing-photos/upload-jpg/00-main-square.jpg"; assert ph.exists()
    out.append(dict(slug=s,etsyId=i,url=f"https://www.etsy.com/listing/{i}",etsyTitle=sec["Title"].strip(),name=name,price="",intro=" ".join(L[:L.index("")]),
      size=grab("SIZE"),cost=grab("COST"),skill=grab("SKILL"),insideTitle=f"WHAT'S INSIDE ({pages} pages)",inside=ins,
      editions=[re.sub(r"^[-•] ","",x) for x in L if re.match(r"[-•] [\U0001F1E6-\U0001F1FF]",x)],photo=str(ph)))
    p=out[-1]; p.update(FIX.get(s,{}))
    if len(p["intro"])<90: p["intro"]+=" "+L[L.index("")+1]
    print(s,"|",p["size"][:70],"|",p["skill"][:45],"|",p["cost"][:40],"|",pages,len(ins),len(p["editions"]),"|",p["intro"][-60:])
(H/"plans.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8"); print(len(out))
