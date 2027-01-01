# Answer-page research (10 Nov 2026)

These are internal notes behind `answers.json`, so competitor names appear here only. The published pages name no competitors: their prices came from roundups and trackers rather than from their own store pages, and Linework's `avoid` list bans competitor names. Re-check this file before changing any "typical app" claim.

Method: about 30 web searches and page fetches on 10 Nov 2026. No Reddit or Google "People also ask" data came back, so the question lists come from FAQ blocks in roundups, store copy and search-result titles.

## Our own listings (checked 10 Nov 2026)
- **Linework, App Store:** free with in-app purchases ("14-day Trial" A$0.00, Linework Plus A$2.99). Data Not Collected. Graphics & Design, 4+. iPhone on iOS 16.4 or later, plus Macs with M1 or later. **Not iPad.**
- **Linework, Google Play (developer Astro Labs AU):** Art & Design, rated 7+, A$2.99 per item, no ads. The trial is optional and started from the Plus screen. Its Data safety section lists device IDs, diagnostics and purchase history.
- **Cue, Google Play:** Productivity, rated 3+, A$2.99 per item.
  - Free: unlimited scripts, steady scroll, mirror and flip, countdown, recording with no watermark.
  - Plus: Voice Pace, Voice Follow, caption export, colours, Word import, stats.
  - 7-day trial that doesn't charge automatically. Data safety lists diagnostics and purchase history.
- **Backspin, Google Play:** Casual, A$1.99 per item.
  - The first 10 scored rounds are free with everything on; Plus is a lifetime unlock.
  - No ads; recordings are processed on the phone.
  - Party mode allows up to 8 players (`MAX_PLAYERS` in `src/core/game.ts`; 4 without Plus after the free rounds).
  - Data safety lists diagnostics and purchase history.

## AR tracing (Linework)
- **Searches:**
  - AR drawing app no subscription / free
  - how do AR drawing apps work
  - do I need a tripod
  - trace on paper with phone
  - why does the image keep moving
  - Da Vinci Eye alternatives
  - AR drawing one-time purchase
  - AR projector app
  - tracing app for murals
- **Apps that keep coming up:**
  - Da Vinci Eye: pricing unclear across sources.
  - SketchAR: about $14.99/mo or $69.99/yr, according to roundups.
  - Many "AR Drawing: Sketch & Paint" clones: about $9 a week, and $6.99–9.99 weekly tiers on iOS.
  - ArtEasy: $9.99/wk.
  - sketch.AR: has a $6.99 lifetime option.
  - Source: fingerlakes1.com/2026/01/08/best-ar-drawing-apps/
- **Complaints:**
  - weekly subscriptions and paywalls on basic tracing
  - overlay drift and flicker
  - ads
  - no refund after a trial converts
- **AlternativeTo:** Da Vinci Eye has 5 alternatives and SketchAR has 2, so both pages are thin.

