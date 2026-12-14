# Fern & Fable handmade decor site

Live: https://merlinwerlin.github.io/fernandfable/ (repo MerlinWerlin/fernandfable, GitHub Pages from main).
25 product pages (every non-plan Etsy listing in shop fernfableau on 14 Dec 2026) in 5 categories: lanterns, AU/NZ switch covers, bonsai pots, stands, crochet patterns.

Rules: facts only from the live Etsy listing text; no prices; no safety, certification or child claims (the build asserts this); lanterns always say LED tealight only, not included; switch covers say AU/NZ fittings only; crochet patterns say digital PDF. Photos are the listing photos, served from Etsy's image CDN.

Update: edit products.json (one entry per live listing), run `python build_shop.py`, commit site/ to the fernandfable repo (needs `git config core.longpaths true` on Windows), then ping IndexNow (key 312b0e34adcbf754230d51cadef7735b, file is in the site root).
