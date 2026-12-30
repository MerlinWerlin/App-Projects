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
  "Woodworking plans for the garden: benches, a hexagon picnic table, planters, a raised bed with mesh lid, a hanging basket tree, a patio umbrella planter box, a fire pit table lid, a porch post table, a rainwater tank screen, a small greenhouse, barrel-style planter tubs, outdoor kitchen benches, log store and bin store.",
  ["four-board-bench","garden-bar","planter-bench","plant-ladder","log-store","arbour-bench","cushion-deck-box","spiral-plant-stand","tree-bench","three-bin-store","hose-box-seat","fire-pit-benches","trellis-privacy-planter","hexagon-picnic-table","garden-bar-cart","raised-garden-bed-mesh-lid","wishing-well-planter","cooler-cabinet","folding-camp-table","hanging-basket-tree","umbrella-stand-planter","fire-pit-table-lid","veranda-post-table","rainwater-tank-screen","small-greenhouse","berry-tubs","outdoor-kitchen"]),
 ("fence-gate-window-box-plans", "Fence, gate, letterbox and window box plans", "A picket fence, a gate, letterboxes, window boxes and shutters for the front of the house",
  "Woodworking plans for the front of the house: a picket fence with arched gate, a Z-brace garden gate, two wooden letterboxes (mailboxes), a wooden front for a brick mailbox, window flower boxes, fixed shutters and shutters that close.",
  ["picket-fence-gate","z-brace-garden-gate","letterbox-on-post","letterbox-lift-lid","letterbox-brick","window-flower-boxes","window-shutters","closing-window-shutters"]),
 ("bird-house-beehive-plans", "Bird house, feeder and beehive plans", "Nest boxes, feeding tables and a hive you can build",
  "Woodworking plans for garden wildlife: a set of three nest boxes, a hanging bird feeder with its post, a bird feeding table, a bird feeding station and a backyard beehive.",
  ["nest-box-set","bird-feeder","bird-feeding-table","bird-feeding-station","backyard-beehive"]),
 ("bird-bath-plans", "Bird bath plans", "Wooden stands, a planter and posts for a bird bath bowl",
  "Woodworking plans for bird bath stands: a slatted pedestal, a flower box with a bird bath in the middle and a set of three posts at different heights. You build the wooden part and add a bought bowl.",
  ["bird-bath-pedestal","bird-bath-planter","bird-bath-three-posts"]),
 ("chicken-coop-aviary-plans", "Chicken coop, duck house and aviary plans", "Backyard housing for hens, ducks and small birds",
  "Woodworking plans for backyard birds: a chicken coop with run for three hens, a duck house for four ducks and a walk-in aviary for finches and canaries.",
  ["chicken-coop","duck-house","walk-in-aviary"]),
 ("outdoor-play-plans", "Sandpit, mud kitchen and cubby house plans", "Backyard play projects for kids",
  "Woodworking plans for backyard play: a boat sandpit with a cover, a mud kitchen, a cubby house with sandpit and an outdoor chalkboard for the fence.",
  ["boat-sandpit","mud-kitchen","cubby-house-sandpit","fence-chalkboard"]),
 ("workbench-plans", "Workbench and workshop plans", "Workbenches, a router table, a miter saw station and shop storage",
  "Woodworking plans for the workshop: a solid workbench with a vise, a fold-down wall workbench, a rolling router table cabinet, a miter saw station, a rolling table saw bench, a downdraft sanding table, folding sawhorses and clamp racks.",
  ["solid-workbench","fold-down-workbench","mitre-saw-station","table-saw-bench","router-table-cabinet","sanding-table","folding-sawhorses","clamp-rack"]),
 ("garage-shed-plans", "Garage and shed storage plans", "Bike, board, tub, rod, tool and van storage",
  "Woodworking plans for garage and shed storage: a rack for twelve storage tubs, a bike wall hanger, a bike shelter, a fishing rod rack, a surfboard rack, a slim garden tool locker, a lean-to tool shed, a garden tool cart and cargo drawers for a van or SUV.",
  ["tub-rack","bike-wall-hanger","bike-shelter","fishing-rod-rack","surfboard-rack","fence-tool-locker","lean-to-tool-shed","garden-tool-cart","van-drawers"]),
 ("clothesline-plans", "DIY clothesline and airer plans", "Timber washing lines and a wall airer you can build",
  "Woodworking plans for drying washing: a fold-down wall airer, a Y-post clothesline, a timber hoist, a pergola clothesline and an old-fashioned post clothesline.",
  ["fold-down-wall-airer","y-post-clothesline","timber-hoist-clothesline","pergola-clothesline","timber-clothesline"]),
 ("bed-plans", "DIY bed and bedroom plans", "Beds, a daybed and an end-of-bed bench",
  "Woodworking plans for the bedroom: a floating king bed, a queen bed with bookcase headboard, a Montessori floor bed, a daybed, an end-of-bed bench and a wall jewelry organizer.",
  ["floating-king-bed","king-bed-slat-headboard","slat-back-daybed","end-of-bed-shoe-bench","bookcase-headboard-bed","montessori-floor-bed","jewellery-organiser"]),
 ("furniture-plans", "Living room and home furniture plans", "Tables, bookcases, a desk and wall art for inside",
  "Woodworking plans for the home: a trestle desk, monitor stand with drawer, folding low table, stacking stools, coffee and side tables, bookcases and wood slat wall art.",
  ["waterfall-stack-table","leaning-bookcase","cross-panel-side-table","slat-sunset-art","dollhouse-bookshelf","trestle-desk","chabudai-low-table","slatted-bath-bench","monitor-stand-drawer","stacking-stools"]),
 ("wall-shelf-plans", "Floating shelf and wall shelf plans", "Floating shelves, plant shelves, book boxes and a corner shelf",
  "Woodworking plans for wall shelves: floating shelves, a corner shelf, honeycomb shelves, tilted book boxes, slatted shelves and wall plant shelves.",
  ["floating-shelves","corner-shelf","honeycomb-wall-shelves","tilted-book-boxes","black-diamond-plant-shelf","tall-post-plant-shelf","stepped-slat-shelf","slat-loop-shelf"]),
 ("entryway-plans", "Entryway and key holder plans", "Key holders, a mirror shelf and an umbrella stand for the hall",
  "Woodworking plans for the entryway: a house-shaped key holder shelf, a slatted key holder panel with mail box, a round mirror shelf with key pegs, a stacking shoe rack and an umbrella stand.",
  ["key-house-shelf","key-slat-panel","hall-mirror-shelf","stacking-shoe-rack","umbrella-stand"]),
 ("kitchen-plans", "Kitchen woodworking plans", "Knife storage, a coffee bar, an island and seating for the kitchen",
  "Woodworking plans for the kitchen: a striped knife block, a magnetic knife rail with shelf, a magnetic knife block, a coffee bar cabinet, a rolling kitchen island and a corner banquette.",
  ["knife-striped-block","knife-wall-rail","knife-magnet-stand","coffee-bar","rolling-kitchen-island","corner-banquette"]),
 ("pet-furniture-plans", "Pet furniture plans", "A window catio, cabinets, steps and a hutch for cats, dogs and rabbits",
  "Woodworking plans for pet owners: a window catio, a hidden litter box cabinet, pet steps for the bed, an outdoor dog bed with a shade roof, a rabbit hutch with run and a side table with a cat nook.",
  ["window-catio","litter-box-cabinet","pet-steps","dog-sun-lounge","rabbit-hutch-run","cat-nook-side-table"]),
]
# Things a buyer should know before building, from each listing
NOTES = {
 "tilted-book-boxes": "On a hollow wall with no studs, the boxes are only for a few light books. The plan has a page on timber stud, brick and hollow walls. Not for a place above a bed or where children climb.",
 "black-diamond-plant-shelf": "It needs two wooden studs or a brick or concrete wall. On a hollow wall with no studs it is only for a few small, light pots. Not for a place above a bed or where children climb.",
 "slat-loop-shelf": "It needs one wooden stud or a brick or concrete wall. The pegs are for keys, and they stick out about 6 cm (2-1/2 in), so keep it away from where people brush past. Not for a place above a bed or where children climb.",
 "tall-post-plant-shelf": "It needs a wooden stud for one upright, or a brick or concrete wall. Metal studs don't count, and it suits small pots, not big heavy ones. Not for a place above a bed or where children climb.",
 "stepped-slat-shelf": "It needs one wooden stud or a brick or concrete wall. On a hollow wall with no stud in the right place it is only for small, light things. Not for a place above a bed or where children climb.",
 "bird-feeder": "Bird groups don't all agree with feeders like this one. In the UK the RSPB advises against feeders with trays. In the US Project FeederWatch advises against wooden feeders, because wood is hard to wash thoroughly. BirdLife Australia does not encourage feeding wild birds, and in Western Australia feeding native birds needs a licence. In Germany NABU prefers tube feeders. If you use one, take it apart and wash it often. It does not keep squirrels out. The Etsy listing has the full advice.",
 "slat-sunset-art": "Not a one-hour project: the stains need time to dry. Nothing needs printing, because the hills are drawn from a table. The plan shows how to fix it to a stud, to plasterboard and to brick.",
 "floating-shelves": "Check your wall first. The plan doesn't suit plasterboard or drywall with no stud where you want the shelf. It gives no figure for what a shelf can carry, because that depends on your wall and your fixing.",
 "corner-shelf": "Check your walls first. The plan doesn't suit a corner where both walls are plasterboard or drywall and there is no stud nearby. It gives no figure for what the shelf can carry, because that depends on your walls and your fixing.",
 "bird-bath-pedestal": "The bowl is not included. You need one sold without a stand, 350 to 480 mm (14 to 19 in) across with a flat foot 100 to 250 mm (4 to 9-1/2 in) wide, so find it before you build. The bricks inside are part of the design. The bowl is loose: don't lean on it, and never leave small children alone near water.",
 "bird-bath-planter": "The bowl is not included. You need one sold without a stand, 350 to 480 mm (14 to 19 in) across with a flat foot 100 to 250 mm (4 to 9-1/2 in) wide, so find it before you build. Fill the box with soil before the bowl goes on. The bowl is loose: don't lean on it, and never leave small children alone near water.",
 "bird-bath-three-posts": "The three bowls are not included, and the listing gives the sizes that fit. You dig three holes about 600 mm (24 in) deep in firm ground, so find out what is buried there first. The bowls are loose: don't lean on them, and never leave small children alone near water.",
 "duck-house": "Made for four ducks of a normal size that spend the day outside, or two or three large Muscovy ducks. Shut them in every evening: no house keeps every animal out. Ask your council or city about keeping ducks before you build. The tub in the picture is not part of the plan.",
 "berry-tubs": "You need a table saw with a blade that tilts. The tubs are new boards made to look like cut-down barrels. They are for plants with drainage and don't hold water.",
 "knife-magnet-stand": "Not for ceramic knives, and not for blades longer than 25 cm (10 in) or shorter than 9 cm (3-1/2 in). Magnets are dangerous when swallowed: keep them away from children and from pacemakers. The knives and boards are not included.",
 "letterbox-brick": "For a brick letterbox you already have, with a mail hole that goes right through to the back. Measure your hole and pier against the listing before you buy. In the US it is for a brick mailbox at the house, porch or gate, not at the curb.",
 "boat-sandpit": "It is about 2.4 m (8 ft) long and needs flat ground, some digging and more than 400 kg (900 lb) of sand, which is not included. It is not a climbing frame and not a boat for water. An adult stays close by whenever children play.",
 "dog-sun-lounge": "Measure your dog standing first: there is about 73 cm (29 in) from the cushion to the front edge of the roof. The roof gives shade but does not keep rain out. It is heavy, about 65 to 75 kg (145 to 165 lb). The cushion is not included.",
 "walk-in-aviary": "You need a level concrete slab, which is not part of the plan. It is for finches, canaries and other small birds, not for parrots or budgies. Ask your council or building office about the rules first.",
 "table-saw-bench": "It fits jobsite saws that come off their stand and measure 290 to 430 mm (11-1/2 to 17 in) from the feet to the table. Check your saw against the measurements in the listing before you buy.",
 "sanding-table": "It catches part of the dust, not all of it, so you still wear a dust mask. For wood only: never sand or grind metal on it. You connect your own shop vacuum, with a hose end up to 65 mm (2-1/2 in) wide.",
 "stacking-shoe-rack": "For low shoes and sneakers, not boots. From two tiers up it has to be fixed to the wall, and four tiers is the most in one stack.",
 "jewellery-organiser": "It hangs on two screws in the wall. The earring rod is for hooks and hoops, not mainly for studs.",
 "coffee-bar": "Measure your machine first: it fits machines up to about 43 cm (17 in) high and 35 cm (13-1/2 in) wide. The shelf part has to be fixed to the wall. Not a first project.",
 "closing-window-shutters": "Check your window first: they don't suit windows that open outwards, or a fly screen or handle close to the front. They open only from outside, so never put them on a window someone may need as a way out in a fire. They are decorative, not storm or security shutters.",
 "mud-kitchen": "Screw it to a fence or a wall before a child plays with it, because it can tip forward. For children from about 3 to 8, always with an adult close by. Never put it next to a pool fence, and never leave water standing in the bowl.",
 "small-greenhouse": "This is a big build of about 5 to 6 weekends, and three steps need two helpers. Nobody has calculated it for the wind or snow where you live, so ask your council or building office before you buy anything.",
 "chicken-coop": "Sized for three hens that also get out into the garden every day. Shut them in every evening: no coop keeps every animal out. Ask your council, city or vet office about the rules for hens first.",
 "outdoor-kitchen": "No BBQ goes on, in or under these benches: they are timber, and timber burns. The manual of your own BBQ decides how much open space it needs, so look that up before you buy. The wall behind the BBQ must be brick, block or stone.",
"montessori-floor-bed": "Always supervise young children, and check every joint and screw now and then. The mattress is not included.",
 "bookcase-headboard-bed": "The bookcase headboard is screwed to the wall through its back. The plan covers stud walls and masonry.",
 "fire-pit-benches": "Keep the benches well back from the fire and follow the distance your fire pit's maker gives. The fire pit is not part of the plan.",
 "slatted-bath-bench": "This bench stands beside the bath or shower, not in it. It is not made for daily soaking under a shower head.",
 "litter-box-cabinet": "Measure your litter tray before you build. Let the finish cure fully, about 7 days, before your cat uses the cabinet.",
 "pet-steps": "Beds differ, so measure from the floor to the top of your mattress first. The plan covers mattress tops from 450 to 800 mm (18 to 32 in).",
 "rabbit-hutch-run": "This is a home base, not all the room a rabbit needs, so read the space advice of an animal welfare group near you first. The run has no floor: check it and move it often. Rabbits cannot be kept as pets in Queensland, Australia.",
 "garden-tool-cart": "The wheels are ordinary 16 in (400 mm) wheelbarrow wheels, bought separately. Measure your widest tool before you build.",
 "chabudai-low-table": "You need 4 locking folding table-leg brackets, sold online. The plan tells you what to check before you buy.",
 "corner-banquette": "Each box is screwed to the wall studs from inside. The plan has options for brick or concrete walls.",
 "bird-feeding-station": "Feeders and the water dish aren't part of the plan's materials; use your own hanging feeders.",
 "bike-shelter": "The slots take tires up to 66 mm (2.6 in) wide. The posts are set in concrete, so check for buried pipes and cables first, and check your local rules for size, height and distance to the boundary.",
 "garden-bar-cart": "The wheels (ordinary 16 in / 400 mm wheelbarrow wheels) and the round ice bucket are bought separately. It is a drinks cart, not a ride: don't let children sit or stand on it.",
 "backyard-beehive": "Each edition fits only the frames named in it, so check which hive type your local club uses before you build. Many places ask you to register your hives. Bees and frames are not part of the plan.",
 "hexagon-picnic-table": "The table doesn't replace an umbrella base: use a separate one and follow the umbrella maker's advice. The umbrella and its base are not part of the plan.",
 "raised-garden-bed-mesh-lid": "The plan makes no promise about which animals the lid stops. Fill the bed where it will stay, because it is very heavy once it is full of wet soil. Before you put it on a deck, balcony or roof, ask a builder or the building manager.",
 "surfboard-rack": "Measure your boards first: the rack takes boards up to 32 in / 815 mm wide and 5 ft to 11 ft 6 in (1.5 to 3.5 m) long. It is for level, firm ground in a garage, a shed or under a roof, not for sand or a lawn.",
 "wishing-well-planter": "The pot, plants, bucket and rope are bought, not built. The bucket is decoration, not a hoist and not a toy.",
 "cooler-cabinet": "Measure your cooler before you buy timber. It needs to be a chest cooler whose lid opens on the long back side or lifts off. The lid of the cabinet has no latch or lock, and you shouldn't add one.",
 "folding-camp-table": "It is a table, not a seat or a step. Mind your fingers when you fold it. The oil is for indoor furniture, so bring the table in at night and wipe it dry after rain.",
 "folding-sawhorses": "Check that the shelf is down on both rails before you use a horse. Don't sit, stand or climb on them.",
 "nest-box-set": "The boxes are pictured together as a set, but in the garden they should hang apart. The plan covers where to hang them and when to clean them.",
 "monitor-stand-drawer": "Measure your monitor's foot before you buy wood: all of it has to stand on the top, which is 596 × 320 mm (23-1/2 × 12-5/8 in in the US edition).",
 "umbrella-stand": "Buy the drip tray first. It is an ordinary square cake pan or plant saucer, not included, and the stand is made for the tray sizes in the listing. For indoors or a covered porch.",
 "stacking-stools": "For indoors or a dry, covered patio, not for rain. The stools are for sitting, one person each, not for standing or climbing on.",
 "window-flower-boxes": "For ground-floor windows only. A box full of wet soil is heavy and hangs on the screws in your wall, so check your wall type first: the Etsy listing says which walls it fits and which it doesn't. Not for upper floors or balconies, over a path or a door, or under a window you may need as an escape route.",
 "window-shutters": "For ground-floor windows only. The shutters are decorative: they are fixed to the wall, don't close and don't protect the window. Check your wall type, your studs and the free wall beside the window first: the Etsy listing says which walls they fit and which they don't.",
 "picket-fence-gate": "Check your local fence rules, and find out where pipes and cables run before you dig. This is a low garden fence for fairly level ground, not a pool fence and not a barrier for children or animals.",
 "hanging-basket-tree": "For baskets up to 35 cm (14 in) across and up to 65 cm (26 in) from the hook to the bottom. It needs level ground, and it is best in a garden corner or flower bed, not next to a path or a door. Hang the baskets in pairs, and take them down when strong wind is forecast. Not for climbing or swinging on. Baskets and plants are not part of the plan.",
 "clamp-rack": "Made for F-clamps and parallel clamps, not pipe clamps, wooden handscrews or spring clamps. Measure your clamps first: the Etsy listing gives the biggest bar thickness and the smallest opening for each edition. It needs timber studs, brick, block or concrete behind it. Plasterboard or drywall alone is not enough, and neither are metal studs.",
 "letterbox-on-post": "Ask your local post office before you build: rules differ from place to place, and the plan is not approved by any postal service. In the US it is for homes where the carrier walks to the door. It is not a curbside mailbox. It doesn't suit France, where a standard box is required, and in the Netherlands it is a little under the size the rule asks for. The post is set in concrete, so check for buried pipes and cables before you dig.",
 "tub-rack": "Measure your tub first. Without the lid, the rim has to stick out at least 16 mm (5/8 in) on both long sides, or 15 mm in the UK edition. The rack must be screwed to at least two timber studs, or into brick, block or concrete. Plasterboard or drywall alone is not enough, and neither are metal studs.",
 "window-catio": "For ground-floor windows that slide sideways, slide up or open inwards, up to 1010 × 1000 mm (39 × 39 in) measured outside. It needs level paving or concrete below and flat, clear wall around the window. Check your wall type first: the Etsy listing says which walls it fits and which it doesn't. Don't put it on a window anyone may need as a way out in a fire. Check the box yourself before the cat goes in, and stay close at first.",
 "router-table-cabinet": "Buy the router plate first, because the top is built around it. It is not for you if you want a miter slot, use bits over 50 mm (2 in) wide, or if your router's maker doesn't allow it to be used upside down in a table. The router, plate and table switch are bought separately.",
 "fold-down-workbench": "Check your wall first. The cabinet is screwed to at least three timber studs, or into brick, block or concrete. Drywall alone and metal studs don't work. The top is heavy, so the lifting steps need two people. Not for a large vise or for hammering metal.",
 "solid-workbench": "Buy the vise first. It has to be the kind that is screwed on under the bench top, with jaws up to 230 mm (9 in) wide. The vise is not included. The bench is for indoors, not for outside.",
 "bike-wall-hanger": "Check your bike first. It is for one ordinary bike with a top tube, not for e-bikes, children's bikes, step-through frames, or bikes with a cable or hose under the top tube. The top tube may slope no more than 50 mm over 300 mm (2 in over 12 in). With a carbon frame, ask the bike's maker. The wall needs two timber studs, or brick, block or concrete. Plasterboard or drywall alone is not enough.",
 "umbrella-stand-planter": "The box does not hold the umbrella: your umbrella's own base does that, and it must be the one the umbrella's maker asks for. For center-pole umbrellas up to 3 m (10 ft) across, never cantilever umbrellas. Measure your base before you buy: the Etsy listing gives the limits. It is a planter, not a seat or a step.",
 "fire-pit-table-lid": "Only for a cold, dead-out fire pit. Ash can stay hot for days. Take both halves off before you light it, and put them well away from the fire. It fits round pits with a flat, level wall of stone, brick or block, not square pits, gas fire pits or steel bowls. Measure your pit first: the Etsy listing has the size table. It is a table, not a seat or a step.",
 "veranda-post-table": "The table is screwed to the post and leaves 16 small screw holes, so ask the owner first if you rent. It fits solid, square wooden posts from 88 to 142 mm (3-3/8 to 5-5/8 in), not round, hollow, brick or steel ones. Your post may hold up the roof, so never notch it. It is a table, not a seat.",
 "fishing-rod-rack": "Measure your longest rod and your ceiling first: a one-piece 7 ft (2.13 m) rod fits under an 8 ft (2.4 m) ceiling. For handles up to 35 mm (1-3/8 in) thick. Not for fly rods with the reel on or one-piece surf rods. For indoors, a dry garage or a shed.",
 "mitre-saw-station": "Measure your saw before you buy the wood. The saw table can be 60 to 150 mm (2-1/2 to 6 in) high, and the saw up to 880 mm (34 in) at its widest. A sliding saw may need the station pulled away from the wall. Fix and use the saw as its own manual says. For a dry garage or workshop.",
 "fence-tool-locker": "Measure your longest tool first: the tall bay takes tools up to 1600 mm (63 in). The locker is tall and slim and can fall forward when it stands loose, so it must be fixed: to its own posts, to a slab or to your own wall, not to a fence you share with a neighbour. Not beside a pool fence. Ask your council or building office what is allowed close to a boundary.",
 "rainwater-tank-screen": "For slimline or square tanks along a house wall, not big round tanks, tanks on a stand or small rain barrels. It needs a concrete slab under the posts and about 600 mm (24 in) free beside both ends, and the ends are screwed to the house wall. You clean the strainer from a stepladder over the top, so try that reach before you buy wood. Check the full list of limits in the Etsy listing, and ask your council or building office what is allowed.",
 "van-drawers": "Check your car first. It needs tie-down rings that screw into threaded holes in the cargo floor, at least two near the tailgate and two near the seats, and about 850 mm (34 in) between the wheel arches. The drawers have to come out to reach a spare wheel under the floor. The box has not been crash tested and the plan gives no limit for what it can carry. Check your owner's manual and your local rules on what you may fit in a car.",
 "letterbox-lift-lid": "Ask your post office before you build: rules differ from place to place, and the plan is not approved by any postal service. In the US it is for the porch or front walk, not the curb. It doesn't suit France, where a standard box is required, and in the Netherlands it is a little under the size the rule asks for. The post is set in concrete, so check for buried pipes and cables before you dig. Hold the lid by its front edge until the prop is in place.",
 "fence-chalkboard": "It needs a timber fence with a rail behind the board, not a wall, thin metal, vinyl or wire. Check your fence against the Etsy listing first, and get your neighbour's OK in writing if the fence is on the boundary. Use a chalkboard paint labelled for outdoors and follow its label about use by children. The ledge is for chalk only, not for sitting or climbing on. Don't hang it on or near a pool fence.",
 "key-house-shelf": "The hooks are for keys, not for coats or bags. Magazines and big envelopes are too tall for the letter space. The wall screws depend on your wall, so ask at your store which ones suit it.",
 "key-slat-panel": "The pegs are for keys, not for coats or bags, and they are glued in, so they can't be moved. Magazines are too tall for the letter box. The wall screws depend on your wall, so ask at your store which ones suit it.",
 "hall-mirror-shelf": "You buy the round mirror ready-made, 350 to 450 mm (14 to 18 in) across, with a hanger at the back. The pegs are for keys, not for coats or bags. The wall screws depend on your wall, so ask at your store which ones suit it.",
 "knife-striped-block": "Measure your knives first: blades can be up to 220 mm (8-3/4 in) long. Long bread knives stand up too high, and kitchen scissors don't fit. Keep the block and the knives where children can't reach them.",
 "knife-wall-rail": "Not for ceramic knives, which magnets don't hold. Magnets are dangerous when swallowed: keep them away from children, and away from pacemakers. Hang the knives where children can't reach them, and test each knife the way the plan shows. You drill four holes into your wall, so check for cables and pipes first."}