## Teleprompter (Cue)
- **Searches** (from teleprompter.com's Android FAQ):
  - free teleprompter for Android
  - record video while reading a script
  - works offline
  - hands-free control
  - also: teleprompter that follows your voice; no watermark; floating window; PromptSmart alternative
- **Apps that keep coming up:**
  - Teleprompter.com: free tier watermarked, Pro about $7.50/mo.
  - PromptSmart: about $9.99/mo.
  - BIGVU: free tier watermarked, about $15/mo.
  - Nano Teleprompter: Android, $4.49 one-time.
  - Elegant Teleprompter: ads.
- **Complaints:**
  - watermarks on free tiers
  - unreliable voice scroll
  - free versions capping recording length or script count
  - monthly subscriptions
- **Directories:**
  - lilachbullock.com/feature-your-tool/: a request form; it may be paid.
  - SourceForge's Android teleprompter category.
  - AlternativeTo's PromptSmart page, which has 50 alternatives.

## Reverse singing (Backspin)
- **Searches:**
  - reverse singing app android
  - reverse audio challenge app
  - how to do the reverse singing challenge
  - sing it backwards game
  - reverse singing app without ads
  - reverse audio on Android
  - reverse singing with friends
- **Apps that keep coming up:** Reverse Audio: Reverse Play (about 2.6M installs, ads plus IAP) and several clones with ads or weekly plans (see `apps/backspin/docs/MARKET.md`).
- **Complaints:**
  - ads before every recording
  - weekly subscriptions of $30–40
  - having to watch an ad to reverse a clip
- **AlternativeTo:** its reverse-singing page lists 14 "alternatives", none of them games, so that is an opening for a listing.

## IndexNow pings
- 2026-11-12: 14 URLs (the live sitemap before the Couch pages), all 200 first; api.indexnow.org answered 202. The Couch pages go in the next ping once they are deployed (the daily task does this on Sundays when docs/sitemap.xml has changed).
- 2026-11-12 (after PR #278 deployed): all 18 sitemap URLs returned 200; `indexnow.py` answered 200 for 18 URLs, including the 4 Couch pages.
- 2026-11-25: all 22 sitemap URLs returned 200; `indexnow.py` answered 200 for 22 URLs, including the 4 Glaze pages (never pinged before: the 15 Nov Sunday run skipped it and the 22 Nov run hit a usage limit).

- 2026-12-12 (after #369 fixed the build): all 22 sitemap URLs returned 200; IndexNow answered 200 for 18 URLs. The 4 Glaze URLs were left out because Glaze is paused.
- 2026-12-12 (after #371 added 11 guide pages): all 33 sitemap URLs returned 200; IndexNow answered 200 for 29 URLs (Glaze left out).

## Search Console
- Property `https://merlinwerlin.github.io/App-Projects/` (signed in as Jared). 2026-11-12: submitted `sitemap.xml` for the first time. It showed "Couldn't fetch" straight after submitting; check it again on the next Sunday run, and if it still fails, use URL Inspection on the home page.
- 2026-12-12: the sitemap still showed "Couldn't fetch" (0 pages) and was resubmitted. The file itself is fine: 200, application/xml, valid XML, allowed by robots.txt. URL Inspection showed the home page as "URL is unknown to Google", so Google had never crawled the site. Requested indexing for the home page plus the Linework, Couch, Cue and Backspin pages (not Glaze, which is paused). Next: on the next run, recheck the sitemap status and inspect the home page; once it is indexed, request the compare/ and faq/ pages (about 10 requests a day).
- 2026-12-12 (later): requested Google indexing for 5 guides: couch/samsung-tv-remote-iphone, couch/lost-tv-remote, linework/how-to-trace-a-photo, cue/teleprompter-no-watermark and backspin/reverse-singing-challenge. That makes 10 requests today. Still to request on the next run: couch lg/roku/google-tv guides, linework/phone-lightbox-for-tracing, cue/voice-teleprompter-android, backspin/reverse-singing-party-game, then the compare/ and faq/ pages.

## Bing Webmaster Tools
- 2026-12-12: signed in with Jared's Google account and imported the property from Search Console (view-only Search Console access). The sitemap read straight away: Success, 22 URLs discovered.
- 2026-12-12 later: Jared removed Bing's access to his Google account (it looked suspicious). Not re-added: Bing already has the sitemap (22 URLs), and IndexNow pings Bing directly with no account. Don't sign in to Bing with Google again without asking Jared first; if Bing needs verifying, use a BingSiteAuth.xml file in docs/ instead.

## Store website links (12 Dec 2026)
- Google Play website field: Linework and Backspin changed from their support pages to the main site pages (contact details publish straight away, without review). Cue already pointed to /cue/.
- App Store marketing URL: Linework, Couch and Cue already point to their site pages. Backspin changed from support.html to /backspin/ in #370; it applies with the next Backspin version. Glaze has none (paused).
- Not touched: Backspin's 2 unsent Play description changes from 16 Nov (Linework also shows unsent changes). Those are for Apps master or Jared to send.

## AlternativeTo submitted (13 Dec 2026)
- Account: MerlinWerlin, made with "Sign in with GitHub" (Jared signed in to GitHub); email confirmed from the AlternativeTo email in Jared's Gmail (link checked to be alternativeto.net first).
- Submitted all 4: Linework: Trace & Sketch, Couch: TV Remote, Cue: Teleprompter, Backspin: Reverse Your Voice. Company "Astro Labs AU" (Australia, site https://merlinwerlin.github.io/App-Projects/). Website = our site page; store links filled; icon from docs/<app>/img/icon.png; 3 screenshots each (uploaded from disk; their URL fetch failed).
- Alternatives linked: Linework: SketchAR, Da Vinci Eye, AR Drawing, Art Overlay. Couch: Universal TV Remote Control, OpenTV-Remote, Mando TV, Smart TV - Remote Control. Cue: Teleprompter Premium, Teleprompter Automatic, Teleprompter with Auto Scroll, Teleprompter Record Video, BIGVU. Backspin: Reverse Singing.
- Free review queue: AlternativeTo says it holds several thousand apps and most "will not be looked at for a very long time". It offers paid priority review (US$25, or US$35 with their edits) per app. Declined each time: paying is Jared's call.
- Pricing model / US price left blank (the form wants whole US dollars; not guessed).
- Glaze not submitted (paused).

## Free search push (14 Dec 2026)

Search Console, 28 days: apps site 8 impressions, 0 clicks, avg position 20.9. Queries: "lonework app", "teleprompter cue", "how to project an image from your phone onto paper", "how to trace a drawing from phone". 9 app pages indexed. Plans site started getting impressions on 12 Dec.

Second opinion from Gemini (Jared's account, chat "GitHub Pages SEO"). Used: browser micro-tools as "information gain", a page per real query, breadcrumbs, Organization sameAs to Etsy and Pinterest, a metric/imperial timber guide. Not used: Bing import (Jared removed Bing's Google access), shelf-sag and load figures (woodwork rule: no load claims), Product price/offers schema (no prices on the plans site).

Done:
- Apps site PR #377 (branch marketing/site-tools): free tools linework/tracing-grid-tool, cue/teleprompter-script-timer, backspin/reverse-audio-tool (all in-browser, nothing uploaded), plus guide linework/how-to-project-an-image-onto-paper. Needs Jared's OK to merge; then ping IndexNow for the 4 URLs and request indexing.
- Plans site commit 131ca99: timber-sizes-compared/ (US vs AU vs UK vs EU timber and mattress sizes, linked from every plan's Editions), visible and JSON-LD breadcrumbs on plan pages, Organization schema with sameAs etsy.com/shop/fernfableau and pinterest.com/fernandfableau. 47 URLs, IndexNow 200. Builder copied to marketing/woodwork-site/build_site.py.
- Google "Request indexing" (daily quota hit after 12): apps couch lg/roku/google-tv guides, linework phone-lightbox, cue voice-teleprompter, backspin party game, linework/compare, couch/compare; plans clothesline-plans, bed-plans, furniture-plans, timber-sizes-compared.
- AlternativeTo: pricing filled on all 4 (one-time; US$ Backspin 1-2, Cue 2, Linework 2, Couch 2-3) and Ad-free + No registration ticked where offered. No "missing" items left. Still in the free queue; paid review declined.

Next (free): request indexing for cue/compare, backspin/compare, faq pages and plan pages (about 10 a day); after #377 merges, request the 4 new pages. Needs Jared: new accounts on SaaSHub and Slant; whether pins should link to plan pages instead of Etsy (Etsy is the sale, so left as is).

### Directories and Gemini round 2 (14 Dec 2026, later)
- PR #377 merged (71f96e93); 4 new pages live, IndexNow 200 for 7 URLs.
- SaaSHub: not usable yet. Its submit rules reject "products using free subdomains", which includes github.io. Revisit once there is a custom domain. No account made.
- Slant: www.slant.co and slant.co both return Cloudflare error 526 (bad SSL on their side). Retry later. No account made.
- Gemini round 2 (chat "Indie App SEO Playbook"), useful free items:
  1. Root page at merlinwerlin.github.io (now 404) linking both sites, plus a root robots.txt listing both sitemaps (robots.txt is only read at the host root). Files drafted; creating the public repo merlinwerlin.github.io needs Jared's OK.
  2. Directories that accept github.io or store links: Product Hunt, Indie Hackers products, SideProjectors, Launching Next, AppBrain developer profile (Android), GitHub awesome-* lists for the 3 browser tools. All need new accounts or PRs to others' repos, so Jared's OK first.
  3. Woodwork: Instructables brand account (free mini-project linking the timber guide), LumberJocks / Woodworking Talk brand profiles. No load or safety claims.
  4. Etsy: put the plans site URL in Shop About / Announcement (not in listing descriptions). Changing shop settings needs Jared's OK.
  5. Faceless YouTube Shorts on brand channels (tracing demo, reverse-voice demo, plan render clips).
  6. Reddit brand accounts in weekly promo threads (r/SideProject, r/androidapps, r/BeginnerWoodWorking), following each sub's self-promo rules.
  Skipped: Google Business Profile (needs a physical location), load/sag figures (woodwork rule), Product price schema on the plans site (no prices).
- Root homepage live (14 Dec 2026, Jared OK): repo MerlinWerlin/merlinwerlin.github.io, https://merlinwerlin.github.io/ with root robots.txt listing both sitemaps.
- Fern & Fable decor site live (14 Dec 2026, Jared asked "also create these for our general etsy"): https://merlinwerlin.github.io/fernandfable/ , 31 URLs all 200, IndexNow 202, linked from the root homepage, root robots.txt and the plans home page. Source in marketing/decor-site/. Not yet in Search Console as its own property; Google finds it via the root robots.txt sitemap line.

### Check-up (16 Dec 2026)
- Link crawl of all four sites: 236 internal URLs, 0 broken; 24 Etsy product images all load. External failures were a DNS blip (Play links re-checked 200) and font preconnect hosts (expected).
- Ran the three browser tools live: script timer (301 words -> 2:00, brackets skipped, target table right), grid tool (image loads, outline view and labelled grid draw), reverse tool (file decodes, downloaded WAV is the input reversed).
- Search Console, 28 days: apps 38 impressions (was 8), avg position 17 (was 21), new queries "how to trace a picture from your phone to paper", "linework app". Plans 3 clicks / 24 impressions, all record-storage queries ("vinyl record storage plans pdf", "record player cabinet plans"); 4 plans pages indexed.
- Improvement: every plans category page now has a compare table (plan, skill, finished size, from the listings); record storage page title now "DIY Record Storage Plans (PDF): Vinyl LP Towers, Racks, Consoles and Crates". Re-index requested; IndexNow 200 for the 5 category pages.
- Indexing requested: the 4 new app pages (projector guide, grid tool, script timer, reverse tool) and record-storage-plans.
- Play Console, 28 days: Linework 37 installs / 23 active, Cue 12 / 9, Backspin 7 / 3, no revenue. Linework and Backspin have changes "not yet sent for review" (16 Nov) - for Apps master / Jared.

### Search-led pages (22 Dec 2026)
- Jared, 22 Dec: keep growing views for the apps, plans and Etsy store; app downloads have stagnated, so no further money goes into the apps for now. Free work only.
- Search Console, 28 days to 20 Dec: apps 405 impressions (38 at the 16 Dec check), 2 clicks, position 10.3; top pages linework/ 89, projector guide 80 (1 click), reverse-audio-tool 66, how-to-trace-a-photo 43 (1 click). Plans 151 impressions (24), 7 clicks (3), position 12.5; record-storage-plans is 142 of the 151 and 6 of the 7 clicks.
- New app guides from queries seen: linework/how-to-trace-from-ipad-to-paper, linework/how-to-trace-without-tracing-paper, couch/cast-iphone-to-tv, backspin/reverse-singing-phrases. Fixed "Google TV TV" in the Couch copy.
- New plans page: record-shelf-size-guide (calculator, sizes, capacity table from the listings), linked from the home and record storage pages.
- Search Console: added and verified the root property https://merlinwerlin.github.io/ (covers all sites, incl. the store, which Google had never seen). Keep google64fc2cf9ad130184.html in the root repo.
- Sitemaps: every one shows "Couldn't fetch" in Search Console although the files are valid and return 200. Added root sitemap-index.xml and submitted it and the store sitemap; both also showed "Couldn't fetch" minutes later. Recheck.
- Indexing requested (10): the 4 new app guides, record-shelf-size-guide, root home, store home, lanterns, switch-covers, bonsai-pots. IndexNow 200.

## 16 new plans on the plans site (23 Dec 2026)
- Added pages for the 16 plans that went live on Etsy on 23 Dec (all 16 confirmed on the shop page first). Site is now 65 pages, 55 plans.
- New category page: pet-furniture-plans (litter box cabinet, pet steps, rabbit hutch, cat nook table).
- New "Good to know" line on 12 plan pages, taken from each listing (supervision, wall fixing, fire distance and so on).
- garden-bar-cart is not live yet: do not add it until it is.

## 13 more plans on the plans site (26 Dec 2026)
- Later the same day: stacking-stools added too (in add13.py). That made 81 pages, 69 plans.
- Later again: window-flower-boxes, window-shutters and picket-fence-gate added, with a new category fence-gate-window-box-plans (the Z-brace gate moved there). Site is now 85 pages, 72 plans.
- Google requests also sent for stacking-stools and picket-fence-gate, then the daily quota ran out (12 that day). Still to request: fence-gate-window-box-plans and 23 of the 33 December plan pages.
- Added the 13 plans that went live on Etsy on 26 Dec (all 13 seen on the shop page). That made 80 pages, 68 plans.
- Two new categories: bird house, feeder and beehive plans; garage, shed and workshop plans. The bird feeders, tool shed and tool cart moved there from the garden page.
- Two page addresses differ from the plan folders on purpose: possum-proof-veggie-box is raised-garden-bed-mesh-lid (the plan makes no promise about animals) and esky-cabinet is cooler-cabinet (Esky is a brand name).
- Google indexing requested 26 Dec: garage-shed-plans, bird-house-beehive-plans, litter-box-cabinet, hexagon-picnic-table, surfboard-rack, bike-shelter, backyard-beehive, fire-pit-benches, corner-banquette, nest-box-set. (See the count above for what is left.) Sitemap still says Couldn't fetch.
- Added hanging-basket-tree (4648769507) and clamp-rack (4648770097), both seen live on the Etsy shop page 26 Dec. Now 87 pages, 74 plans. Google indexing not requested yet for these two (daily limit used up).
- Late 26 Dec: 12 more plans added, all 12 seen live on the Etsy shop page: letterbox-on-post, tub-rack, window-catio, router-table-cabinet, fold-down-workbench, solid-workbench, bike-wall-hanger, umbrella-stand-planter, fire-pit-table-lid, veranda-post-table, fishing-rod-rack, mitre-saw-station. New category workbench-plans (sawhorses and clamp racks moved there from garage-shed-plans, which is now storage). Now 100 pages, 86 plans.
- Google indexing still to request for these 12 and workbench-plans (daily limit used up on 26 Dec). Request workbench-plans first.

## 10 more plans on the plans site (27 Dec 2026)
- Added, all 10 seen live on the Etsy shop page: fence-tool-locker, rainwater-tank-screen, van-drawers, letterbox-lift-lid, fence-chalkboard, key-house-shelf, key-slat-panel, hall-mirror-shelf, knife-striped-block, knife-wall-rail. Now 112 pages, 96 plans.
- New categories: entryway-plans and kitchen-plans (umbrella stand, kitchen island, banquette and toddler tower moved there from furniture-plans).
- Sitemap still shows Couldn't fetch in Search Console.
- Google indexing requested 27 Dec (11, then quota ran out): workbench-plans, entryway-plans, kitchen-plans, fence-gate-window-box-plans, window-catio, van-drawers, tub-rack, router-table-cabinet, solid-workbench, mitre-saw-station, rainwater-tank-screen. Next up: umbrella-stand-planter, then the other late December plan pages.

## 2026-12-29: toddler-kitchen-tower removed
- Listing 4646552365 is unavailable on Etsy (checked 29 Dec), so its page and photo are off the plans site: 95 plans, 111 pages.
- Do not use the phrase "Learning Tower" in any copy: the plans session reported a trademark notice from Guidecraft. Site pages and Pinterest pins checked, no uses found.

## 2026-12-29: record search pages
- Why: record-storage-plans got 12 of 14 Google clicks (11-26 Dec); queries were about record storage, bins, cabinets and player stands.
- New: record-crate-plans/ and record-player-stand-plans/ (TOPICS in build_site.py). record-storage-plans/ now has a table of how many records each plan holds (RECORDS). 95 plans, 113 pages.
- Fixed "dIY" in headings.
- Review on 26 Jan 2027 against the numbers in analytics/snapshots.csv.
- Search Console, 29 Dec: 8 plan pages that sell or get views on Etsy were "unknown to Google" (stacking-lp-crates, rolling-kitchen-island, tilted-record-cubby, cantilever-record-tower, z-brace-garden-gate, record-console, floating-king-bed, bird-feeding-table). Earlier requests went to newer plans instead. Corner-banquette was indexed.
- Fixed "Product snippets: 1 invalid item" on both the plans and decor sites: Product data needs a price, review or rating and the sites show no prices, so pages now use CreativeWork.
- Indexing requested 29 Dec (11, all accepted): record-crate-plans, record-player-stand-plans, record-storage-plans, plus the 8 plans above. Three Search Console tabs at once works.
- Sitemap status still "Couldn't fetch"; the file itself loads (200, application/xml).

## 2026-12-29: 20 more plans
- All 20 seen live on the Etsy shop page, facts and warnings taken from each listing. 115 plans, 136 pages.
- New categories: bird-bath-plans, chicken-coop-aviary-plans, outdoor-play-plans (cubby house and fence chalkboard moved there from garden-plans).
- Site name "Wall Jewelry Organizer" uses US spelling like the Etsy title; the slug stays jewellery-organiser.
- Google indexing: today's 11 requests were already used. Next: the three new category pages, then chicken-coop, small-greenhouse, mud-kitchen, outdoor-kitchen, coffee-bar. No pins until a plan gets views (see CAMPAIGN.md).

## 2026-12-29: AI answers baseline (repeat on 26 Jan 2027, signed out)
- **Test signed out.** Jared's signed-in Gemini named us for 6 of 6 questions, but that account has discussed these products, so it proves nothing.
- Signed out, Google AI Overview, "best vinyl record crate woodworking plans pdf": LP Record Crate Plans is the top pick, Tilted Record Cubby also listed. Source is the Etsy listing. Signed in, record-storage-plans was the first web result.
- Signed out, not named: Google "woodworking plans pdf australian metric timber sizes" (Kreg, Bretts, Etsy bundle), "best teleprompter app android no watermark one time purchase" (Nano Teleprompter, Teleprompter Pro - Cue Cards, OwlPrompter), "AR tracing app android no subscription" (Sketchar's free browser tool).
- Signed out, Gemini chat: 0 of 4 (metric plans: Kreg; crate: David Picciuto, Instructables; tracing: Grid Maker Pro, Sketchar; teleprompter: Teleprompter Pro - Cue Cards).
- Built: plans site australian-woodworking-plans/ and uk-woodworking-plans/ (all 115 plans with the local timber from each listing), llms.txt and facts.txt; llms.txt on the decor and root sites. Browser camera tracing tool for Linework is in a pull request.
- AlternativeTo: our 4 apps are still in the free queue (searching "linework" doesn't find it, 29 Dec). Slant still shows error 526. SaaSHub still refuses free subdomains such as github.io, so it needs a custom domain.
- Google indexing, 30 Dec: request australian-woodworking-plans and uk-woodworking-plans first.

## 2026-12-29: four more plans (119 on the site)
- Added bird-feeder, slat-sunset-art, floating-shelves and corner-shelf, plus a wall-shelf-plans/ page with the honeycomb shelves (moved from the furniture page). The bird feeder page carries the bird groups' warnings from its listing.
- Google indexing order from 30 Dec: australian-woodworking-plans, uk-woodworking-plans, wall-shelf-plans, bird-bath-plans, chicken-coop-aviary-plans, outdoor-play-plans, then chicken-coop, small-greenhouse, mud-kitchen, outdoor-kitchen, coffee-bar.

## 2026-12-29 (evening): five more wall shelves (124 on the site)
- Added tilted-book-boxes, black-diamond-plant-shelf, slat-loop-shelf, tall-post-plant-shelf and stepped-slat-shelf to wall-shelf-plans/ (now 8 plans). All seen live on Etsy at AU$4.95 (shows AU$5.45). Each page carries its listing's wall warning. 148 pages live, 0 bad; IndexNow 200.
- Google indexing order is unchanged; wall-shelf-plans is third on 30 Dec.

## 2026-12-29 (night): "no subscription" pages for Linework and Cue
- Why: signed-out AI answers for "AR tracing app android no subscription" and "teleprompter android no watermark one time purchase" didn't name us, and we had no page with those words as its subject.
- Source: Google Play listings, AU, 29 Dec, first six results of each search. Tracing (15): 14 list in-app purchases, 11 list $50 or more, 9 contain ads, 1 (Trace It) has none. Teleprompters (13): 11 list in-app purchases, 8 list $50 or more, 2 (Teleprompter Cut, Teleprompter: Script & Camera) have none and say no watermark, no subscription.
- Published pages name no competitors, as before. Neither app showed in the first 30 Play results for the searches tried.
- PR 379 (browser tracing tool) merged and live; IndexNow 200, 42 URLs. AlternativeTo: Linework still not listed. Slant: 403 to scripts.

## 2026-12-29 (night): store decor titles and pins
- Handmade pieces bring most of the revenue but had one-line titles. Tags were already full and sensible, so only titles changed (Etsy, live). Old -> new:
  - 4475697810: "Kyoto Temple Lantern" -> "Kyoto Temple Lantern, Japanese Pagoda Tea Light Holder, Hand-Stained Wood-Look Zen Decor"
  - 1784176138: "The Cloud - Japanese Bonsai Pot" -> "The Cloud Japanese Bonsai Pot with Drainage Holes, Hand-Stained Wood-Look Planter"
  - 4513913240: "Pagoda Tea Light Holder" -> "Pagoda Tea Light Holder, Japanese Temple Lantern for LED Tealights, Hand-Stained Zen Decor"
  - 4614308748: "Large Pagoda Tea Light Holder" -> "Large Pagoda Tea Light Holder, Japanese Temple Lantern for LED Tealights, Wood-Look Zen Decor"
  - 4498504729: "Lotus Tea Light Lantern" -> "Lotus Tea Light Lantern, Flower Candle Holder for LED Tealights, Meditation and Zen Decor"
- Left alone: 4452199993 has "Hobbit-Style" in its title, which is a brand term, but it is the best earner. Jared's call.
- First decor pins on the Fern & Fable AU board, real photos only. Some listings' first photos look AI-staged; don't pin those without the AI label.
- Compare views with these 30-day figures on 26 Jan 2027.

## 2026-12-30: "no subscription" pages live
- PR 380 merged with Jared's OK. linework/ar-tracing-app-no-subscription/ and cue/teleprompter-one-time-purchase/ are live; IndexNow sent.
- Google indexing: request these two and linework/camera-tracing-tool/ first.

## 2026-12-30: plan page counts corrected; Play search check
- Plans site: "What's inside the PDF" counts updated on 67 plans after the Etsy PDFs were replaced. Checked against the PDFs' real page counts. Accuracy fix only; plan marketing stays on hold.
- Google Play (AU): none of 15 searches showed Linework, Cue or Backspin in up to 30 results. Drafted titles, not applied: "Linework: AR Tracing & Drawing", "Cue: Teleprompter for Video", "Backspin: Reverse Audio Game". Waiting on Jared for Cue; Linework and Backspin have unsent Console changes he said to leave.

## 2026-12-30: Etsy direct traffic
- Direct and referral: 358 visits in 30 days, up 203% (Etsy's figure), the biggest month of 2026 and roughly three times November (read off the chart). Peaks on 14 and 29 Dec.
- Only 6 visits have a named source: YouTube 5, etsy.com 1. Cause unknown for the rest: no source normally means links opened from messages, email, bookmarks or typed addresses. Our own listing checks may be in there too.
- Spread over 80 listings: 55 plans about 155 visits, 25 other items about 174. Top: Kyoto lantern 29, round fairy door 29, LP crates 15, Cloud pot 15.
- Our sites are not named as a source. Copilot sent 1 visit this year.
- Etsy Share & Save (shop is enrolled): orders within 30 days of a click on fernfableau.etsy.com or fernfableau.etsy.com/listing/ID earn 4% back, 6.5% until 4 Jan 2027. Own websites, emails and social pages are allowed; not Etsy messages or listing descriptions.
- Changed: all clickable Etsy links on the decor and plans sites now use that form, no utm. Structured data keeps www.etsy.com.
- RULE for new pins and posts: use https://fernfableau.etsy.com/listing/ID with no parameters. Links on saved pins can't be edited (tried 30 Dec).
- Made an A4 sheet of thank-you cards with a QR to the shop, for parcels. Plan PDFs have no shop link (4 of 4 checked); a fix would belong to the plans chat.
- Same day, Jared OK'd improvements: product pages on the decor site have a "Send to a friend" button (phone share menu, or copies the page address; no tracking). The plans chat was asked to add a shop link and QR to the plan PDFs and replace the files on Etsy.

## 2026-12-30: Google Play listings rebuilt (Jared: "Do all of it")
- Live: titles "Linework: AR Tracing & Drawing", "Cue: Teleprompter for Video", "Backspin: Reverse Audio Game", each with new short and full descriptions checked against the live Android source.
- Linework translated into 11 Play locales, live. Backspin into 14, sent for review; each says the built-in lines are English. Cue is English only, so not translated. AI-reviewed, not checked by native speakers.
- Google's "Import a file" takes a CSV of all languages, but its AI can change text: it put a Spanish word in Backspin's pt-BR. Always compare every field with the source before saving.
- Screenshots: captioned 1080x1920 sets sent for review (Linework 6, Cue 4, Backspin 4). Linework had two at 320x640. Linework's come from the live source on a GitHub emulator (branch marketing/linework-play-capture); shot 1 shows the emulator's virtual room. A real phone photo over paper would be better.
- Google Search Console: indexing requested for ar-tracing-app-no-subscription, camera-tracing-tool and teleprompter-one-time-purchase.
- Review prompts: in the code for Linework and Backspin, but probably not in the live Android builds. Cue's is in open PR 376.
- Linework iPhone wording, not applied (needs App Store Connect and a new version): name "Linework: AR Tracing & Drawing", subtitle "Photo to sketch with lightbox", keywords "camera,stencil,outline,lettering,calligraphy,template,learn,paper,trace,art,mural,kids,craft".
- Baseline before the change, last 28 days: Linework 33 acquisitions, Cue 9, Backspin 8. Not in the first 30 results for any of 15 AU searches. Repeat both on 13 and 26 Jan 2027.

## 2027-01-01: plan marketing back on (Jared: "Start promoting the plans again")
- Plans site now has 133 plans: nine that went live on Etsy on 1 Jan, plus a new bedside-table-plans page. All nine listings were seen in the shop first.
- Google indexing requested (9, all accepted): bedside-table-plans, australian-woodworking-plans, uk-woodworking-plans, wall-shelf-plans, pet-furniture-plans (updated), bird-bath-plans, chicken-coop-aviary-plans, outdoor-play-plans, plans/lean-to-tool-shed. Until now the Australian and UK pages were unknown to Google. corner-banquette is already on Google. IndexNow sent for all 158 pages.
- Next for indexing: chicken-coop, small-greenhouse, mud-kitchen, outdoor-kitchen, coffee-bar, then the new plans that get Etsy views.
- Pins: WW-P33 and WW-P34 are this week's two. Next plan pins from 8 Jan.
- Etsy, last 30 days (3 Dec to 1 Jan): 2,884 visits, 38 orders, 1,321 visits from Etsy marketing and SEO, 370 direct, 52 from Pinterest.
- Later on 1 Jan: nine more plans added (slat-end-coffee-table, leaning-leg-console, leaning-book-table, slat-door-tv-bench, spice-shelf, bathroom-towel-shelf, cat-slat-tent, stepped-bookcase, hall-stand-bench), all seen live on Etsy first. Site is now 142 plans and 168 pages, with a new coffee-side-table-plans page (indexing requested and accepted; IndexNow sent for all 168). bonsai-bridge is not live, so it is left off. The plans chat says new woodworking plans are on hold for a while, on Jared's word.
- Also worth an indexing request next: entryway, kitchen and wall shelf pages, which gained plans today.
- Evening, 1 Jan: bonsai-bridge went live on Etsy and is now on the plans site too (home furniture page). Site is 143 plans and 169 pages. IndexNow sent; no Google request made for it yet.

## 2027-01-01: what caused the Linework download spikes (Jared asked)
- Spike 1, 30 Nov to 2 Dec: 21 Google Play downloads (7, 8, 6). No ads were run. 31 of the week's 37 listing visitors came from links outside Play, 28 of them with a source tag that Google only shows as "Other". Countries: India 8, then Algeria, Turkiye, Tunisia, Iran, Mexico, Malaysia, Egypt, Saudi Arabia, US. Source not found. It wasn't our Google indexing: the apps site had no Google impressions until about 11 Dec, and nothing we posted that week was for Linework. Cue and Backspin didn't move.
- Spike 2, 31 Dec: 6 downloads, all counted as direct. Likely cause: Google's AI answers. Search Console > Performance > Generative AI shows our pages from 26 Dec, with 5 clicks on 30 Dec and 3 on 31 Dec. 6 of the 9 clicks went to linework/ar-tracing-app-no-subscription/, which went live and was sent for indexing on 30 Dec. US, UK, India and Sri Lanka appear in both the clicks and the downloads. Not proven: the numbers are tiny and the Play listing changed the same day.
- What to repeat: a page that answers one buying question, with our own count of what rival apps charge, then an indexing request the same day. Couch and Backspin versions are in a PR.
- Measure with the Generative AI report and Play's UTM source (our buttons are tagged "web"). Check again 13 Jan 2027.
