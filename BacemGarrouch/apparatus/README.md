# apparatus

The program that draws the profile. Python 3.11+, standard library only.

```bash
python -m apparatus                      # redraw everything
python -m apparatus --date 2026-12-23    # reproduce the hero of a given day
python -m apparatus --daily              # what the GitHub Action runs
```

| File | Draws | Changes |
|---|---|---|
| `hero.py` | Wald's sequential test on 40 simulated cases, seeded by the date | daily |
| `contributions.py` | Shortest route through the active days. Exact up to 15 days, 2-opt beyond, and the caption says which | daily |
| `plates.py` | The three project figures and the methods graph | when `data/` changes |

`data/*.json` records the source commit and settings of each run. If the GitHub API fails, the last
calendar is kept and the figures still render.

In the project figures and the hero, blue is evidence being held and orange is a commitment to act.

`glyphs.json` holds outlines from [Old Standard TT](https://fonts.google.com/specimen/Old+Standard+TT) and
[IBM Plex Sans Condensed](https://github.com/IBM/plex), both under the SIL Open Font License 1.1. GitHub blocks external
fonts inside images, so text is drawn as shapes.
