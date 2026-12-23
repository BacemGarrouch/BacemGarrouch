"""python -m apparatus            redraw everything
python -m apparatus --daily    refresh the calendar, redraw the two figures that change
"""
import argparse
import datetime as dt
from pathlib import Path
from xml.dom import minidom

from . import contributions, hero, plates

OUT = Path(__file__).parent.parent / "assets"


def main():
    a = argparse.ArgumentParser(prog="apparatus")
    a.add_argument("--daily", action="store_true")
    a.add_argument("--date", default=dt.datetime.now(dt.timezone.utc).date().isoformat())
    a = a.parse_args()
    dt.date.fromisoformat(a.date)
    jobs = {"hero": lambda k: hero.render(a.date, k), "route": lambda k: contributions.render(a.date, k)}
    if a.daily:
        contributions.refresh()
    else:
        jobs |= {f.__name__: f for f in (plates.livingmap, plates.tunance, plates.pyronet, plates.methods)}
    OUT.mkdir(exist_ok=True)
    done = {}
    for name, f in jobs.items():
        for narrow in (False, True):
            s = f(narrow)
            minidom.parseString(s)   # never publish a broken file
            done[f"{name}{'-narrow' if narrow else ''}.svg"] = s
    for name, s in done.items():     # write only once every figure has rendered
        (OUT / name).write_text(s, encoding="utf-8", newline="\n")
        print(f"{name:24}{len(s) / 1024:7.1f} kB")


main()
