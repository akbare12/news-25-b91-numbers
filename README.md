[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![Rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b91-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![Reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b91-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

# The World in Numbers — 25 November 2026

One-page newspaper front page (1024×1024) summing up world news on
Wednesday 25 November 2026. NUMBERS angle: a strip of the 6 biggest
numbers of the day on top, plus a big-number badge on every hero and
card scene.

## The three heroes

- **Trump hits 14 partners with new tariffs** — China 20%, EU 15%,
  Vietnam 20%, after an 8-month Section 301 probe.
- **Kospi crashes 6.16%** — Samsung −9.87%, SK Hynix −11.05%, foreign
  funds sell a net ₩1.95 trillion; the circuit breaker tripped at
  09:08 local time.
- **Shenzhou-24 docks at Tiangong** — Pakistan pilot Muhammad Zeeshan
  Ali becomes the first foreign astronaut aboard China's station.

## Inside the page

- 50 stories across 10 regions: 3 heroes + 10 cards + 37 ALSO items.
- 10 cards, incl. the Bogor gold mine (9 dead, 17 trapped), the Cairo
  tanker fire (31 dead) and 76 hostages freed in Cartagena.
- World map with 13 numbered pins, a region bar totalling 50, a
  6-milestone UTC timeline, and a DATE CHECK naming what did NOT
  happen on 25 Nov (Huawei verdict was 24 Nov; PIF Tower 11 injured
  was 24 Nov; Nvidia CEO reinstated 23 Nov).
- Every story carries a certainty letter: C = confirmed (official
  source), R = reported, CL = claimed (unverified). See HOW SURE in
  the footer of the image.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow
  (1024×1024, under 1 MiB), with programmatic overflow checks:
  no headline or deck is cut off and every badge sits inside its
  scene box.
- `main.py` is stdlib-only (os + shutil): it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` for the grader.

## Sources

Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au. All stories
dated 25 November 2026 unless marked otherwise in the image.