BAN = re.compile(r"\b(kg|lb|lbs|load|strong|sturd|holds? up|weight|wind(?!ow)|safe|safety|certif|rated|bear|kids?|child)", re.I)
by = {p["slug"]: p for p in plans}
assert sorted(s for c in CATS for s in c[4]) == sorted(by), set(by) ^ {s for c in CATS for s in c[4]}
for p in plans:
    p["title"] = NAMES.get(p["slug"], p["name"])
    p["inside"] = [b for b in p["inside"] if not BAN.search(b)]
    p["intro"] = p["intro"].replace("cubby house for the kids with", "cubby house with")
    p["intro"] = " ".join(x for x in re.split(r"(?<=[.!?]) ", p["intro"]) if not re.search(r"\b(kids|safe\w*|certif\w*)\b", x, re.I))
    p["intro"] = re.sub(r"\bsturdy,? ", "", p["intro"]).replace("  ", " ").replace("Build a outdoor", "Build an outdoor")
    if p["slug"] == "solid-workbench": p["intro"] = re.sub(r"\bvice\b", "vise", p["intro"]); p["inside"] = [re.sub(r"\bvice\b", "vise", b) for b in p["inside"]]
    m = re.search(r"\((\d+(?: to \d+)?) pages?\)", p["insideTitle"], re.I)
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
    nav = "".join(f'<a href="{up}{c[0]}/">{E((lambda t: t[0].upper()+t[1:])(c[1].split(" plans")[0].replace("DIY ","")))}</a>' for c in CATS) + f'<a href="{up}beginner-woodworking-plans/">Beginner plans</a>'
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">{f'<meta property="og:image" content="{SITE}{img}">' if img else ''}
<style>{CSS}</style>{lds}</head><body><main><a class=brand href="{up or './'}">Fern &amp; Fable plans</a><nav class=top>{nav}</nav>
{body}<footer>Fern &amp; Fable woodworking plans. Every plan is a digital PDF sold on Etsy; no physical item is shipped. Product photos are AI-generated renderings of the finished designs. <a href="{up}">All plans</a></footer></main></body></html>"""
    f = OUT / path / "index.html"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc, encoding="utf8")
    return url
def low(s):
    return s if s[:2].isupper() else s[0].lower() + s[1:]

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
    body = f"""<p class=cap><a href="../../">All plans</a> &rsaquo; <a href="../../{p['cat'][0]}/">{E(p['cat'][1])}</a></p><h1>{E(p['title'])} woodworking plan</h1>
