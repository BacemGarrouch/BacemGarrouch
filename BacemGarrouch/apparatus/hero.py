"""Hero: a fresh run of Wald's sequential probability ratio test, once a day.

Forty cases. In half of them something is really wrong. Evidence arrives one noisy
observation at a time, and each line stops as soon as it crosses a boundary. The seed is
the date, so anyone can reproduce the picture:  python -m apparatus --date 2026-12-23
"""
import math
import random

from .draw import *

CASES, EFFECT, ERROR = 40, 0.5, 0.05   # effect size d in sigmas; alpha = beta
BOUND = math.log((1 - ERROR) / ERROR)
FIXED = math.ceil((2 * 1.6449 / EFFECT) ** 2)   # sample size of the equivalent fixed test


def experiment(date):
    rng = random.Random(f"apparatus/{date}")
    runs = []
    for i in range(CASES):
        fault, llr, path = i % 2 == 0, 0.0, [0.0]
        while abs(llr) < BOUND:
            x = rng.gauss(EFFECT if fault else 0.0, 1.0)
            llr += EFFECT * x - EFFECT ** 2 / 2
            path.append(llr)
        runs.append(dict(fault=fault, path=path, wrong=(llr > 0) != fault, n=len(path) - 1))
    return runs


def render(date, narrow=False):
    runs = experiment(date)
    wrong = sum(r["wrong"] for r in runs)
    mean = sum(r["n"] for r in runs) / CASES
    longest = max(r["n"] for r in runs)
    W, H = (400, 470) if narrow else (840, 462)
    m = 20 if narrow else 36
    top, bot = (196, 368) if narrow else (180, 380)
    mid, x0, x1 = (top + bot) / 2, m, W - m
    span = max(60, longest)
    X = lambda k: x0 + (x1 - x0 - 58) * k / span   # the last strip is kept free for the labels
    Y = lambda v: mid - max(-1.13, min(1.13, v / BOUND)) * (bot - top) / 2
    STEP = 0.085    # seconds per observation: every case runs on the same clock

    b = []
    Q1, Q2 = "When have you seen enough ", "to act?"
    size = (W - 2 * m) / (width(Q1, 1, "serif") + width(Q2, 1, "italic"))   # one line, margin to margin
    if narrow:
        b += [text(m, 40, "Bacem Garrouch", 17, BONE, "bold"),
              text(m, 90, "When have you", 43, BONE, "serif"), text(m, 136, "seen enough ", 43, BONE, "serif"),
              text(m + width("seen enough ", 43, "serif"), 136, "to act?", 43, BONE, "italic")]
    else:
        b += [text(m, 48, "Bacem Garrouch", 18, BONE, "bold"),
              text(m, 118, Q1, size, BONE, "serif"), text(m + width(Q1, size, "serif"), 118, Q2, size, BONE, "italic")]
    band = 24
    b += [rect(x0, top - band, x1 - x0, band, "url(#ha)"), rect(x0, bot, x1 - x0, band, "url(#hh)"),
          line(x0, top, x1, top, ACT, 1.6), line(x0, bot, x1, bot, HOLD, 1.6),
          line(x0, mid, x1, mid, FAINT, 1, 'stroke-dasharray="1 5"')]
    for label, y, col in (("act", top - 7, ACT), ("hold", bot + 17, HOLD)):
        w = width(label, 17, "bold")
        b += [rect(x1 - w - 14, y - 16, w + 14, 22, INK), text(x1 - 2, y, label, 17, col, "bold", "end")]
    lines, ends = [], []
    for r in sorted(runs, key=lambda r: r["wrong"]):
        dur = r["n"] * STEP
        pts = [(X(k), Y(v)) for k, v in enumerate(r["path"])]
        up = r["path"][-1] > 0
        lines.append(poly(pts, BONE, 1.7 if r["wrong"] else 1,
                          f'pathLength="1" class="p" style="animation-duration:{n(dur)}s" opacity="{1 if r["wrong"] else .42}"'))
        x, y = pts[-1]
        d = f'class="e" style="animation-delay:{n(dur + .5)}s"'
        if r["wrong"]:
            ends.append(f'<g {d}>{circle(x, y, 9, INK, f"stroke={chr(34)}{BONE}{chr(34)} stroke-width={chr(34)}1.8{chr(34)}")}'
                        f'{circle(x, y, 3.2, ACT if up else HOLD)}</g>')
        else:
            ends.append(circle(x, y, 3.2, ACT if up else HOLD, d))
    b += lines + ends + [circle(x0, mid, 3.5, BONE)]
    word = {0: "None was", 1: "One was"}.get(wrong, f"{wrong} were")
    circled = "" if not wrong else " (circled)"
    a1 = "40 cases, half of them real faults."
    a2 = f"{word} decided wrongly{circled}."
    c1 = f"{mean:.0f} observations on average; a fixed-size test needs {FIXED}."
    base = bot + band
    if narrow:
        b += [text(m, base + 24, a1, 14.5), text(m, base + 44, a2, 14.5), text(m, base + 64, c1, 14.5),
              text(m, base + 86, f"Run of {date}", 13)]
    else:
        b += [text(m, base + 32, f"{a1} {a2}", 16), text(m, base + 54, c1, 16),
              text(x1, base + 54, f"Run of {date}", 16, anchor="end")]
    css = (".p{stroke-dasharray:1;animation:d linear .5s backwards}.e{animation:f .25s backwards}"
           "@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes f{from{opacity:0}}")
    desc = (f"{CASES} noisy evidence paths start at one point and wander until each crosses the upper boundary, act, or the "
            f"lower boundary, hold. {wrong} ended on the wrong side. Average {mean:.0f} observations. Run of {date}.")
    if narrow:
        H = 496
    return svg(W, H + (0 if narrow else 14), "When have you seen enough to act?", desc, "".join(b), css,
               hatch("ha", ACT, 5, 1, 45, .55) + hatch("hh", HOLD, 7, 1, -45, .4))
