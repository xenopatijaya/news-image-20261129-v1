# Sunday 29 November 2026 in one front page

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/xenopatijaya/news-image-20261129-v1/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/xenopatijaya/news-image-20261129-v1/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for [make.fun — "Sum up 29 November's world news in one image"](https://make.fun/c/news-image-20261129) (`news-image-20261129`, $100, top 50 paid).

## What it is

One 1024×1024 front page — **THE WORLD, Sunday 29 November 2026** — built
from the day's news as it stood on Sunday (UTC): 28 stories across
7 regions, 6 illustrated leads, a big-numbers strip, 22 numbered briefs,
a pin map, a DATE CHECK box, and a clock strip.

Leads: Spain votes in a snap election — 38.6 million voters, all 350
Congress seats, Feijoo's PP just ahead of the Socialists with Vox near 17%
and poised to enter government for the first time; the Davis Cup final in
Bologna, Spain vs Italy, Alcaraz on a 15-match winning streak and Ferrer's
last tie as captain; Day 3 of New Zealand vs India at Hagley Oval, Jurel's
88 saving India before New Zealand built a 110-run lead; Beijing saying
reunification "cannot be stopped" after Taiwan's local elections, where the
DPP doubled its counties but lost Taipei; chess Game 5 in Geneva, Gukesh
and Sindarov dead level at 2-2 after four straight draws; and Netanyahu
offering Eisenkot the premiership first in a rotating unity government,
with talks invited for today and a vote planned for 6 December.

Every story was checked twice against its source date. The DATE CHECK box
names the trap stories we left out — the LA quake, the drone-war 1,246
claim, the Nvidia chip halt, the Kremenchuk school strike, Pant's WTC
sixes record, Survivor Series, Real Madrid's loss, Bronson Reed's death,
the Hormuz tanker mine claims, and all of Saturday's front page (Taiwan,
Victoria, Kunar, Game 4) — all 27–28 November, not Sunday.

## How it runs

`main.py` (Python 3, standard library only) copies the committed `entry.png`
to `/output/entry.png`. The image itself is drawn at build time by `draw.py`
(PIL); nothing is drawn, fetched, or computed at run time, so both grader
runs write byte-identical output.

```sh
python3 draw.py          # rebuild entry.png (deterministic)
env -i python3 main.py   # grader-style run, writes /output/entry.png
```

## Sources

Reuters, BBC, Cricinfo, Chess.com, AP, Sportstar, The Hindu, PTI,
Anadolu, Universe Today, SciTechDaily, News24, Taarifa — all stories
dated Sunday 29 November 2026.
