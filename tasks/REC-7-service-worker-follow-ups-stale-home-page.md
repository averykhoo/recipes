---
type: Task
id: REC-7
title: 'Service worker follow-ups: stale home page offline, full storage, slow-connection edge cases'
brief: found in the REC-6 review; the stale offline home page matters most
pri: LATER
state: open
deps: []
source: session 2026-12-25a
created: 2026-12-25
moved: 2026-12-25a
updated: 2026-12-25a
---

Service worker follow-ups found while reviewing REC-6. The first two are older than REC-6.

1. The home page can be stale offline. A visit to `/recipes/` is saved under that key, but the warm refreshes only `/recipes/index.html`, and `matchPage` tries the exact key first. Seen in Chrome: after a deploy, offline `/recipes/` showed the old version.
2. If `cache.put` throws (storage full), an online visit to an unsaved page shows the Offline page, because the good response is discarded in `pageNetworkFirst`. Found by the reviewer.
3. A tap is lost if the tapped page takes more than 10 s and a new build takes over at that moment (`LEAVING_MS` in `head_custom.html`).
4. A page too slow to download within the warm's 20 s limit is never saved by the warm, for example `static/3d-moon-widget.html` on a very slow connection. By reading only.
5. An interrupted warm resumes on the next page load, not when the connection returns. By reading only.

## Traps

- none yet

## Read first

- scripts/sw_template.js
- .jekyll-build/_includes/head_custom.html

## Log
