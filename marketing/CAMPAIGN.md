# App campaign: automated posting for the live apps

Jared handed marketing to Claude on 10 Nov 2026 (roadmap Decision log): Claude posts without asking each time, **only
on the business accounts**. This file is the campaign system. The Claude scheduled task **"App marketing daily
(posting)"** (task id `app-marketing-daily`, 18:20 Sydney, needs the PC and Chrome with Claude in Chrome) follows it.
Created 10 Nov 2026 with Jared's go-ahead; a copy of its prompt is in `marketing/campaign/DAILY_TASK.md`.

Apps in rotation (from `apps.json`, stage `live`):
| App | Where | Link to use |
|---|---|---|
| Linework: Trace & Sketch | iPhone + Android | https://apps.apple.com/au/app/id6826041969 or https://play.google.com/store/apps/details?id=com.jared797.linework |
| Cue: Teleprompter | **Android only** | https://play.google.com/store/apps/details?id=com.jared797.cue |
| Backspin: Reverse Your Voice | **Android only** | https://play.google.com/store/apps/details?id=com.jared797.backspin |
| Couch: TV Remote | **iPhone only** (added 12 Nov 2026) | https://apps.apple.com/au/app/couch-tv-remote/id6826135134 |
| Glaze: Icon Themes & Widgets | **iPhone only** (live 16 Nov, added 17 Nov 2026) | https://apps.apple.com/au/app/glaze-icon-themes-widgets/id6826415074 |

