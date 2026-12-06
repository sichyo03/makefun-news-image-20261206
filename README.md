# News Image — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/sichyo03/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/sichyo03/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Entry for the make.fun bounty [Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206):
one 1024×1024 broadsheet front page summing up Sunday 6 December 2026 —
48 stories across 12 regions, every one happened or first reported that day,
each panel with a named source and a "how sure" badge (OFFICIAL / CONFIRMED /
REPORTED / CLAIM / ONGOING), a world map with the pictured stories pinned
(the Bitcoin slide is global, so story 3 has no pin),
plus a DATE CHECK footer listing the big stories from other days (the Fujian
tunnel fire, the Fort Hood execution, Spain's election, the UK–EU summit)
that were deliberately left out because they are not 6 December news.

## How it works

- `draw_frontpage.py` draws the page with PIL (vector-style scenes, no
  photos, no network) and writes `entry.png`. Rendering is deterministic:
  two runs produce a byte-identical PNG.
- `main.ts` (Node 22, standard library only) copies `entry.png` to the
  output directory (`MAKEFUN_OUTPUT_DIR`, default `/output`) and verifies
  the copy (exact byte length plus the PNG IEND marker).

Run locally:

```sh
python3 draw_frontpage.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Licence

MIT — see LICENSE.

---

<sub>Entered on [make.fun](https://make.fun/?ref=p3gwn12d&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
