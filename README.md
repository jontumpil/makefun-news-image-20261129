# THE WORLD IN ONE DAY — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jontumpil/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jontumpil/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One newspaper page that sums up the world's news of Sunday 29 November 2026:
**48 dated stories from 11 regions and 11 fields**, every story with a written
summary, a named source, and a CONFIRMED / REPORTED tag.

## The day in brief

Spain votes the Socialists out — the People's Party and Vox win a combined
majority and Pedro Sanchez concedes. Taiwan finishes counting its local
elections (KMT 11, DPP 10) and votes to bring nuclear power back. Myanmar
military strikes kill 49 in Rakhine and Kayah. Iran says two tankers hit
naval mines in the Strait of Hormuz. Israel approves a pilot stabilisation
force for Gaza.

## Date discipline

Every story on the page happened, or was first reported, on 29 November 2026,
verified against its named source. Stories whose original date could not be
confirmed as 29 November were left out. The page carries a DATE CHECK box
stating this, and each story is tagged CONFIRMED (verified by the named
source) or REPORTED (claimed, not yet independently verified).

## How it works

`main.py` renders the page with the standard library only — a 5x7 bitmap font,
procedural scene drawings, a dot-matrix world map, a local-time timeline, and
four dense story columns — and writes `entry.png` to `MAKEFUN_OUTPUT_DIR`
(default `/output`). It never writes to the repository. Two runs produce
byte-identical output. Run it with:

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`stories.py` holds the data and a self-check (story/region/field counts,
40–70 words per summary, valid tags and times). `draw_frontpage.py` holds the
renderer and the PNG encoder.
