# THE WORLD IN ONE DAY — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jontumpil/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jontumpil/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page newspaper front page summing up the world's news of
**Sunday 29 November 2026**: **44 stories, 16 regions, 25 fields,
14 drawn scenes** — Spain votes in a snap general election, Taiwan's
count ends with the KMT ahead, and Myanmar strikes kill dozens at a
wedding venue and a school.

## What is inside

- 44 stories, every one dated 29 November 2026 and checked against its
  source, each with a written summary (40–70 words), a named source
  and a CONFIRMED / REPORTED tag.
- 14 hand-drawn scenes with a key fact in every caption, a dot-matrix
  world map with per-region markers, a UTC timeline of the day, and a
  DATE CHECK panel stating the dating rule the page follows.
- The program validates its own story data (counts, word counts,
  tags, hours) before it draws anything.

## Run it

```sh
python3 -P -s main.py   # writes entry.png to $MAKEFUN_OUTPUT_DIR (/output)
```

Pure Python standard library — no Pillow, no network, no third-party
code. The program writes only to `MAKEFUN_OUTPUT_DIR` and never writes
to the repository. Two runs produce a byte-identical `entry.png`.

## License

MIT — see `LICENSE`.