<img class=hero src="../../img/{p['slug']}.jpg" alt="{E(p['title'])}, AI rendering of the finished design"><p class=cap>AI rendering of the finished design.</p>
<p class=lede>{E(p['intro'])}</p>
<a class=btn href="{E(p['etsy'])}" rel=noopener>See the plan and price on Etsy</a>
{f'<h2>At a glance</h2><dl>{dl}</dl>' if dl else ''}
{f'<h2>{E(p["insideH"])}</h2><ul>{ins}</ul>' if ins else ''}
{f'<h2>Good to know</h2><p>{E(NOTES[p["slug"]])}</p>' if p["slug"] in NOTES else ''}
{f'<h2>Editions</h2><ul>{eds}</ul><p>Not sure which edition matches your local timber? See <a href="../../timber-sizes-compared/">timber sizes compared: US, Australia, UK and Europe</a>, or every plan in <a href="../../australian-woodworking-plans/">Australian</a> and <a href="../../uk-woodworking-plans/">UK</a> sizes.</p>' if eds else ''}
<a class=btn href="{E(p['etsy'])}" rel=noopener>Get the {E(p['title'])} plan on Etsy</a>
<h2>More {E(low(p['cat'][1]))}</h2>{cards([s for s in p['cat'][4] if s != p['slug']][:6], '../../')}"""
    ld = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": f"{p['title']} woodworking plan (PDF)", "description": p["intro"],
           "image": f"{SITE}img/{p['slug']}.jpg", "publisher": {"@type": "Organization", "name": "Fern & Fable"}, "url": p["url"]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fern & Fable plans", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": p["cat"][1], "item": f"{SITE}{p['cat'][0]}/"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": f"{SITE}plans/{p['slug']}/"}]}]
    urls.append(page(f"plans/{p['slug']}/", f"{p['title']} Woodworking Plan (PDF) | Fern & Fable", desc, body, ld, f"img/{p['slug']}.jpg"))
CATTITLE = {"record-storage-plans": "DIY Record Storage Plans (PDF): Vinyl LP Towers, Racks, Consoles and Crates | Fern & Fable"}
TS = "<style>table{border-collapse:collapse;width:100%;font:15px system-ui,sans-serif;background:#fff}td,th{border:1px solid #e3dccf;padding:6px 8px;text-align:left;vertical-align:top}.tw{overflow-x:auto}</style>"
RECORDS = {  # slug: (holds, how you use it, turntable, materials US$)
 "stacking-lp-crates": ("About 50 per crate, 150 in the set of three", "Open top. Crates stack and lock in place, with a hand hole in each end", "No", "$119–179 for all three"),
 "flip-bin-record-stand": ("About 40 per bin, two bins", "Records face you, so you flip through the covers like in a record shop", "Yes, on the solid top", ""),
 "v-cradle-record-rack": ("About 62", "Records stand in an open V with room to flip through", "No", "$135–182"),
 "tilted-record-cubby": ("", "Leans back 20 degrees, spines to the front, records slide straight out", "No", "about $149"),
 "record-console": ("About 120", "Three slatted bays under the top", "Yes, on the four-board top", ""),
 "x-leg-record-table": ("About 100", "LP box under the table, plus a slot on top for the sleeve that's playing", "Yes, on the table top", "$76–116"),
 "hifi-record-bench": ("About 228", "Three open bays, records upright, spines out", "Yes, with room for an amp", "$221–322"),
 "zigzag-record-tower": ("About 135, 45 per bay", "Three diamond bays up a tall plywood back", "No", "$281–380"),
 "cantilever-record-tower": ("About 140, 35 per tray", "Four tilted trays with the front covers on show", "No", "$145–216"),
 "lp-speaker-stands": ("About 45 per stand, two stands", "Open boxes under a pair of speakers, spines out", "Option: one long top across the pair", ""),
}
def rectable(slugs):
    rows = "".join(f'<tr><td><a href="../plans/{s}/">{E(by[s]["title"])}</a></td><td>{E(RECORDS[s][0] or "See the listing")}</td><td>{E(RECORDS[s][1])}</td><td>{E(RECORDS[s][2])}</td><td>{E(RECORDS[s][3] or "See the listing")}</td><td>{E(by[s]["skill"].split(".")[0] or "See the listing")}</td></tr>' for s in slugs)
    return f'<div class=tw><table><tr><th>Plan</th><th>Holds</th><th>How you use it</th><th>Turntable on top?</th><th>Materials (US)</th><th>Skill</th></tr>{rows}</table></div><p class=cap>Record counts and costs are the estimates in each plan or its Etsy listing. Finish and tools cost extra. Your count will change with thick sleeves, gatefolds and box sets.</p>'
TOPICS = [
 ("record-crate-plans", "Vinyl record crate and bin plans", "Vinyl Record Crate Plans and LP Bin Plans (PDF) | Fern & Fable",
  "Woodworking plans for wooden record crates and LP bins: a stacking set of three, a flip-through stand, a V-shaped rack and a tilted cubby.",
  ["stacking-lp-crates","flip-bin-record-stand","v-cradle-record-rack","tilted-record-cubby"],
  [("Which one should you build?", ["<b>You want to start small or add more later:</b> the <a href=\"../plans/stacking-lp-crates/\">stacking crates</a>. Make one or ten, and they lock together when stacked.",
    "<b>You like flipping through covers:</b> the <a href=\"../plans/flip-bin-record-stand/\">flip-bin stand</a>. Records face you, and your turntable goes on top.",
    "<b>You want one piece from one sheet of plywood:</b> the <a href=\"../plans/v-cradle-record-rack/\">V-cradle rack</a>.",
    "<b>You read spines, not covers:</b> the <a href=\"../plans/tilted-record-cubby/\">tilted cubby</a>. Any record slides out without moving the ones beside it."])],
  ("record-player-stand-plans", "Need somewhere for the turntable too? See the record player stand plans.")),
 ("record-player-stand-plans", "Record player stand plans", "Record Player Stand Plans With Vinyl Storage (PDF) | Fern & Fable",
  "Woodworking plans for record player stands with vinyl storage underneath: a console, an X-leg table, a flip-bin stand and a long hi-fi bench.",
  ["record-console","x-leg-record-table","flip-bin-record-stand","hifi-record-bench"],
  [("Which one should you build?", ["<b>You want the simplest cuts:</b> the <a href=\"../plans/record-console/\">record console</a>. Eleven standard boards and square cuts, with no angles.",
    "<b>You want something that looks like furniture:</b> the <a href=\"../plans/x-leg-record-table/\">X-leg table</a>. It has half-lap legs, so it takes more care.",
    "<b>You play records standing up:</b> the <a href=\"../plans/flip-bin-record-stand/\">flip-bin stand</a>. Its top is about waist height at 37-1/2 in (950–970 mm).",
    "<b>You have a big collection and an amp:</b> the <a href=\"../plans/hifi-record-bench/\">hi-fi bench</a>. It's 63 in (1600 mm) long, and the plan includes a shorter version."]),
   ("Before you pick a size", ["Measure your turntable with the lid open, and check how far the lid swings back.", "Count your records, or measure the shelf they fill now.", "Work out where the power and speaker cables will run."])],
  ("record-crate-plans", "Only need storage? See the vinyl record crate and bin plans.")),
]
SIZE = '<p>Not sure how big to go? The <a href="../record-shelf-size-guide/">record shelf size guide</a> shows how much space your collection needs.</p>'
def RECEXTRA():
    return ("<h2>How many records does each plan hold?</h2>" + rectable(CATS[0][4]) +
            "<h2>Narrow it down</h2><ul>" + "".join(f'<li><a href="../{t[0]}/">{E(t[1])}</a>: {E(t[3].split(": ",1)[1])}</li>' for t in TOPICS) + "</ul>")
for path, h1, sub, desc, slugs in CATS:
    rows = "".join(f'<tr><td><a href="../plans/{s}/">{E(by[s]["title"])}</a></td><td>{E(by[s]["skill"].split(".")[0])}</td><td>{E(by[s]["size"])}</td></tr>' for s in slugs)
    table = f"<h2>Compare the {E(low(h1))}</h2><div class=tw><table><tr><th>Plan</th><th>Skill</th><th>Finished size</th></tr>{rows}</table></div><p class=cap>Sizes and skill levels are from each plan's Etsy listing. Most plans come in US, Australian, UK and European editions; see <a href=\"../timber-sizes-compared/\">timber sizes compared</a>.</p>"
    body = f"{TS}<h1>{E(h1)}</h1><p class=lede>{E(desc)} Each plan is a step-by-step PDF with a shopping list, cut list and drawings, sold on Etsy.</p>{SIZE if path == "record-storage-plans" else ""}{cards(slugs, '../')}{RECEXTRA() if path == "record-storage-plans" else ""}{table}"
    urls.append(page(f"{path}/", CATTITLE.get(path, f"{h1} (PDF) | Fern & Fable"), desc, body))
for path, h1, title, desc, slugs, lists, (opath, otext) in TOPICS:
    sec = "".join(f"<h2>{E(h)}</h2><ul>{''.join(f'<li>{x}</li>' for x in xs)}</ul>" for h, xs in lists)
    body = f"""{TS}<p class=cap><a href="../">All plans</a> &rsaquo; <a href="../record-storage-plans/">DIY record storage plans</a></p><h1>{E(h1)}</h1><p class=lede>{E(desc)} Each plan is a step-by-step PDF with a shopping list, cut list and drawings, sold on Etsy.</p>{cards(slugs, '../')}<h2>Side by side</h2>{rectable(slugs)}{sec}{SIZE}<p><a href="../{opath}/">{E(otext)}</a></p>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fern & Fable plans", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "DIY record storage plans", "item": f"{SITE}record-storage-plans/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": f"{SITE}{path}/"}]}]
    urls.append(page(f"{path}/", title, desc, body, ld, f"img/{slugs[0]}.jpg"))