Cue and Backspin posts always say "on Android" / "Google Play" until `appStoreUrl` is set in `apps.json`. Couch posts
always say "on iPhone" / "App Store" (no `playUrl`). Couch pins: `marketing/pins/couch-live-2026-11.json`; reel `co-r01`.
Glaze is the same (iPhone only). Glaze pins: `marketing/pins/glaze-live-2026-11.json`; pins come from Home Screens rendered from the real theme art (marketing/glaze/kit/screens.py, GLAZE_LAYOUT=corner or apps: one artwork in a top corner or apps only in the top half), never from apps/glaze/store/screenshots/6.9/ (Jared, 17 Nov: those don't show the themes properly). Reel `gl-r01`
is held. Glaze is a Pinterest-first app: give it every other open 19:00 slot through November.

## Channels (checked 10 Nov 2026 in Jared's Chrome)
| Channel | Account | State | Use |
|---|---|---|---|
| Pinterest | Fern & Fable business (`fernandfableau`), board **Fun & Useful Phone Apps** | signed in, working | 1 app pin a day at 19:00; 1 woodwork-plan pin a day at 12:00 on **DIY Woodworking Plans** |
| TikTok | Fern & Fable (`fernandfableau`, 358 followers, bio "DIY woodworking plans"), not Jared's personal | signed in, working | 3 app videos a week |
| Instagram | Fern & Fable business (`fernandfableau`). **Never `jaredbradley7`** | signed in, working | Same videos as Reels, 3 a week |
| Facebook | none linked to the Instagram account (Edit profile shows "Facebook: Connect") | needs Jared | Cross-post Reels once a Fern & Fable Page is linked |
| Threads | signed out | needs Jared | Uses the Instagram login; Jared signs in once as `fernandfableau` |
| YouTube Shorts | only a personal channel "Jared Bradley" | needs Jared | Don't post there; Jared adds a Fern & Fable / Astro Labs brand channel if wanted |
| X | signed out, no account | needs Jared | optional |
| Reddit | blocked for Claude in Chrome by the extension's safety list | drafts only | Weekly run drafts answers in the hub; Jared posts them |
| Product Hunt, AlternativeTo | signed out | needs Jared | One-off launch listings (see below) |

### Other free places worth using (Jared creates the accounts, Claude does the rest)
1. **AlternativeTo**: free account, then add each app as an alternative under "teleprompter", "tracing / lightbox"
   and "voice reverse" categories. Lasting search traffic. Claude can fill the listings once signed in. Linework and
   Couch listing text is drafted in `marketing/discovery/DISCOVERY.md` (16 Nov); waiting on Jared's yes to the account.
2. **Product Hunt**: one launch per app (Cue and Linework fit best). Needs a maker account; launches go best on a
   weekday with a gallery of the store screenshots (ready in `apps/<slug>/store/jpg`).
3. **Threads**: log in with the Instagram account once; then the daily run posts the same reel or a screenshot + one
   line, two or three times a week.
4. **Facebook Page** for Fern & Fable linked to the Instagram account: Reels cross-post automatically.
5. **YouTube Shorts**: the reels are already 1080x1920 and under 20 s. Needs a brand channel, not the personal one.
6. **Reddit** (Jared's own account): answer real questions first, say "I made this" once, follow each sub's promo
   rules (read the sidebar rules each time; not yet checked from this PC because the extension blocks Reddit).
   Candidate subs: creator/YouTube-beginner subs (Cue), r/AndroidApps (Cue, Backspin), drawing-help subs (Linework),
   party-game subs (Backspin). The weekly run keeps the draft replies in the hub.
7. Free app directories (to check, not yet verified): AppAgg, AppAdvice for Linework on iOS, Uptodown/Softonic for
   the Android apps.

## Method from 29 Dec 2026 (this replaces the woodwork-plan parts of Cadence below)
Why: in 29 Nov-28 Dec Etsy counted 2,501 visits. 1,075 came from "Etsy marketing and SEO" (Google etc.) and 45 from
Pinterest. The best plan, the LP crates (525 views, 8 orders), got 211 of its 256 visits from that source and none from
Pinterest. 29 plan pins had a median of 10 views each; only 3 passed 100. On our own site the record storage page got
12 of 14 Google clicks. One month of small numbers, so check it again rather than treating it as settled.

1. **Search first.** Plan work goes to pages that match what people type. Start from real queries (Search Console,
   Etsy per-listing search terms), and only build a page when at least 3 plans fit and it says something the plan pages don't.
2. **No daily plan pin.** At most 2 a week, and only for a plan with 40+ Etsy views in 30 days or a pin that passed 100 views.
3. **One pin per plan until it proves itself.** Under 100 views after 30 days: don't re-pin it. Over 100: make one new
   version with a different photo and headline.
4. **Pin style to test:** real-looking room photo plus one short, concrete line ("About 135 records in three diamonds").
   For the same plan it beat the title-style pin in 6 of 8 pairs, but they were on different boards, so it isn't proven.
5. **Google indexing requests** (11-12 a day): category and topic pages first, then plans with Etsy views. Not every plan.
6. **Every Sunday:** Etsy visits by source, top 10 plans, Search Console pages and queries, pins over 100 views. Write down
   one thing to do more of and one to stop.
7. **Check on 26 Jan 2027:** record page clicks (was 12), the two new record pages, and visits from Etsy marketing and SEO (was 1,075).
8. **Get named by other sites.** An arXiv preprint (2606.20065, 102,025 AI answers, author part-owns the tool used) found brands' own
   sites got only 2.9% of citations, and listicles 21%. A Toronto study (2509.08919) also found AI answers lean on third-party
   sites. So look for real plan roundups to pitch. Sending a pitch needs Jared's OK. A 29 Dec search for record storage plan
   roundups found mostly shops and single-build blogs, no list to pitch yet.
9. **Pages for AI answers:** numbers, comparisons, definitions and how-to steps went with more use of a page in 2604.25707
   (preprint, correlation only); Q&A format did not. So put tables and real sizes before more FAQ.
10. **Monthly AI check:** same unbranded questions, signed out, logged as ai_mentions.
11. **Plan prices (Jared put Claude in charge, 29 Dec):** change one or two at a time, log each in snapshots.csv (metric price_aud),
   and compare visits, orders and revenue before and after. First two, 29 Dec: LP crates 4.95 to 7.95 (251 visits, 8 orders,
   AU$39.60 in 30 days; similar crate plans about AU$8.80 shown price) and corner banquette 12.95 to 8.95 (76 visits in the week read
   on 29 Dec, 0 orders; several similar plans AU$6.60-9.10). Shown prices include 10% GST for Australians. Review 26 Jan 2027: at 7.95 the crates
   earn the same revenue with about 5 orders per 251 visits.
12. **No brand names in plan titles or tags.** Etsy removed the toddler kitchen tower plan (4646552365) on 29 Dec after an
   intellectual property notice from Guidecraft. Don't relist or promote it. Its title used "Learning Tower"; the notice's exact ground is
   in Etsy's email, not read. More violations can cost the shop its account.

## Cadence
- **Pinterest**: one app pin a day at 19:00 Sydney and one woodwork-plan pin a day at 12:00 (rotating all 18 live plans, newest first; booked to 2 Dec),
  each scheduled up to 7 days ahead with "Publish at a later date".
  Rotate apps; never the same app two days running when another app has unused items.
- **TikTok + Instagram**: Mon, Wed and Fri. Post the next `queued` reel in `marketing/campaign/queue.json` to both.
- **Weekly stats (Sunday run)**: append readings to `marketing/analytics/snapshots.csv` (see Logging), run
  `analyze.py`, and adjust: the app or format with the best save/click rate gets the next extra slot; formats with no
  views after 2 weeks stop.
- New material: when the queue has fewer than 3 reels or 5 pins left, make more from the **real store screenshots**
  (`apps/<slug>/store/jpg/...`): reels with `marketing/video/render.py` and `"fit": "contain"` shots (see
  `marketing/*/media/2026-11-10/*.storyboard.json`), pins with `marketing/pins/render_pins.py` (`PYTHONUTF8=1`).
  The older OpenAI storyboards (2026-10-24..26) are colour cards saying "Coming soon to iPhone": don't post them.

## Claims bank (only these; from the store listings)
- Linework: trace photos/templates onto real paper with a camera overlay or lightbox; lock, touch lock, focus lock;
  photo to outline on the device (Plus after the 14-day trial); 1,900+ templates, letters in 16 styles, Workshop;
  no ads, no subscription, no account; own-photo tracing stays free; Plus is one A$2.99 purchase.
- Cue: script near the camera; unlimited scripts, steady scroll, mirror/flip, countdown, recording with no watermark
  (all free); Cue Plus is optional, one-time, adds Voice Pace (scrolls while you talk, waits when you pause), Voice
  Follow, caption export, Word import; 7-day trial that doesn't auto-charge.
- Backspin: say a line, hear it backwards, copy it, it flips your copy forwards and scores sound, rhythm and length;
  first 10 scored rounds free; party mode for 2 to 8 players; daily challenge; no account, no ads.
- Couch: universal TV remote for iPhone over home Wi-Fi; Roku, Samsung Tizen, LG webOS, Google TV / Android TV, Fire TV
  in beta (platform names only to say what it works with, never as a logo or endorsement); power, d-pad, touchpad,
  phone keyboard, volume, channels, app launcher, casting photos/videos, switch TVs in one tap, Simple mode, Wake-on-LAN;
  7-day free trial that never charges, then Couch Plus A$3.99 once with Family Sharing; finding and adding TVs stays
  free; no ads, no subscription, no account, Data Not Collected. Not: infrared, Android, "every button free" (outdated).
- Glaze: over 140 original themes, each with a wallpaper, matching icons and five artworks for widgets; one tap to
  use a theme, then Glaze lists the next steps; small Home Screen widgets (Artwork 1-5 follow the theme, Custom 1-5 show
  your own pictures); icons are Home Screen shortcuts, originals unchanged, every step and the undo shown; Live Photo
  maker; 10 premium themes free to keep (e.g. Alpine Starlight, Cloud Atelier); Glaze Plus is a yearly subscription,
  A$2.99 a year, no free trial; no account, no ads, no tracking, photos never leave the iPhone; 11 languages.
  Not: "no subscription", "one-time", Medium/Large/Lock Screen widgets, live wallpapers, "free trial".
- Never: "best", "only", "#1", "never drifts", competitor or franchise names, song lyrics, plain "free" without the
  trial/Plus wording. App content is not marked AI-made (it's real screenshots). On TikTok tick "Disclose post
  content > Your brand".

## How-to (what has tripped runs before)
- **Pinterest** (pin builder https://au.pinterest.com/pin-creation-tool/): upload with the file input, then **find the
  form fields again** (they re-render after each upload): title, description (a contenteditable), link, board (should
  already say Fun & Useful Phone Apps), tick "Publish at a later date", pick the day in the calendar and 07:00 PM in
  the time menu. Click **Schedule** (or Publish), then click **Schedule/Publish again in the confirmation dialog**:
  two clicks. Leave "Mark as AI-modified" off. Check https://au.pinterest.com/fernandfableau/scheduled-pins/ afterwards.
  Leave the two old drafts in the drafts list alone. After the second Schedule click, wait for "Scheduled for <date>"
  on the page before navigating away: leaving early (12 Nov) left two pins as drafts and two duplicate drafts behind.
  Woodwork-plan pins: board **DIY Woodworking Plans**, "Mark as AI-modified" **on** (the photos are AI renderings),
  12:00 PM, link to the Etsy listing with `?utm_source=pinterest&utm_medium=pin&utm_campaign=plans-2026-11`. Plan:
  `marketing/pins/woodwork-plans-2026-11.json`; images: `marketing/pins/woodwork/make_pins.py` (check: no duck).
- **TikTok** (https://www.tiktok.com/tiktokstudio/upload): upload, dismiss the "automatic checks" prompt with Cancel,
  focus the description editor (`.public-DraftEditor-content`), select all, type the caption, then type each hashtag,
  wait 2 s, then a space (the first hashtag sometimes gets swallowed: re-check the text). Settings > Show more >
  Disclose post content > Your brand. Schedule it (Jared OK'd scheduling and its one-time consent on 11 Nov): pick a Mon/Wed/Fri at 19:30, one reel a day, never several at once.
  The new post's URL is the first `/video/` link on https://www.tiktok.com/tiktokstudio/content.
- **Instagram** (instagram.com, check the profile says `fernandfableau` first): Create > Post > file input > OK on the
  "shared as reels" notice > Select crop > 9:16 > Next > Next > caption > Share, then wait about 30 s for "Your reel has
  been shared". **Leave "Share to Facebook (Georgia Molden)" OFF**: that's a personal profile. Never press Escape in
  the dialog (it asks to discard the post). Reels links aren't clickable: write "on Google Play" /
  "on the App Store and Google Play" and keep the link in the profile.
- Chrome screenshots time out on this PC; work from `find`, `read_page`, `get_page_text` and small JS reads instead.

## Google Flow video trial (started 15 Nov 2026, Jared: "Yes, trial it")
Flow (https://flow.google.com) is signed in on Jared's Chrome with Google AI **Plus**. Don't sign up, buy credits or accept
new terms; anything like that goes to Jared.
- **Credits** (Google's help page support.google.com/flow/answer/16526234, read 15 Nov 2026):
  - Every account gets 50 free credits a day; they don't roll over.
  - Plus adds 200 a month on top. On 15 Nov the balance was 250 before the trial.
  - Upscaling to 1080p costs **0** credits on Plus. 4K needs an upgrade.
- **Cost per 8 s clip:** Veo 3.1 Lite 10, Veo 3.1 Fast 20, Veo 3.1 Quality 100, Omni 1.2 Flash at 720p 24 (3 a second).
- **Veo 3.1 Fast and Quality retire on 5 Dec 2026.** Make future clips on **Omni 1.2 Flash**, which Google says keeps scenes and
  characters more consistent. Set it in the project's agent settings: Video generation default, 9:16, x1.
- **How:**
  1. Keep "Confirm before generating: Always", so each clip shows its credit cost before you approve it.
  2. Upload the photo through the hooked file input. Use the plan's clean photo from `products/<slug>/images/nano/`, not the square with the bar.
  3. Add it as an ingredient, then ask for one image-to-video clip that keeps the build identical: no ducks, no extra parts, no text.
  4. Download at 1080p after Jared has approved downloads. Files land in Downloads.
- **What came out letterboxed:** a 3:4 photo comes back inside a 9:16 frame with black bars. `marketing/woodwork/media/2026-11-15/cut_reels.py` zooms
  in to fill, drops Flow's audio (Jared: it didn't line up) and adds a silent track, so a platform sound can be added at posting.
  It also adds the title overlay and an "Etsy plan" end card.
- **Review:** Jared reviews every Flow clip and reel before anything is queued or posted. AI-made woodwork reels get the AI label on
  both platforms. An app opener may use AI only for a 1-2 s lifestyle shot, never for the app's screens.
- **Trial so far (15 Nov):**
  - The waterfall table push-in and the man-with-mug clip were made on Veo 3.1 Fast for 40 credits, with no warping.
  - The reels are in `marketing/woodwork/media/2026-11-15/`. They are **trial only, not for posting**.
  - Jared's verdict (15 Nov): the clips look good, but there's no AI video "just for the sake of it". They were too short, didn't show the table
    off, and jumped straight to branding. Keep Flow in reserve for a specific job, e.g. a first-frame/last-frame morph between two real photos
    where a plain transition looks flat (Omni 1.2 Flash, one 4-6 s clip).
  - **Woodwork video is paused (Jared, 15 Nov: "just don't do anything with it right now").** Make no woodwork videos and use no Flow
    until Jared raises it again. A photo-and-PDF-page slideshow sample (`ww-reel-waterfall-stack-table.mp4`, local only) was cancelled.
  - Rules for when woodwork video comes back:
    - No slow zooms or close push-ins on the AI plan photos. Zooming exposes the flaws in the AI images.
    - Don't spend Flow credits on demos to show Jared.
  - Everything else carries on: the 12:00 woodwork pins (still images) and the app reels made from real store screenshots.

## App discovery beyond Google (Jared, 16 Nov 2026: "start pushing some of these autonomously")
Full notes, research and every draft: `marketing/discovery/DISCOVERY.md`.
- **App Store keywords/subtitles** (in `apps/<app>/store/listing.json`, go live with each app's next submitted version;
  never submit a build just for this): Linework subtitle "AR tracing & drawing on paper" + new keywords; Couch and
  Backspin new keywords. No brand names in Apple keywords (guideline 2.3.7).
- **Google Play** (Backspin and Linework short + full descriptions): saved in Play Console 16 Nov, waiting in Publishing
  overview for Jared to press Submit/Send for review (Claude's send click was blocked by the PC's permission check).
- **Linework In-App Event "Trace your own Christmas cards"** was submitted to App Review on 21 Nov 2026 and is waiting for review.
  - Runs 1 Dec 00:00 to 24 Dec 23:30 Sydney time; publishes from 22 Nov once approved.
  - Special Event badge, no purchase needed, deep link `linework://templates`.
  - Images: `marketing/linework/events/` (Nano Banana Pro camera-tracing shot).
- **In-App Events / Promotional Content**: drafts for Couch
  (holiday TV nights, 20 Dec-5 Jan, may be rejected as not a real event) and Backspin on Play (Christmas party, if eligible).
- **AlternativeTo**: Linework and Couch listings drafted; account needs Jared's yes.
- **Pins**: every third 19:00 app pin links to the app's compare page (`utm_campaign=compare-2026-11`).

## Glaze launch (Jared, 17 Nov 2026: "glaze was released within one day lol - can you start the marketing campaign")
Glaze 1.0.42 went live on the App Store on 16 Nov 2026 (approved within a day).
- **Site**: `docs/glaze/` product, compare, alternatives and FAQ pages plus `facts.txt`/`llms.txt`, built by
  `marketing/site/build.py` from `marketing/site/answers.json` (the builder now handles a yearly Plus: `plus.billing`).
  Live once the PR merges and GitHub Pages deploys.
- **Images redone (Jared, 17 Nov: "the art works are ment to be one up in the corner and then like only the apps in the top half")**:
  the store screenshots were pulled. The 3 scheduled pins were deleted and re-scheduled with new Home Screens
  (Alpine Starlight with one Saturn artwork in the corner, Cloud Atelier apps only, Cobalt Caravan with the compass in
  the corner), in `marketing/glaze/media/2026-11-17/screens/`. The Instagram reel was deleted. GL-T04..06 need new images.
- **Pinterest**: GL-T01..06 first rendered from the store screenshots; GL-T01, T02 and T03 scheduled for 17, 19 and 20
  Nov at 19:00 on Fun & Useful Phone Apps (AI label off). GL-T04..06 are next. Once `docs/glaze/` is live, a Glaze pin can
  link to `glaze/compare/` per the compare-page rule.
- **Instagram**: reel `gl-r01` posted 17 Nov, deleted the same day at Jared's request (wrong images), Facebook
  share off.
- **TikTok**: `gl-r01` uploaded but TikTok Studio's Schedule button did nothing (3 tries, no error, 17 Nov). It is first
  in the queue for the next TikTok slot.
- Glaze's own Pinterest boards idea (`apps.json` boards: Aesthetic Lock Screens, iPhone Home Screen Ideas) is not done:
  app pins stay on Fun & Useful Phone Apps until Jared wants more boards.

## Downloads watch
Every daily run reads Play Console (signed in) and App Store Connect (signed in on 10 Nov but it signs itself out
often; when it has, the run skips it and says so) and sends Jared a phone notification the first time each app shows a download, then at 10,
50 and 100. State: `marketing/analytics/first_downloads.json`. The first 1-2 Linework iPhone downloads are probably Jared
and his partner.

First reading, 10 Nov: Linework on iPhone had **8 first-time downloads** (plus 1 redownload, 64 impressions, 10 product
page views) in the 30 days to 8 Nov UTC. Running totals on the page: 5 by 6 Nov, 6 by 7 Nov, 8 by 8 Nov. Play Console
still showed no acquisitions for any app.

## Logging (source of truth: `marketing/analytics/`)
- `marketing/analytics/posts.csv`: add a row the moment anything goes live (pin, reel, TikTok, Reddit reply, directory listing), `post_id` = `pin-<id>`, `ig-<id>`, `tt-<id>`, `rd-<id>`, `dir-<site>`. Scheduled pins get their row when they go live.
- `marketing/analytics/snapshots.csv`: append only, one number per row, metric names from `marketing/analytics/README.md`. The Sunday run appends per-post and account readings for every channel, plus Etsy traffic sources (`visits_from_pinterest` etc.) and Play/App Store installs and store page views.
- Decide cadence and mix with `python marketing/analytics/analyze.py` (`--json` for data, `--stale 7` for posts needing a reading).
- `marketing/POSTED.md` stays as the human-readable log.
- Use tracking links for every new post (record the exact link in `link_target`): Google Play `https://play.google.com/store/apps/details?id=com.jared797.<app>&referrer=utm_source%3D<channel>%26utm_medium%3D<format>%26utm_campaign%3Dlive-2026-11`, App Store `https://apps.apple.com/au/app/id6826041969?ct=<channel>-live-2026-11`. Pins scheduled on 10 Nov use plain links (they were queued before the register existed).

Commit log changes straight to `main` (see the task).
