# The World Today — 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Takoyaki061/make-fun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Takoyaki061/make-fun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

A newspaper front page summing up world news of **Friday 27 November 2026**,
drawn entirely in code by `main.py` (Python standard library only — the PNG
is encoded by hand with `zlib` + `struct`, and all text uses a hand-built
5x7 bitmap font, so it runs in the grader's stdlib-only python:3.13 image).
`main.py` renders a deterministic 1024x1024 PNG to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`, else `./out/`).

Layout A (classic broadsheet) was picked over two other compositions
(four quadrants, whose headlines clipped at the edges, and a lead art band,
whose wide skyline read as heavy black bars) for its clear lead hierarchy
and its legibility at thumbnail size. DeepSeek, consulted as a critic,
agreed: A wins on hierarchy and readability.

## The four stories

1. **Gaza: 10 killed in strikes (Deir al-Balah).** Israeli strikes continue
   despite a year-old ceasefire; Hamas says it will discuss a response.
   (Reuters)
2. **UK net migration at a 30-year low.** Net 77,000 in the year to June,
   the lowest since 1997 outside the pandemic. (ONS, BBC, NYT)
3. **Chess: Game 3 ends in a draw.** Gukesh and Sindarov still level in the
   World Championship match. (India Today, The Hindu)
4. **Two SpaceX shares for every US child.** Musk pledges one share from
   SpaceX and one of his own — about $18bn in all. (Reuters, The Hindu)

## Run it

```sh
python3 main.py        # layout A (default)
python3 main.py B      # four quadrants
python3 main.py C      # lead art band, three columns
```

Each run is deterministic: the same layout always produces byte-identical
output (verified: two runs of layout A share sha256
`aba57c40832a5ad933cf3caada21637d5ce5a9015d1d6c36a94ce52885c3fbf7`).

Entry for the [make.fun bounty](https://make.fun/bounty/news-image-20261127).