beg = [p["slug"] for p in plans if p["beginner"]]
body = ("<h1>Beginner woodworking plans</h1><p class=lede>These plans are marked Beginner in their Etsy listings. Each listing says which tools you need, "
        "so check the Skill line on the plan page before you start.</p>" + cards(beg, "../"))
urls.append(page("beginner-woodworking-plans/", "Beginner Woodworking Plans (PDF) | Fern & Fable", "Woodworking plans marked Beginner in their listings, with the tools each one needs.", body))
body = ("<h1>Woodworking plans by Fern &amp; Fable</h1><p class=lede>Step-by-step PDF plans for furniture, record storage, pets and garden projects. "
        "Most come in editions sized to the timber sold in your country, in inches or millimetres.</p>" +
        "".join(f'<h2><a href="{c[0]}/">{E(c[1])}</a></h2>{cards(c[4], "")}' for c in CATS))
ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Fern & Fable", "url": SITE,
       "sameAs": ["https://www.etsy.com/shop/fernfableau", "https://www.pinterest.com/fernandfableau/"]}
body += '<h2><a href="timber-sizes-compared/">Timber sizes compared: US, Australia, UK and Europe</a></h2><p>Which local timber matches a 2x4, a 4x8 sheet or a 1x4, and which mattress sizes the bed plans use.</p>'
body += '<h2><a href="australian-woodworking-plans/">Plans in Australian timber sizes</a> and <a href="uk-woodworking-plans/">UK timber sizes</a></h2><p>Every plan, with the local timber its edition uses.</p>'
body += '<h2><a href="record-shelf-size-guide/">Record shelf size guide</a></h2><p>How deep and tall a vinyl shelf should be, with a calculator for your collection.</p>'
body += '<p>Find every plan in the <a href="https://www.etsy.com/shop/fernfableau?utm_source=fernfable-site&amp;utm_medium=web&amp;utm_campaign=home" rel=noopener>Fern &amp; Fable Etsy shop</a> and new designs on <a href="https://www.pinterest.com/fernandfableau/" rel=noopener>Pinterest</a>.</p>' + '<p>We also make <a href="https://merlinwerlin.github.io/fernandfable/">handmade lanterns, fairy-door switch covers and bonsai pots</a>.</p>'
urls.insert(0, page("", "Woodworking Plans (PDF) for Furniture, Records and Garden | Fern & Fable", "Step-by-step woodworking plans in PDF: record storage, garden benches and planters, beds and furniture. Metric and imperial editions.", body, [ORG]))
def uses(*pats):
    hit = [p for p in plans if any(re.search(x, " ".join(p["editions"]), re.I) for x in pats)]
    return ", ".join(f'<a href="../plans/{p["slug"]}/">{E(p["title"])}</a>' for p in hit[:8]) or "-"
