# Fern & Fable woodworking plans site

Live: https://merlinwerlin.github.io/fernandfable-plans/ (repo MerlinWerlin/fernandfable-plans, GitHub Pages from main, root). Published 12 Dec 2026 with Jared's OK.

- 46 pages: one per live Etsy plan (39), 5 category pages, a beginner page and the home page. Buy buttons go to each Etsy listing (utm_source=fernfable-site).
- `extract.py` reads the woodwork project (read-only): etsy-upload/_joint-audit/ETSY-LISTING-IDS.md plus the round-2 IDs, and each etsy-upload/<slug>/3-listing-text.txt. It writes plans.json.
- `build_site.py` writes site/. To update: run extract.py, add any new slug to a category in CATS, run build_site.py, copy site/ into the fernandfable-plans repo, push, check all URLs return 200, then ping IndexNow (key file <32hex>.txt in the site root).
- Rules from the Woodwork plans session: live listings only (no drafts: clotheslines, cubby, toddler tower, bar cart, trestle desk, corner banquette). No prices (placeholders in the files; Etsy shows the real price). No strength, load, weight, wind, tip-over, child-safe or certified claims; "sturdy" is stripped and lines about kids are dropped. Photos are labelled as AI renderings. Skill and materials cost only as each listing states them.
- Search: IndexNow pinged 12 Dec (40 URLs, 202). Google Search Console property verified by google64fc2cf9ad130184.html (keep that file). Sitemap submitted 12 Dec; indexing requested for home, record-storage-plans, garden-plans and beginner-woodworking-plans. Next: request bed-plans and furniture-plans, then the plan pages, about 10 a day.
- Commits to that repo use MerlinWerlin@users.noreply.github.com.

- 12 Dec (later): added 5 plans the Woodwork master reported live (cubby-house-sandpit, fold-down-wall-airer, y-post-clothesline, timber-hoist-clothesline, pergola-clothesline), each checked live on Etsy first. New clothesline-plans category. extract.py now also reads the newer '## Title / ## Description' listing files. The site/ folder is the publish repo, so the build keeps site/.git. 46/46 URLs 200; IndexNow 200 for 46.
