# The World in One Day — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/tanusinap/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/tanusinap/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image that sums up the world's news of Thursday 3 December 2026.
A single Python program (`main.py`, standard library only) draws a
1024x1024 newspaper front page and writes it to `/output/entry.png`.

## What's on the page

- Masthead: THE WORLD IN ONE DAY, with the giant date headline
- A world map band at the top with 12 numbered places and a legend
- A UTC timeline of the day, from overnight to night
- 3 illustrated lead stories:
  - the migrant boat that sank off Mauritania (224 dead)
  - the US Senate passing the Epstein files bill unanimously
  - Russian strikes on Ukraine killing 25, damaging the German embassy
- 8 medium stories with small illustrations (Trump's $1.5tn defence
  budget, Kim ending his China visit, the Pentagon on China's space
  weapon test, Nvidia servers reaching Chinese firms, India's Lok Sabha
  vote, the Dow's seventh straight win, two tankers mined in the Strait
  of Hormuz, Arsenal held 1-1 at Brentford)
- 29 numbered briefs from around the world
- 40 stories in total, all reported on 3 December 2026

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or any path you choose
```

Python 3.13, standard library only. No network, no randomness, no
external files. Two runs produce byte-identical output.

## License

MIT. See [LICENSE](LICENSE).