ROWS = [
 ("2x4 (actual 1.5 × 3.5 in)", "90 × 45 mm (MGP10 or treated pine)", "47 × 100 mm, or 38 × 89 mm CLS", "44 × 94 mm planed", [r"2x4", r"90 × 45"]),
 ("2x3", "70 × 35 mm", "44 × 69 mm planed", "44 × 69 mm planed spruce", [r"2x3", r"70 × 35"]),
 ("2x6", "140 × 45 mm", "47 × 150 mm", "planed timber of about 44 × 144 mm", [r"2x6", r"140 × 45"]),
 ("4x4 post", "90 × 90 mm post", "100 × 100 or 75 × 75 mm post", "90 × 90 or 70 × 70 mm post", [r"4x4", r"90 × 90"]),
 ("2x2", "42 × 42 mm", "44 × 44 mm", "44 × 44 mm", [r"2x2", r"42 × 42"]),
 ("1x4 board", "90 × 19 mm DAR pine", "18 × 94 mm PAR", "24 × 94 mm", [r"1x4", r"90 × 19"]),
 ("1x6 board", "140 × 19 mm dressed pine", "18 × 144 mm PAR", "18 × 140 mm planed", [r"1x6", r"140 × 19"]),
 ("1x2 strip", "42 × 19 mm DAR pine", "18 × 44 mm PAR", "24 × 44 mm", [r"1x2", r"42 × 19"]),
 ("4 × 8 ft sheet of 3/4 in plywood", "2400 or 2440 × 1200/1220 mm, 18 mm", "2440 × 1220 mm, 18 mm", "2500 × 1250 mm, 18 mm", [r"4 × 8 ft", r"2440 × 1220", r"2400 × 1200"]),
 ("3/4 in × 16 in edge-glued panel", "18 × 405 mm laminated pine panel", "18 × 400 mm pine furniture board", "18 mm glued spruce or pine panel", [r"edge-glued", r"laminated pine panel"]),
 ("8 ft length", "2.4 m length", "2.4 m length", "2.5 m length", []),
]
tb = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{uses(*pt) if pt else '-'}</td></tr>" for a, b, c, d, pt in ROWS)
MAT = [("King", "US King 76 × 80 in", "Australian King 1830 × 2030 mm", "UK Super King 180 × 200 cm (a UK King is 150 × 200 cm)"),
       ("Single / twin", "US Twin 38 × 75 in", "Australian Single 920 × 1880 mm", "UK Single 90 × 190 cm")]
