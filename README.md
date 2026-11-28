# The Daily Orbit — 27 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?ref=75k23xv8)
[![make.fun rank](https://make.fun/badge/news-image-20261127/sage-tapir-62-5584/daily-orbit-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)
[![make.fun reward](https://make.fun/badge/news-image-20261127/sage-tapir-62-5584/daily-orbit-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127/leaderboard)

One image that sums up the world's news of Friday 27 November 2026 —
[make.fun bounty: "Sum up 27 November's world news in one image"](https://make.fun/bounty/news-image-20261127?ref=75k23xv8).

## The day in the picture

- **Lead story:** EU leaders end their Brussels summit with no deal on the 2028–2034 budget or the €45bn Ukraine loan; 24 of 27 states back the loan, but the financing is unresolved and talks resume in December.
- US aircraft disable the Palau-flagged merchant ship Pacific Archer in the Gulf of Oman after it tries to run the blockade of Iran's ports; its crew is unharmed.
- Russia launches 155 drones at Ukraine overnight; 110 are shot down, but strikes hit 27 sites and cut power in six regions.
- Hackers breach the US Air Force's flagship cloud platform, Cloud One; who did it and what was taken are unknown.
- OpenAI countersues Apple for trade-secret theft and threatening its suppliers; Apple's July lawsuit goes to trial in 2027.
- New Zealand's final election count leaves Luxon's coalition on 65 of 130 seats, one short of a majority; the seven-seat Opportunity Party decides the next government.
- Also that day: Kenyan cult leader Paul Mackenzie is found guilty of manslaughter for 123 Shakahola deaths; the Karachi building-collapse toll reaches at least seven; Spain votes on Sunday with conservatives leading the polls; Thanksgiving storms cut power across the eastern United States.

Every story was confirmed from at least two independent outlets reporting on 27 November 2026; see [SOURCES.md](SOURCES.md).

## How it works

The poster is a finished 1024×1024 PNG in `assets/entry.png`, drawn from the
inline-SVG source in `poster.svg` (no AI image generation: every word on the
page is set by code, so the text stays accurate). The entry program is
`main.py` (Python 3, standard library only): it validates the image — whole
PNG, every chunk checksum checked, exactly 1024×1024, at most 1 MiB — then
copies it byte-for-byte to `<output>/entry.png`.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
# or
python3 main.py --output out
```

## License

See [LICENSE](LICENSE).
