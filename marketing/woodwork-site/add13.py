"""Add the 70 plans that went live 26, 27 and 29 Dec 2026. Facts only from each plan's Etsy listing text."""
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
mitre-saw-station 4648859953 mitre-saw-station Miter Saw Station
fence-tool-locker 4649298902 fence-tool-locker Slim Garden Tool Locker
rainwater-tank-screen 4649299462 rainwater-tank-screen Rainwater Tank Screen with Gate
van-drawers 4649300080 van-drawers Van and SUV Cargo Drawers
letterbox-lift-lid 4649309191 letterbox-lift-lid Slatted Letterbox with Lift-Up Lid
fence-chalkboard 4649301056 fence-chalkboard Outdoor Fence Chalkboard
key-house-shelf 4649301344 key-house-shelf House-Shaped Key Holder Shelf
key-slat-panel 4649302086 key-slat-panel Slatted Key Holder Panel
hall-mirror-shelf 4649302386 hall-mirror-shelf Entryway Mirror Shelf
knife-striped-block 4649302670 knife-striped-block Striped Knife Block
knife-wall-rail 4649302958 knife-wall-rail Magnetic Knife Rail with Shelf
bird-bath-pedestal 4650596170 bird-bath-pedestal Slatted Bird Bath Stand
bird-bath-planter 4650596912 bird-bath-planter Bird Bath Planter Box
bird-bath-three-posts 4650597902 bird-bath-three-posts Three Bird Baths on Posts
duck-house 4650605145 duck-house Duck House for Four Ducks
berry-tubs 4650606061 berry-tubs Barrel-Style Planter Tubs (Set of 3)
knife-magnet-stand 4650599862 knife-magnet-stand Magnetic Knife Block with Board Rack
letterbox-brick 4650600732 letterbox-brick Wooden Front for a Brick Letterbox
boat-sandpit 4650601260 boat-sandpit Boat Sandpit with Cover
dog-sun-lounge 4650608947 dog-sun-lounge Outdoor Dog Bed with Shade Roof
walk-in-aviary 4650602726 walk-in-aviary Walk-In Aviary
table-saw-bench 4650603588 table-saw-bench Rolling Table Saw Bench
sanding-table 4650610891 sanding-table Downdraft Sanding Table
stacking-shoe-rack 4650611727 stacking-shoe-rack Stacking Shoe Rack
jewellery-organiser 4650605462 jewellery-organiser Wall Jewelry Organizer
coffee-bar 4650613133 coffee-bar Coffee Bar Cabinet
closing-window-shutters 4650606926 closing-window-shutters Closing Window Shutters
mud-kitchen 4650607880 mud-kitchen Mud Kitchen
small-greenhouse 4650615271 small-greenhouse Small Walk-In Greenhouse
chicken-coop 4650609328 chicken-coop Chicken Coop with Run
outdoor-kitchen 4650616687 outdoor-kitchen Outdoor Kitchen Benches
bird-feeder 4650697377 bird-feeder Hanging Bird Feeder with Post
slat-sunset-art 4650690182 slat-sunset-art Wood Slat Sunset Wall Art
floating-shelves 4650698611 floating-shelves Floating Shelves (Set of 3)
corner-shelf 4650691344 corner-shelf Five-Tier Corner Shelf
tilted-book-boxes 4650864018 tilted-book-boxes Tilted Book Boxes (Set of 3)
black-diamond-plant-shelf 4650864612 black-diamond-plant-shelf Black Diamond Plant Shelf
slat-loop-shelf 4650873543 slat-loop-shelf Two Boxes on Slats Wall Shelf
tall-post-plant-shelf 4650865708 tall-post-plant-shelf Tall Plant Shelf
stepped-slat-shelf 4650866296 stepped-slat-shelf Stepped Slat Shelf"""
# listings that give sizes or costs over several lines, joined by hand
FIX={"fence-tool-locker":{"size": "Width × depth × height: US 44-7/8 × 10-3/4 × 75-7/8 in · AU 1117 × 276 × 1859 mm · UK 1011 × 306 × 1865 mm · EU, DE 1115 × 276 × 1860 mm", "cost": "materials about US $329–551 · AU $540–759 · UK £279–416 · EU, DE €333–588. Fixing, one of three ways, about US $8–52 · AU $8–123 · UK £6–59 · EU, DE €6–60. Stain, drill bits and small things about US $76–122 · AU $237–289 · UK £54–92 · EU, DE €54–95. Tools not included"},
 "rainwater-tank-screen":{"size": "Made to your tank. Example, length × depth from the wall × height: US 111-1/2 × 37 × 84-1/2 in · AU 3210 × 1085 × 2205 mm · UK 2000 × 1065 × 1457 mm · EU, DE 1885 × 1022 × 1398 mm", "cost": "materials for the example in each edition about US $489–803 · AU $1,182–1,506 · UK £367–577 · EU, DE €388–682. The Australian and US examples are bigger tanks. Stain, drill bits and tools not included"},
 "van-drawers":{"size": "As drawn, box without side bins, width × length × height: US 40 × 35-1/2 × 11-5/8 in · AU, UK, EU, DE 1000 × 892 × 298 mm. The tables cover widths of 32–52 in (800–1300 mm) and lengths of 27-1/2–43-1/2 in (692–1092 mm)", "cost": "materials for the drawn size about US $267–629 · AU $373–692 · UK £201–410.50 · EU, DE €312.50–605. Varnish, hole saw, drill bits and sandpaper about US $52–104 · AU $68–134 · UK £39–79 · EU, DE €45–92. Other tools not included"},
 "letterbox-lift-lid":{"size": "Width × depth × height at the back: US 15-3/8 × 15-7/8 × 50 in · AU 390 × 408 × 1260 mm · UK 410 × 408 × 1272 mm · EU, DE 408 × 406 × 1259 mm"},
 "fence-chalkboard":{"size": "With the roof, width × height: US 49-1/4 × 24-5/8 in · AU 1240 × 621 mm · UK 1230 × 631 mm · EU, DE 1240 × 631 mm. Drawing area: US 46-1/4 × 17-7/8 in · AU 1156 × 445 mm · UK 1146 × 459 mm · EU, DE 1158 × 431 mm"},
 "key-house-shelf":{"size": "Width × depth × height: US 20-1/2 × 4 × 22-9/16 in · AU 529 × 102 × 577 mm · UK 528 × 106 × 575 mm · EU, DE 530 × 108 × 578 mm", "cost": "materials about US $40–79 · AU $57–103 · UK £33–65 · EU €33–66 · DE €34–67. Stain, oil or varnish, drill bits and sandpaper about US $37–76 · AU $63–121 · UK £33–70 · EU, DE €38–79. Tools not included"},
 "key-slat-panel":{"size": "Width × depth × height: US 27-1/8 × 6-3/4 × 23-1/2 in · AU 702 × 164 × 595 mm · UK 678 × 168 × 595 mm · EU, DE 702 × 162 × 595 mm", "cost": "materials about US $58–121 · AU $121–189 · UK £71–121 · EU, DE €64.50–118. Paint, stain, oil or varnish, drill bits and sandpaper about US $38–79 · AU $69–132 · UK £36–76 · EU, DE €42–87. Other tools not included"},
 "hall-mirror-shelf":{"size": "Width × depth × height: US 22 × 7-3/4 × 27-1/2 in · AU 560 × 197 × 700 mm · UK 576 × 200 × 700 mm · EU, DE 560 × 198 × 700 mm", "cost": "materials with the mirror about US $72–139 · AU $104–208 · UK £70–117 · EU, DE €59–114. Stain, oil or varnish, drill bits, sandpaper and felt pads about US $34–71 · AU $60–116 · UK £32–68 · EU, DE €37–77. Other tools not included"},
 "knife-striped-block":{"size": "Width × depth × height: US 13-1/2 × 11 × 11-5/16 in · AU 330 × 280 × 286 mm · UK 350 × 288 × 288 mm · EU, DE 310 × 280 × 285 mm", "cost": "materials about US $45–86 · AU $72–129 · UK £46–70 · EU, DE €36–72. Stain, varnish or oil, drill bits and sandpaper about US $35–73 · AU $59–116 · UK £32–68 · EU, DE €37–77. Other tools not included"},
 "knife-wall-rail":{"size": "Width × depth × height: US 28-1/4 × 5-1/2 × 4-1/4 in · AU 720 × 140 × 109 mm · UK 720 × 144 × 114 mm · EU, DE 720 × 140 × 114 mm", "cost": "materials about US $49–99 · AU $66–134 · UK £50–96 · EU, DE €45–93. Stain, varnish or oil, drill bits, bit extension and sandpaper about US $46–94 · AU $76–150 · UK £41–87 · EU, DE €47–98. Other tools not included"},
 "letterbox-on-post":{"size":"Roof width × roof length × height: US 16-5/8 × 18-1/2 × 50-11/16 in · AU 430 × 475 × 1285 mm · UK 447 × 490 × 1291 mm · EU, DE 456 × 485 × 1283 mm"},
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
FIX.update({
 "bird-bath-planter":{"size":"Box with capping, length × width × height: US 26 × 26 × 12-1/2 in · AU 660 × 660 × 326 mm · UK 660 × 660 × 352 mm · EU, DE 658 × 658 × 324 mm. The rim of the bowl is about 895 mm (35 in) above the ground"},
 "bird-bath-three-posts":{"size":"Bowl rims above the mulch, about: US 19-1/2, 28-1/2 and 38-1/2 in · AU, UK 500, 725 and 980 mm · EU, DE 500, 725 and 990 mm"},
 "berry-tubs":{"size":"Across the top, large / medium / small: US 20-1/16 / 16-13/16 / 13-1/2 in · AU 515 / 433 / 343 mm · UK, EU, DE 522 / 433 / 343 mm. Height: US 16-1/2 / 13-3/4 / 11 in · AU, UK, EU, DE 420 / 350 / 280 mm"},
 "letterbox-brick":{"size":"Made to your letterbox. Hole width: US 9-1/4–14-1/2 in · AU, UK, EU, DE 232–370 mm. Hole height: US 6–7-3/4 in · others 150–200 mm. Hole depth: US 12–16-3/4 in · others 300–450 mm","cost":"front and door about US $111–198 · AU $146–238 · UK £84–154 · EU, DE €74–145. Lid about US $54–109 · AU $78–111 · UK £49–86 · EU, DE €41–74"},
 "closing-window-shutters":{"size":"Made to your window: openings 600 to 1200 mm wide and 700 to 1200 mm high (US edition: 24 to 47 in wide, 28 to 47 in high), at least as high as wide","cost":"on a wooden wall about US $109–195 · AU $125–215 · UK £88–130 · EU €92–151. On brick about US $116–208 · AU $147–246 · UK £103–151 · EU €110–183. Stain about US $30–50 · AU $56–72 · UK £32–46 · EU €13–22"},
 "mud-kitchen":{"cost":"wood and hardware about US $91–259 · AU $197–298 · UK £167–260 · EU €142–258. Stain, paint and glue about US $39–79 · AU $61–111 · UK £26–54 · EU €28–60"},
 "outdoor-kitchen":{"size":"Fridge bench 1600 × 716 × 960 mm (about 63 × 28 × 38 in), sink bench 950 × 716 × 960 mm (about 37 × 28 × 38 in). UK, Europe and German editions differ slightly","cost":"fridge bench about US $280–676 · AU $638–939 · UK £406–638 · EU €345–638. Sink bench with sink and tap about US $324–724 · AU $606–1,041 · UK £357–633 · EU €321–645"}})
FIX.update({
 "tilted-book-boxes": {
  "size": "Width × height × depth. Large box (2): US 14 × 14 × 7-1/4 in · AU 360 × 360 × 184 mm · UK, EU, DE 360 × 360 × 200 mm. Small box (1): US 12 × 12 × 7-1/4 in · AU 300 × 300 × 184 mm · UK, EU, DE 300 × 300 × 200 mm. Whole group on the wall: about 951 × 915 mm (37-3/16 × 36-1/8 in)"
 },
 "black-diamond-plant-shelf": {
  "size": "Width × height × depth, with the shelves: US 41-3/16 × 38-3/16 × 7 in · AU 1037 × 962 × 178 mm · UK 1037 × 962 × 180 mm · EU, DE 1037 × 962 × 176 mm. For pots with saucers up to 13 cm (5 in) wide"
 },
 "slat-loop-shelf": {
  "size": "Width × height × depth: US 33 × 35-1/2 × 8 in · AU 842 × 900 × 202 mm · UK 838 × 900 × 162 mm · EU, DE 842 × 900 × 190 mm"
 },
 "tall-post-plant-shelf": {
  "size": "Width × height × depth: US 30-1/4 × 67 × 8 in · AU 770 × 1700 × 203 mm · UK 770 × 1700 × 218 mm · EU, DE 770 × 1700 × 220 mm. For pots with a saucer up to 15 cm (5-1/2 in) wide"
 },
 "stepped-slat-shelf": {
  "size": "Width × height × depth: US 25-1/2 × 42-1/2 × 8 in · AU 644 × 1090 × 203 mm · UK 643 × 1090 × 162 mm · EU, DE 645 × 1090 × 190 mm. For small plants on saucers up to 13 cm (5 in) wide"
 }
})
def tidy(v):  # "17 in (US) · 432 mm (AU)" -> "US 17 in · AU 432 mm"; EU and DE joined when they match
    parts=[]
    for x in v.split(" · "):
        m=re.fullmatch(r"(.*) \((US|AU|UK|EU|DE)\)",x.strip())
        if not m: return v
        parts.append([m[2],re.sub(r"^(US|AU)(?=\$)","",m[1])])
    if len(parts)==5 and parts[3][1]==parts[4][1]: parts=parts[:3]+[["EU, DE",parts[3][1]]]
    return " · ".join(a+" "+b for a,b in parts)
def auto(L):  # the round 5 layout: "SIZE, width × depth: ..." and "COST of materials, about: ..." + "ALSO NEEDED, about: ..."
    o={}
    for n,x in enumerate(L):
        m=re.match(r"SIZE(?:,| of the)\s*(.*?): (.*)",x)
        if m: o["size"]=(m[1][0].upper()+m[1][1:])+": "+tidy(re.sub(r"EU (.*?) · DE \1$",r"EU, DE \1",m[2]))
        m=re.match(r"COST of materials, about: (.*)",x)
        if m:
            a=re.match(r"ALSO NEEDED, about: (.*)",L[n+1]); things,rest=L[n+2].strip("()").split("; ",1)
            o["cost"]=f"materials about {tidy(m[1])}. {things[0].upper()+things[1:]} about {tidy(a[1])}. {rest[0].upper()+rest[1:]}"
    return o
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
    p=out[-1]; p.update(auto(L)); p.update(FIX.get(s,{}))
    if len(p["intro"])<90: p["intro"]+=" "+L[L.index("")+1]
    print(s,"|",p["size"][:70],"|",p["skill"][:45],"|",p["cost"][:40],"|",pages,len(ins),len(p["editions"]),"|",p["intro"][-60:])
(H/"plans.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8"); print(len(out))