mb = "".join(f"<tr><td>{a}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>" for a, b, c, d in MAT)
TS = "<style>table{border-collapse:collapse;width:100%;font:15px system-ui,sans-serif;background:#fff}td,th{border:1px solid #e3dccf;padding:6px 8px;text-align:left;vertical-align:top}.tw{overflow-x:auto}</style>"
body = (TS + "<h1>Timber sizes compared: US, Australia, UK and Europe</h1>"
 "<p class=lede>Most woodworking plans online are written for US lumber. A US 2x4 isn't sold in Australia, the UK or Germany, so here is what to buy instead, "
 "and which size each Fern &amp; Fable plan edition is drawn for.</p>"
 "<h2>Why the numbers don't match</h2><p>US lumber is named by its rough-sawn size, so a 2x4 is really about 1.5 × 3.5 inches (38 × 89 mm). "
 "Australia, the UK and Europe sell timber by its metric size, and each market has its own common sizes: 90 × 45 mm in Australia, 47 × 100 mm or 38 × 89 mm CLS in the UK, "
 "and 44 × 94 mm planed timber in much of Europe. They are close but not identical, so a cut list written for one country can come out a few millimetres off in another. "
 "That is why each plan comes in separate editions with the measurements worked out for the local timber.</p>"
 "<h2>Common timber sizes side by side</h2><div class=tw><table><tr><th>US (inches)</th><th>Australia (Bunnings, Mitre 10)</th><th>UK (Wickes, B&amp;Q)</th><th>Europe / Germany (OBI, Hornbach)</th><th>Plans that use it</th></tr>" + tb + "</table></div>"
 "<p class=cap>These are the common equivalents used in the plan editions. Stock varies by store, so check what your local yard carries.</p>"
 "<h2>Bed and mattress sizes</h2><p>The bed plans are sized to each country's mattress, because a King is a different size in each place.</p><div class=tw><table><tr><th></th><th>US</th><th>Australia</th><th>UK</th></tr>" + mb + "</table></div>"
 "<h2>Which edition should I pick?</h2><ul><li><b>US</b> (also suits Canada): inches and US lumber names.</li><li><b>Australia</b> (also suits New Zealand): millimetres and Bunnings / Mitre 10 sizes.</li>"
 "<li><b>UK</b> (also suits Ireland): millimetres and UK timber sizes.</li><li><b>Europe (in English)</b>: millimetres and European planed timber.</li><li><b>Deutsch</b>: fully in German, with German timber names.</li></ul>"
 "<p>Each plan page lists its editions. <a href=\"../\">Browse all plans</a> or start with the <a href=\"../beginner-woodworking-plans/\">beginner plans</a>.</p>")
