"""The contribution snake, treated as the routing problem it is.

Active days are cities on the week x weekday grid, distance is Manhattan. Up to 15 active
days the route is solved exactly (Held-Karp dynamic programming). Beyond that it is 2-opt
from several starts and the caption says so.
"""
import datetime as dt
import json
import os
import math
import random
import urllib.request

from .draw import *

FILE = HERE / "data" / "contributions.json"
QUERY = ("query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{"
         "weeks{contributionDays{date contributionCount}}}}}}")


def refresh():
    """Update the stored calendar. Any failure keeps the previous one."""
    old = json.loads(FILE.read_text())
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("contributions: no GITHUB_TOKEN, keeping stored calendar")
        return
    try:
        req = urllib.request.Request(
            "https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"l": old["login"]}}).encode(),
            {"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "apparatus"})
        with urllib.request.urlopen(req, timeout=30) as r:
            weeks = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = [d for w in weeks for d in w["contributionDays"]]
        if not days:
            raise ValueError("empty calendar")
    except Exception as e:   # network, auth, schema: the profile must not break for any of them
        print(f"::warning::contributions not refreshed ({type(e).__name__}: {e})")
        return
    new = {"login": old["login"], "fetched": days[-1]["date"],
           "days": {d["date"]: d["contributionCount"] for d in days if d["contributionCount"]}}
    FILE.write_text(json.dumps(new, indent=1) + "\n")


def dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def route(pts):
    """Shortest open route through all points -> (order, length, proven_optimal)."""
    m = len(pts)
    if m < 2:
        return list(range(m)), 0, True
    D = [[dist(a, b) for b in pts] for a in pts]
    if m <= 15:
        best = [{i: (0, -1)} if s == 1 << i else {} for s in range(1 << m) for i in [max(0, s.bit_length() - 1)]]
        for s in range(1, 1 << m):
            for last, (c, _) in list(best[s].items()):
                for j in range(m):
                    if not s >> j & 1:
                        t, v = s | 1 << j, c + D[last][j]
                        if j not in best[t] or v < best[t][j][0]:
                            best[t][j] = (v, last)
        s = (1 << m) - 1
        last = min(best[s], key=lambda i: (best[s][i][0], -i))
        length, order = best[s][last][0], []
        while last != -1:
            order.append(last)
            s, last = s ^ (1 << last), best[s][last][1]
        ok = True
    else:
        rng, order, length, ok = random.Random(0), None, 1e9, False
        for k in range(8):
            o = list(range(m))
            if k:
                rng.shuffle(o)
            improved = True
            while improved:
                improved = False
                for i in range(m - 1):
                    for j in range(i + 1, m):
                        old = (D[o[i - 1]][o[i]] if i else 0) + (D[o[j]][o[j + 1]] if j < m - 1 else 0)
                        new = (D[o[i - 1]][o[j]] if i else 0) + (D[o[i]][o[j + 1]] if j < m - 1 else 0)
                        if new < old:
                            o[i:j + 1] = o[i:j + 1][::-1]
                            improved = True
            c = sum(D[a][b] for a, b in zip(o, o[1:]))
            if c < length:
                order, length = o, c
    if pts[order[0]] > pts[order[-1]]:
        order = order[::-1]
    return order, length, ok


def render(date, narrow=False):
    data = json.loads(FILE.read_text())
    end = dt.date.fromisoformat(max(data["fetched"], max(data["days"], default=data["fetched"])))
    weeks = 26 if narrow else 53
    first = end - dt.timedelta(days=(end.weekday() + 1) % 7 + 7 * (weeks - 1))   # a Sunday
    active = sorted((dt.date.fromisoformat(d), c) for d, c in data["days"].items() if dt.date.fromisoformat(d) >= first)
    pts = [((d - first).days // 7, (d - first).days % 7) for d, _ in active]
    order, length, exact = route(pts)
    W = 400 if narrow else 840
    m = 20 if narrow else 36
    cell = (W - 2 * m) / weeks
    top = 26
    C = lambda p: (m + (p[0] + .5) * cell, top + (p[1] + .5) * cell)
    H = top + 7 * cell + (76 if narrow else 58)
    b = [circle(*C((w, k)), max(1.1, cell * .09), FAINT) for w in range(weeks) for k in range(7)
         if first + dt.timedelta(days=7 * w + k) <= end]
    # Manhattan legs: along the week first, then across to the next one.
    walk, at = [], {}
    for i in order:
        p = pts[i]
        if walk:
            x, y = walk[-1]
            while y != p[1]:
                y += 1 if p[1] > y else -1
                walk.append((x, y))
            while x != p[0]:
                x += 1 if p[0] > x else -1
                walk.append((x, y))
        else:
            walk.append(p)
        at[i] = len(walk) - 1
    steps = max(1, len(walk) - 1)
    T = max(5.0, min(16.0, steps * .2)) + 3
    move = (T - 3) / T * 100
    css = [f".s{{animation:s {n(T)}s linear infinite}}@keyframes s{{0%{{stroke-dashoffset:{steps}}}{n(move)}%,100%{{stroke-dashoffset:0}}}}"]
    if len(walk) > 1:
        b.append(poly([C(p) for p in walk], FAINT, max(1.5, cell * .16)))
        b.append(poly([C(p) for p in walk], BONE, max(2, cell * .3), f'pathLength="{steps}" stroke-dasharray="{steps}" class="s"'))
    big = max((c for _, c in active), default=1)
    for i, (d, c) in enumerate(active):
        r = cell * (.27 + .2 * math.sqrt(c / big))
        x, y = C(pts[i])
        pc = at[i] / steps * move
        css.append(f".c{i}{{animation:c{i} {n(T)}s linear infinite}}@keyframes c{i}{{0%,{n(max(0, pc - .01))}%{{fill:{INK}}}{n(pc + .5)}%,100%{{fill:{HOLD}}}}}")
        b.append(circle(x, y, r, HOLD, f'class="c{i}" stroke="{HOLD}" stroke-width="1.6"'))
    chrono = sum(dist(a, c) for a, c in zip(pts, pts[1:]))
    total = sum(c for _, c in active)
    span = "the last six months" if narrow else "the last year"
    l1 = f"{total} contribution{'s' * (total != 1)} on {len(active)} day{'s' * (len(active) != 1)} in {span}." if active else f"No public contributions in {span}."
    l2 = f"Shortest route through them: {length} steps, " + ("solved exactly." if exact else "by 2-opt, not proven optimal.") if len(active) > 1 else ""
    if len(active) > 1 and chrono > length:
        l2 = l2[:-1] + f" ({chrono} in date order)."
    y = top + 7 * cell
    if narrow:
        b += [text(m, y + 32, l1, 15), text(m, y + 54, l2, 15)]
    else:
        b += [text(m, y + 36, l1 + " " + l2, 16)]
    return svg(W, H, "Contribution route", f"{l1} {l2}", "".join(b), "".join(css))
