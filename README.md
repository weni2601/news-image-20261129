# Sum up 29 November 2026's world news in one image

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/weni2601/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/weni2601/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129)
— $100, 50 places paid. Deadline: Tue, 1 Dec 2026, 00:00 UTC
(Sel, 1 Des 2026, 07.00 WIB).

Builder: [@jill-velentine](https://make.fun/profile) / GitHub
[weni2601](https://github.com/weni2601) — payouts to Solana wallet
`CofS6zxDDiHY3bpQNuJ91wF1hx8TWqLQGAzLDfyhTbU2`.

## What it does

`main.py` reads the fixed story list in `news.json` and draws a
1024×1024 PNG that sums up the world's news of Sunday 29 November 2026
as a one-page newspaper — "THE WORLD IN ONE DAY".

### v3 — the current version

The framework follows the front-page pattern the user liked (a
Saturday 28 November 2026 example: dark masthead bar with counts, big
serif date title, italic deck, UTC timeline strip, a lead story with a
seat chart beside a numbered "where it happened" map, twelve
drawn-scene cards with status badges, an "also on" list, a date check
box and a status legend). The *structure* is the same kind of
framework; every headline, summary, drawing, colour and line of code
is original to this entry — nothing was copied from that example or
any other entry.

- Masthead bar: 39 STORIES • 12 REGIONS • 22 FIELDS • 13 DRAWN SCENES
- Serif title "Sunday 29 November 2026" + red deck: "Spain votes, a
  tanker burns off Hormuz, Taiwan's DPP doubles its wins"
- UTC timeline: ≈00:00 Hormuz mine report, 08:00 Spain polls open,
  11:00 Taiwan results, 19:00 Spain polls close, 23:00 Hormuz tanker fire
- Lead #1 Taiwan: original Taipei 101 illustration, LOCAL VOTE tag,
  headline, 22-seat chart (KMT 11 / Indep. 1 / DPP 10), CONFIRMED badge
- Numbered world map "WHERE IT HAPPENED" with 13 pins (picture numbers)
  placed by longitude/latitude, plus a 3-column legend
- Drawn scenes #2–#13: original geometric art strips with number
  circles, status badges (CONFIRMED / REPORTED / CLAIM / OFFICIAL),
  black category tags, region lines, serif headlines, bold lead lines
  and time + source lines — Hormuz, Spain, Gaza, Beijing, London,
  Shan, Benghazi, Kyiv, Melbourne, Comayagua, California, Kunar
- "ALSO ON SUNDAY 29 NOVEMBER": stories #14–#39, each with its source
- DATE CHECK box listing other days' news that was left out, and a
  footer legend explaining the status badges

39 stories in total, from 12 regions and 22 fields: elections in Spain,
Taiwan, Victoria and Algeria; the Hormuz tanker mine fire and the
Iran–Starlink report; Gaza, Myanmar, Ukraine, Benghazi and the Black
Sea ceasefire proposal; China's green-energy market; the UK DWP
cyberattack; OpenAI vs Apple and Anthropic; the Iron Bowl and
Brentford 4-0 Man Utd; and more.

The program is fully offline and deterministic: no network access, no
randomness, no current time. Running it twice produces byte-identical
output. v1 (6 stories) is kept as `entry-v1.png` / `news-v1.json` /
`main-v1.py`; v2 (39 stories, 9 regions, 14 fields) as `entry-v2.png` /
`news-v2.json` / `main-v2.py`.

## Run it

```bash
python3 main.py
```

Requires Python 3.13 (also runs on 3.12) and Pillow (`pip install pillow`).
It writes `/output/entry.png` and a local preview `entry.png`.

Output: 1024×1024 PNG, under 1 MiB. v3 verified: 199,736 bytes,
SHA-256 `c7b1ace0446235cc426b62be84a4808edf2bad6f23aa3213546cb615f1b06afb`
(identical across two runs).

## Verify determinism

```bash
python3 main.py
sha256sum /output/entry.png
python3 main.py
sha256sum /output/entry.png
```

Both hashes must match.

## Sources

Reuters, Al Jazeera, BBC, FT, Focus Taiwan / CNA, MSF, Xinhua, IRNA,
TechCrunch, AP, CNN, ABC, Washington Post, Field Level Media,
First Feed, AppiSToS, Inshorts, ewsinsurance — 27–29 Nov 2026. See
`news.json` for the per-story source lines. The image is a summary; see
the sources for full stories. A few lower-profile items come from
aggregators (ewsinsurance / Inshorts / AppiSToS); the big stories come
from Reuters, Al Jazeera, BBC, FT, Focus Taiwan, MSF, Xinhua and
Washington Post.

## License

MIT — see `LICENSE`.