art = {"@context": "https://schema.org", "@type": "Article", "headline": "Timber sizes compared: US, Australia, UK and Europe", "author": {"@type": "Organization", "name": "Fern & Fable"}, "url": f"{SITE}timber-sizes-compared/"}
urls.append(page("timber-sizes-compared/", "Timber Sizes Compared: US 2x4 vs Australia, UK and Europe | Fern & Fable",
                 "What to buy instead of a US 2x4, 1x4 or 4x8 sheet in Australia, the UK and Europe, with mattress sizes for bed plans.", body, [art]))
# Record storage sizing guide (capacities are the ones stated in each plan's listing)
CAP = [("flip-bin-record-stand", 80, "2 flip bins, about 40 each"), ("v-cradle-record-rack", 62, "one open V"), ("lp-speaker-stands", 90, "about 45 in each of 2 stands"),
       ("x-leg-record-table", 100, "one box under a turntable top"), ("record-console", 120, "3 bays under a turntable top"), ("zigzag-record-tower", 135, "3 diamond bays, about 45 each"),
       ("cantilever-record-tower", 140, "4 trays, about 35 each"), ("stacking-lp-crates", 150, "3 crates, about 50 each"), ("hifi-record-bench", 228, "3 open bays")]
for s, n, _ in CAP:
    nums = [int(x) for x in re.findall(r"\d+", json.dumps([by[s]["intro"], by[s]["inside"]]))]
    assert n in nums or any(n % x == 0 and x in nums for x in (35, 40, 45, 50)), s
rows = "".join(f'<tr><td><a href="../plans/{s}/">{E(by[s]["title"])}</a></td><td>about {n}</td><td>{E(t)}</td><td>{E(by[s]["size"] or "See the plan page")}</td></tr>' for s, n, t in sorted(CAP, key=lambda x: x[1]))
sp = "".join(f"<tr><td>{n}</td><td>{int(n*3.5/10+.5)} cm ({n*3.5/25.4:.0f} in)</td><td>{int(n*5/10+.5)} cm ({n*5/25.4:.0f} in)</td></tr>" for n in (25, 50, 100, 150, 200, 300, 500))
faq = [("How deep should a record shelf be?", "An LP sleeve is about 315 mm (12-3/8 in) square. A shelf 320 to 350 mm (12-5/8 to 13-3/4 in) deep takes the whole sleeve; many people like the spines to sit near the front edge."),
       ("How tall should the opening be?", "Aim for about 340 to 350 mm (13-3/8 to 13-3/4 in) inside. That clears an outer sleeve and leaves room for your fingers."),
       ("How many records fit in 30 cm (12 in) of shelf?", "Roughly 60 to 85, depending on how many gatefolds, box sets and outer sleeves you have. Leave some room free so you can flip through them."),
       ("Do 7-inch and 10-inch records fit an LP shelf?", "Yes, but they get lost behind LP sleeves. A small box inside the bay keeps them together.")]
body = (TS + "<h1>How much space do vinyl records need?</h1><p class=lede>An LP sleeve is about 315 mm (12-3/8 in) square. Allow 340 to 350 mm of inside height, 320 to 350 mm of depth, and roughly 5 mm of shelf per record for a mixed collection in outer sleeves.</p>"
 "<h2>Shelf length calculator</h2><p><label>Number of records <input id=n type=number min=1 max=20000 value=150 style=\"font:inherit;width:7em;padding:6px\"></label></p><p id=r role=status><b>150 records</b> need about 53 to 75 cm (21 to 30 in) of shelf.</p>"
 "<script>(function(){var n=document.getElementById('n'),r=document.getElementById('r');n.addEventListener('input',function(){var v=Math.floor(+n.value);if(!(v>0)){r.textContent='Enter how many records you have.';return}"
 "r.textContent=v+' records need about '+Math.round(v*.35)+' to '+Math.round(v*.5)+' cm ('+Math.round(v*3.5/25.4)+' to '+Math.round(v*5/25.4)+' in) of shelf.'})})()</script>"
 "<p>The lower figure is mostly single LPs without outer sleeves (about 3.5 mm each). The higher one is a mixed collection with outer sleeves, some gatefolds and doubles (about 5 mm each). These are estimates: measure a stack of your own for an exact number.</p>"
 f"<h2>Space for common collection sizes</h2><div class=tw><table><tr><th>Records</th><th>Mostly singles</th><th>Mixed, outer sleeves</th></tr>{sp}</table></div>"
 "<h2>Inside sizes to aim for</h2><ul><li><b>Height:</b> 340 to 350 mm (13-3/8 to 13-3/4 in).</li><li><b>Depth:</b> 320 to 350 mm (12-5/8 to 13-3/4 in).</li><li><b>Bay width:</b> several narrower bays keep records upright better than one long run, because a half-empty long shelf lets them slump.</li><li><b>Flip-through bins:</b> leave a good part of the bin free, or you can't tip the front records forward to see the next cover.</li></ul>"
 "<h2>Spines out or covers out?</h2><p>Spines out stores the most in the least space. Covers out, in a flip bin or tray, takes more room but you browse like a record shop. Some designs mix both.</p>"
 f"<h2>Which plan fits your collection?</h2><div class=tw><table><tr><th>Plan</th><th>Records</th><th>Layout</th><th>Finished size</th></tr>{rows}</table></div><p class=cap>Record counts are from each plan's Etsy listing. See all <a href=\"../record-storage-plans/\">DIY record storage plans</a>.</p>"
 "<h2>Questions</h2>" + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq))
