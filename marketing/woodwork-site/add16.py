"""Add the 16 plans that went live 23 Dec 2026. Facts only from each plan's Etsy listing text."""
import json,re,pathlib
H=pathlib.Path(__file__).parent; W=pathlib.Path(r"C:/Users/jared/Desktop/Woodworking project plans/woodworking-plans/etsy-upload")
IDS="""montessori-floor-bed 4646534650 Montessori Floor Bed
litter-box-cabinet 4646535902 Hidden Litter Box Cabinet
bookcase-headboard-bed 4646545227 Bookcase Headboard Bed
hose-box-seat 4646546351 Hose Box Seat
chabudai-low-table 4646546891 Chabudai Folding Low Table
fire-pit-benches 4646548061 Curved Fire Pit Benches
pet-steps 4646540118 Pet Steps
slatted-bath-bench 4646540622 Slatted Bath Bench
garden-tool-cart 4646550653 Garden Tool Cart
rabbit-hutch-run 4646551277 Rabbit Hutch and Run
timber-clothesline 4646543144 Old-Fashioned Timber Clothesline
toddler-kitchen-tower 4646552365 Toddler Kitchen Tower
trestle-desk 4646553557 Trestle Desk
corner-banquette 4646545516 Corner Banquette
bird-feeding-station 4646554551 Bird Feeding Station
trellis-privacy-planter 4646546628 Trellis Privacy Planter"""
old=json.loads((H/"plans.json").read_text(encoding="utf8")); slugs={l.split()[0] for l in IDS.splitlines()}
out=[p for p in old if p["slug"] not in slugs]
for l in IDS.splitlines():
    s,i,name=l.split(" ",2); t=(W/s/"3-listing-text.txt").read_text(encoding="utf8")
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
    ph=W/s/"2-listing-photos/upload-jpg/00-main-square.jpg"; assert ph.exists()
    out.append(dict(slug=s,etsyId=i,url=f"https://www.etsy.com/listing/{i}",etsyTitle=sec["Title"].strip(),name=name,price="",intro=" ".join(L[:L.index("")]),
      size=grab("SIZE"),cost=grab("COST"),skill=grab("SKILL"),insideTitle=f"WHAT'S INSIDE ({pages} pages)",inside=ins,
      editions=[re.sub(r"^[-•] ","",x) for x in L if re.match(r"[-•] [\U0001F1E6-\U0001F1FF]",x)],photo=str(ph)))
    p=out[-1]; print(s,"|",p["size"][:70],"|",p["skill"][:45],"|",p["cost"][:40],"|",pages,len(ins),len(p["editions"]),"|",p["intro"][-60:])
(H/"plans.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8"); print(len(out))