lds = [{"@context": "https://schema.org", "@type": "Article", "headline": "How much space do vinyl records need?", "author": {"@type": "Organization", "name": "Fern & Fable"}, "url": f"{SITE}record-shelf-size-guide/"},
       {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
urls.append(page("record-shelf-size-guide/", "Record Shelf Size Guide: Dimensions and Space per LP | Fern & Fable",
                 "How deep and tall a vinyl record shelf should be, how much shelf each LP needs, a quick calculator, and which plans hold 60 to 230 records.", body, lds))
# Country pages: every plan with the local timber its edition is drawn for (text from each listing's Editions lines)
def edition(p, flag):
    e = next(x for x in p["editions"] if flag in x)
    e = re.sub(r"^.*?:\s*(mm,\s*)?", "", e, count=1)
    e = re.sub(r",? ?\(?(also suits [^)]*|Bunnings / Mitre 10[^)]*|Bunnings|Wickes, B&Q)\)?", "", e).strip(" ,")
    return e[0].upper() + e[1:]
GEO = [
 ("australian-woodworking-plans", "\U0001F1E6\U0001F1FA", "Woodworking plans in Australian timber sizes", "Australian Woodworking Plans: Metric PDFs in Local Timber Sizes | Fern & Fable", "Australian",
  "90 × 45 mm framing, 90 × 19 mm DAR pine, 90 × 22 mm decking and 2400 × 1200 mm sheets",
  [("Are these plans really drawn for Australian timber?", "Yes. Each plan has its own Australian edition. The cut list, shopping list and drawings use millimetres and local sizes such as 90 × 45 mm framing and 90 × 19 mm DAR pine, so you don't convert from a US 2x4."),
   ("What is the Australian size of a 2x4?", "90 × 45 mm. A US 2x4 is really about 38 × 89 mm, so the two are close but not the same, and a US cut list can come out a few millimetres off."),
   ("Where do I buy the timber?", "The sizes are common ones at Bunnings, Mitre 10 and timber yards. Stock varies by store, so check the shopping list against your local store before you start."),
   ("Do they suit New Zealand?", "They are in millimetres and use similar timber sizes. Check the sizes your local store carries before you cut."),
   ("What do I get?", "A digital PDF with a shopping list, cut list, drawings and steps. Nothing is posted. The pictures on this site are AI renderings of the finished designs.")]),
 ("uk-woodworking-plans", "\U0001F1EC\U0001F1E7", "Woodworking plans in UK timber sizes", "UK Woodworking Plans: Metric PDFs in Local Timber Sizes | Fern & Fable", "UK",
  "47 × 100 mm treated timber, 38 × 89 mm CLS, planed softwood and 2440 × 1220 mm sheets",
  [("Are these plans really drawn for UK timber?", "Yes. Each plan has its own UK edition in millimetres, using local sizes such as 47 × 100 mm treated timber, 38 × 89 mm CLS and planed softwood, so you don't convert from US lumber."),
   ("What is the UK size of a 2x4?", "It depends what you buy. Sawn or regularised 4x2 is about 47 × 100 mm, and CLS studwork is 38 × 89 mm. Each plan says which one it uses."),
   ("Where do I buy the timber?", "The sizes are common ones at Wickes, B&Q and timber merchants. Stock varies by store, so check the shopping list against your local store before you start."),
   ("Do they suit Ireland?", "They are in millimetres and use similar timber sizes. Check what your local merchant carries before you cut."),
   ("What do I get?", "A digital PDF with a shopping list, cut list, drawings and steps. Nothing is posted. The pictures on this site are AI renderings of the finished designs.")]),
]
SOURCES = """<h2>Free plans, single plans or a big bundle?</h2><div class=tw><table><tr><th>Where from</th><th>Good for</th><th>Check first</th></tr>
<tr><td>Free plans on blogs and tool-brand sites</td><td>Trying a project at no cost, often with photos of a real build</td><td>Whether it's written for US lumber. If it is, you'll need to rework the cut list</td></tr>
<tr><td>Video builds</td><td>Seeing how a step is done</td><td>Whether there's a written cut list, and in which units</td></tr>
<tr><td>Single PDF plans, like these</td><td>One project with a shopping list, cut list and drawings for your local timber</td><td>The finished size, the tools needed, and whether the pictures show a real build or a rendering (ours are AI renderings)</td></tr>
<tr><td>Bundles of hundreds of plans</td><td>Browsing for ideas</td><td>How much detail each plan has, and whether the sizes match timber you can buy</td></tr></table></div>
<h2>Five things to check in any plan</h2><ul><li>Real timber sizes, such as 90 × 45 mm or 47 × 100 mm, not just "2x4".</li><li>A cut list and a shopping list in the same units.</li><li>The finished size, so you can measure your space.</li><li>The tools you need.</li><li>Which plywood sheet size the cutting layout uses.</li></ul>"""
for path, flag, h1, title, adj, sizes, faq in GEO:
    other = [g for g in GEO if g[0] != path][0]
    secs = "".join(f'<h3><a href="../{c[0]}/">{E(c[1])}</a></h3><div class=tw><table><tr><th>Plan</th><th>{adj} timber and sheets</th><th>Skill</th></tr>' +
        "".join(f'<tr><td><a href="../plans/{s}/">{E(by[s]["title"])}</a></td><td>{E(edition(by[s], flag))}</td><td>{E(by[s]["skill"].split(".")[0] or "See the listing")}</td></tr>' for s in c[4] if by[s]["cat"][0] == c[0]) + "</table></div>" for c in CATS)
    desc = f"{len(plans)} PDF woodworking plans with a separate {adj} edition in millimetres, drawn for {sizes}."
    body = (f"{TS}<h1>{E(h1)}</h1><p class=lede>Fern &amp; Fable has {len(plans)} PDF woodworking plans, and every one comes with {'an' if adj[0] == 'A' else 'a'} {adj} edition in millimetres. They are drawn for {E(sizes)}, so the cut list matches timber you can buy locally.</p>"
            + cards(["stacking-lp-crates","rolling-kitchen-island","four-board-bench","chicken-coop","z-brace-garden-gate","solid-workbench"], "../")
            + (SOURCES if path.startswith("aus") else "")
            + f"<h2>Every plan and the {adj} timber it uses</h2>{secs}<p class=cap>Main sizes from each plan's Etsy listing. The full shopping list is in the PDF.</p>"
            + "<h2>Questions</h2>" + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq)
            + f'<p>See also <a href="../timber-sizes-compared/">timber sizes compared</a>, <a href="../{other[0]}/">{E(low(other[2]))}</a> and <a href="../beginner-woodworking-plans/">beginner plans</a>.</p>')
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Fern & Fable plans", "item": SITE}, {"@type": "ListItem", "position": 2, "name": h1, "item": f"{SITE}{path}/"}]}]
    urls.append(page(f"{path}/", title, desc, body, ld, "img/stacking-lp-crates.jpg"))
# Plain-text files for AI assistants
g = {f[0]: f for f in GEO}
facts = ["# Fern & Fable woodworking plans: facts", "", f"{len(plans)} digital PDF plans sold on Etsy (https://www.etsy.com/shop/fernfableau). No physical item is shipped. Prices are on Etsy.",
         "Every plan has separate US, Australian, UK and European editions with cut lists for local timber. Product pictures are AI renderings of the finished designs.", ""]
for c in CATS:
    facts += [f"## {c[1]}", f"{SITE}{c[0]}/", ""]
    for s in c[4]:
        p = by[s]
        if p["cat"][0] != c[0]: continue
        facts += [f"### {p['title']}", p["intro"], f"- Page: {SITE}plans/{s}/", f"- Buy: https://www.etsy.com/listing/{p['etsyId']}"] + ([f"- Size: {p['size']}"] if p["size"] else []) + ([f"- Skill: {p['skill']}"] if p["skill"] else []) + \
                 ([f"- Records held: {RECORDS[s][0]}"] if s in RECORDS and RECORDS[s][0] else []) + [f"- Australian edition: {edition(p, GEO[0][1])}", f"- UK edition: {edition(p, GEO[1][1])}"] + ([f"- Good to know: {NOTES[s]}"] if s in NOTES else []) + [""]
(OUT / "facts.txt").write_text("\n".join(facts), encoding="utf8")
(OUT / "llms.txt").write_text("\n".join(["# Fern & Fable woodworking plans", "", f"> {len(plans)} step-by-step PDF woodworking plans from an Australian Etsy shop. Every plan has separate US, Australian, UK and European editions, so the cut list uses timber sold in that country.", "",
    "## Start here", f"- [All plans with sizes, skill level and timber]({SITE}facts.txt)"] + [f"- [{x[2]}]({SITE}{x[0]}/)" for x in GEO] +
    [f"- [Timber sizes compared: US, Australia, UK and Europe]({SITE}timber-sizes-compared/)", f"- [Record shelf size guide and calculator]({SITE}record-shelf-size-guide/)", f"- [Beginner plans]({SITE}beginner-woodworking-plans/)", "", "## Plans by type"] +
    [f"- [{c[1]}]({SITE}{c[0]}/): {c[3]}" for c in CATS] + [f"- [{x[1]}]({SITE}{x[0]}/): {x[3]}" for x in TOPICS] + ["", "## Shop", "- [Fern & Fable on Etsy](https://www.etsy.com/shop/fernfableau)", ""]), encoding="utf8")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf8")
KEY = "312b0e34adcbf754230d51cadef7735b"
(OUT / f"{KEY}.txt").write_text(KEY, encoding="utf8")
(OUT / "google64fc2cf9ad130184.html").write_text("google-site-verification: google64fc2cf9ad130184.html", encoding="utf8")  # Search Console, keep
(OUT / ".nojekyll").write_text("", encoding="utf8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf8")
print(len(urls), "pages;", len(beg), "beginner")
