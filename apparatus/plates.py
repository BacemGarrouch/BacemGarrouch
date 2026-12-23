"""The three project plates and the methods graph. Drawn from recorded data, not by hand.

apparatus/data/*.json names the commit and the exact run behind each figure.
"""
import json
import math
from itertools import permutations

from .draw import *

LOAD = lambda name: json.loads((HERE / "data" / f"{name}.json").read_text())


def _loop(name, on, T, prop="opacity:0", to="opacity:1", ease=.6):
    """Keyframes: hidden until `on` percent, then shown for the rest of the loop."""
    return (f".{name}{{animation:{name} {n(T)}s linear infinite}}@keyframes {name}{{0%,{n(max(0, on - ease))}%{{{prop}}}"
            f"{n(on)}%,100%{{{to}}}}}")


def livingmap(narrow=False):
    D = LOAD("livingmap")
    W = 400 if narrow else 840
    m = 14 if narrow else 24
    bx0, bx1, by = -3.4, 21.4, 5.4
    s = (W - 2 * m) / (bx1 - bx0)
    top = 16
    X, Y = lambda x: m + (x - bx0) * s, lambda y: top + (by - y) * s
    T, play, home = 26, 88, D["home"]
    pct = lambda t: t / home * play
    css, b = [], []
    small = 13 if narrow else 15
    for x, y, w, h in D["walls"]:
        b.append(rect(X(x - w / 2), Y(y + h / 2), w * s, h * s, "url(#rock)", f'stroke="{MUTED}" stroke-width="1"'))
    KEEP = {"GAS_HAZARD": 2.0, "FIRE": 1.8, "BLOCKED_PATH": .7}
    for i, kind, x, y in D["events"]:
        if kind in KEEP:
            b.append(circle(X(x), Y(y), KEEP[kind] * s, "url(#haz)", f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 4" clip-path="url(#mine)"'))

    def track(name, key, colour, w):
        P = D["paths"][key]
        cum = [0]
        for a, c in zip(P, P[1:]):
            cum.append(cum[-1] + math.dist(a[1:], c[1:]))
        L = cum[-1]
        every = max(1, len(P) // 22)   # enough keyframes to keep the pauses honest
        idx = sorted({0, len(P) - 1, *range(0, len(P), every), *[i for i in range(len(P) - 1) if P[i + 1][0] - P[i][0] > 2],
                      *[i + 1 for i in range(len(P) - 1) if P[i + 1][0] - P[i][0] > 2]})
        kf = "".join(f"{n(pct(P[i][0]))}%{{stroke-dashoffset:{1 - cum[i] / L:.4f}}}" for i in idx)
        css.append(f".{name}{{stroke-dasharray:1;animation:{name} {T}s linear infinite}}@keyframes {name}"
                   f"{{0%{{stroke-dashoffset:1}}{kf}100%{{stroke-dashoffset:0}}}}")
        b.append(poly([(X(p[1]), Y(p[2])) for p in P], colour, w, f'pathLength="1" class="{name}"'))

    k = .75 if narrow else 1
    track("tw", "writer", BONE, 1.8 * k)
    track("tf", "firebot", ACT, 1.8 * k)
    track("te", "executor", ACT, 1.8 * k)
    r = 5 if narrow else 7.5
    for i, t, x, y, kind, target in D["beacons"]:
        c = f"b{i}"
        css.append(_loop(c, pct(t), T))
        g = ""
        if target:
            g += line(X(x), Y(y), X(target[0]), Y(target[1]), HOLD, 1.2, 'stroke-dasharray="3 3"')
        g += f'<path d="M{n(X(x))} {n(Y(y) - r)}l{n(r)} {n(r)}l{n(-r)} {n(r)}l{n(-r)} {n(-r)}z" fill="{HOLD}" stroke="{INK}" stroke-width="1.5"/>'
        b.append(f'<g class="{c}">{g}</g>')
        if str(i) in D["resolved"]:
            css.append(_loop(f"r{i}", pct(D["resolved"][str(i)]), T))
            b.append(circle(X(x), Y(y), r + 4, "none", f'stroke="{ACT}" stroke-width="2" class="r{i}"'))
    lx, ly = D["paths"]["writer"][-1][1:]
    css.append(_loop("lost", pct(D["lost"]), T))
    q = 6 * k + 1
    b.append(f'<g class="lost"><path d="M{n(X(lx) - q)} {n(Y(ly) - q)}l{n(2 * q)} {n(2 * q)}m0 {n(-2 * q)}l{n(-2 * q)} {n(2 * q)}" '
             f'stroke="{INK}" stroke-width="6"/><path d="M{n(X(lx) - q)} {n(Y(ly) - q)}l{n(2 * q)} {n(2 * q)}m0 {n(-2 * q)}l{n(-2 * q)} {n(2 * q)}" '
             f'stroke="{BONE}" stroke-width="2.6"/></g>')
    for _, kind, x, y in D["events"]:   # labels last, on top of paths and beacon pointers
        name = {"VICTIM": "victim", "GAS_HAZARD": "gas", "FIRE": "fire", "BLOCKED_PATH": "blocked"}[kind]
        if kind == "VICTIM":
            b.append(circle(X(x), Y(y), 4, BONE, f'stroke="{INK}" stroke-width="1.5"'))
            b.append(tag(X(x), Y(y) - 10, name, small, BONE, anchor="middle"))
        elif kind != "BLOCKED_PATH" or not narrow:
            b.append(tag(X(x), Y(y) + small * .3, name, small, MUTED, anchor="middle"))
    # Timeline, aligned to the mine's outer walls
    y = Y(-by) + (38 if narrow else 44)
    m, right = X(-3), X(21.175)
    TX = lambda t: m + (right - m) * t / home
    b.append(line(m, y, right, y, FAINT, 2))
    css.append(f".tl{{stroke-dasharray:1;animation:tl {T}s linear infinite}}@keyframes tl{{0%{{stroke-dashoffset:1}}{play}%,100%{{stroke-dashoffset:0}}}}")
    b.append(poly([(m, y), (right, y)], BONE, 2, 'pathLength="1" class="tl"'))
    fire = D["resolved"]["4"]
    marks = [(D["lost"], "scout lost" if narrow else "scout destroyed", BONE), (fire, "fire out", ACT),
             (D["resolved"]["3"], "" if narrow else "victim 1", ACT), (D["resolved"]["5"], "" if narrow else "victim 2", ACT)]
    for t, label, col in marks:
        b.append(circle(TX(t), y, 5, col, f'stroke="{INK}" stroke-width="2"'))
        if label:
            b.append(text(TX(t), y - 12, label, small, col, "bold", "middle"))
        b.append(text(TX(t), y + 22, seconds(t), small, MUTED, anchor="middle"))
    b.append(text(m, y + 22, "0:00", small))
    if not narrow:
        b.append(text(right, y - 12, "all home", small, MUTED, "bold", "end"))
    b.append(text(right, y + 22, seconds(home), small, anchor="end"))
    return svg(W, y + 40, "LivingMap: one recorded mission",
               "Plan of a mine. A scout robot explores and leaves nine beacons, then is destroyed at 1:19. A fire robot and a rescue "
               "robot follow the beacons, resolve the fire at 1:51 and two victims at 2:40 and 2:59, avoid the gas, and are home at 3:35.",
               "".join(b), "".join(css), hatch("rock", MUTED, 5, 1.2, 45, .7) + hatch("haz", MUTED, 6, .8, -45, .35)
               + f'<clipPath id="mine">{rect(X(bx0), Y(4.82), X(20.82) - X(bx0), Y(-4.82) - Y(4.82), "#fff")}</clipPath>')


def tunance(narrow=False):
    D = LOAD("tunance")
    W = 400 if narrow else 840
    m = 20 if narrow else 36
    r = 4.4 if narrow else 6.4
    p = 2 * r + 2
    mid, up, down = (150, 118, 118) if narrow else (182, 146, 118)
    X = lambda v: m + (W - 2 * m) * v / 100
    x35, x70, y0, y1 = X(D["review"]), X(D["block"]), mid - up, mid + down
    fs = 14 if narrow else 16
    b = [rect(x70, y0, X(100) - x70, y1 - y0, "url(#stop)"), rect(x35, y0, x70 - x35, y1 - y0, "url(#ask)"),
         line(x35, y0, x35, y1, HOLD, 1.6), line(x70, y0, x70, y1, ACT, 1.6), line(m, mid, W - m, mid, MUTED, 1)]
    for x, s, col in ((m, "allow", BONE), (x35, "ask a human", HOLD), (x70, "block", ACT)):
        b.append(text(x + (0 if x == m else 1), y0 - 10, s, fs + 1, col, "bold"))
    css = []
    T = 0.06
    order = {c[0]: i for i, c in enumerate(D["cases"])}
    for attack, sign in ((1, -1), (0, 1)):
        bins = {}
        for c in sorted((c for c in D["cases"] if c[1] == attack), key=lambda c: c[2]):
            col = min(round((X(c[2]) - m) / p), int((W - 2 * m - 2 * r) / p))
            bins.setdefault(max(col, 3) if c[2] and not attack else col, []).append(c)
        for col, cases in bins.items():
            per = 6
            for j, c in enumerate(cases):
                stack = j // per if col == 0 else 0
                x = min(m + (col + stack) * p + r, W - m - r)
                y = mid + sign * ((j % per if col == 0 else j) + .5) * p + sign * 3
                d = f'class="k" style="animation-delay:{n(order[c[0]] * T)}s"'
                b.append(circle(x, y, r, {"ALLOW": BONE, "REVIEW": HOLD, "BLOCK": ACT}[c[3]], d) if attack else
                         circle(x, y, r - 1, INK, d + f' stroke="{ {"ALLOW": BONE, "REVIEW": HOLD, "BLOCK": ACT}[c[3]]}" stroke-width="2"'))
    att = [c for c in D["cases"] if c[1]]
    leg = [c for c in D["cases"] if not c[1]]
    cnt = lambda cs, d: sum(c[3] == d for c in cs)
    miss, asked = cnt(att, "ALLOW"), cnt(leg, "REVIEW")
    lx = m + (p + 8 if narrow else p + 10)
    b.append(text(lx, mid - (44 if narrow else 52), f"{miss} attacks missed", fs, BONE, "bold"))
    b.append(text(lx, mid - (26 if narrow else 32), "all scored 0" if narrow else "all scored 0: nothing was seen", fs))
    b.append(text(X(100) - 2 if narrow else x70 + 10, y1 - 14, ("0 legitimate" if narrow else "no legitimate payment here"), fs, BONE, "bold", "end" if narrow else "start"))
    y = y1 + (26 if narrow else 30)
    for v in (0, D["review"], D["block"], 100):
        b.append(text(X(v), y, str(v), fs - 1, anchor={0: "start", 100: "end"}.get(v, "middle")))
    ky = y + (28 if narrow else 34)
    x = m
    for fill, s in ((1, f"{len(att)} attacks"), (0, f"{len(leg)} legitimate payments")):
        b.append(circle(x + r, ky - 5, r if fill else r - 1, BONE if fill else INK, "" if fill else f'stroke="{BONE}" stroke-width="2"'))
        b.append(text(x + 2 * r + 7, ky, s, fs))
        x += 2 * r + 7 + width(s, fs) + 24
    if not narrow:
        b.append(text(W - m, ky, "risk score, sealed test set", fs, anchor="end"))
    css.append(".k{animation:k .3s backwards}@keyframes k{from{opacity:0}}")
    return svg(W, ky + 20, "Tunance: every case in the sealed test set",
               f"Risk scores of {len(att)} attacks and {len(leg)} legitimate payments, with thresholds at 35 and 70. Attacks: "
               f"{cnt(att, 'BLOCK')} blocked, {cnt(att, 'REVIEW')} sent to a human, {miss} missed with a score of 0. Legitimate: "
               f"{cnt(leg, 'ALLOW')} allowed, {asked} sent to a human, none blocked.",
               "".join(b), "".join(css), hatch("stop", ACT, 6, 1, 45, .32) + hatch("ask", HOLD, 9, 1, -45, .28))


def pyronet(narrow=False):
    D = LOAD("pyronet")
    W = 400 if narrow else 840
    m = 20 if narrow else 36
    fs = 14 if narrow else 16
    left, right = m + (38 if narrow else 48), W - m
    top, bot = 50, (220 if narrow else 278)
    t0, t1 = -60, 600
    X = lambda t: left + (right - left) * (t - t0) / (t1 - t0)
    Y = lambda p: bot - (bot - top) * p
    thr = D["threshold"]
    b = [line(left, bot, right, bot, MUTED, 1), line(left, Y(thr), right, Y(thr), HOLD, 1.6, 'stroke-dasharray="6 5"'),
         line(X(0), top, X(0), bot, FAINT, 1)]
    runs = D["runs"]
    fire = next(r for r in runs["smoulder"] if r[2] == 3)
    peak = max(r[1] for r in runs["lighter"])
    pk = next(r for r in runs["lighter"] if r[1] == peak and r[0] > 400)   # the peak recurs; label a clear one
    b += [poly([(X(r[0]), Y(r[1])) for r in runs["lighter"]], MUTED, 1.1),
          poly([(X(r[0]), Y(r[1])) for r in runs["smoulder"]], BONE, 1.5 if narrow else 2),
          line(X(fire[0]), Y(fire[1]), X(fire[0]), bot, ACT, 1.4, 'stroke-dasharray="2 3"')]
    rows_y = bot + (50 if narrow else 54)
    rh = 13 if narrow else 14
    y = rows_y
    bars, labels = [], []
    for key, name in (("lighter", "Lighter"), ("smoulder", "Smouldering litter")):
        labels.append(text(m, y, name, fs, BONE, "bold"))
        if key == "lighter":
            labels.append(text(right, y, "held as suspected", fs, HOLD, "bold", "end"))
        else:
            labels.append(text(right, y, f"fire called {fire[0]} s in", fs, ACT, "bold", "end"))
        y += 8
        for ch, cue in (("G", "gas"), ("O", "CO"), ("H", "heat")):
            labels.append(text(m, y + rh - 3, cue, fs - 1))
            bars.append(rect(left, y, right - left, rh - 4, FAINT, 'opacity=".45"'))
            start = None
            for r in runs[key] + [[t1 + 2, 0, 0, ""]]:
                if ch in r[3] and start is None:
                    start = r[0]
                elif ch not in r[3] and start is not None:
                    bars.append(rect(X(start), y, X(min(r[0], t1)) - X(start), rh - 4, HOLD if key == "lighter" else ACT if start <= fire[0] else BONE))
                    start = None
            y += rh + 3
        y += 26 if narrow else 28
    end = y - 26
    T = 13
    # A ground-coloured shutter slides off the recording. Labels sit above it.
    shutter = rect(left - 1, top - 14, right - left + 14, end - top + 10, INK, 'class="sh" opacity="0"')
    css = (f".sh{{animation:sh {T}s linear infinite}}@keyframes sh{{0%{{opacity:1;transform:translateX(0)}}75%{{opacity:1;transform:translateX({n(right - left + 14)}px)}}"
           f"75.1%,100%{{opacity:0;transform:translateX({n(right - left + 14)}px)}}}}")
    b = [f'<g clip-path="url(#pc)">{"".join(b + bars)}{shutter}</g>'] + labels
    b.append(tag(left + 6, Y(thr) - 7, f"alarm at {thr:g}" if narrow else f"gas model's own alarm, {thr:g}", fs, HOLD, "sans"))
    fx, fy = X(fire[0]), Y(fire[1])
    at = (fire[0] - t0) / (t1 - t0) * 75
    css += _loop("fm", at, T) + _loop("lm", (pk[0] - t0) / (t1 - t0) * 75, T)
    b.append(f'<g class="fm">{circle(fx, fy, 6.5, ACT, f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}2{chr(34)}")}'
             f'{tag(fx + 13, fy + (30 if narrow else 34), f"{fire[1]:.2f}, fire", fs + 1, ACT)}</g>')
    lx, ly = X(pk[0]), Y(peak)
    b.append(f'<g class="lm">{circle(lx, ly, 5, HOLD, f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}2{chr(34)}")}'
             f'{tag(lx, ly - 10, f"{peak:.2f}, held", fs + 1, HOLD, anchor="middle")}</g>')
    b += [text(left - 8, Y(1) + 5, "1", fs - 1, anchor="end"), text(left - 8, bot + 4, "0", fs - 1, anchor="end"),
          text(m, 28, "P(fire) from gas alone", fs), text(X(0), bot + 20, "0", fs - 1, anchor="middle"),
          text(X(300), bot + 20, "5 min", fs - 1, anchor="middle"), text(right, bot + 20, "10 min", fs - 1, anchor="end")]
    return svg(W, end + 14, "PyroNet: a lighter and a smouldering fire, simulated",
               f"Probability of fire from gas alone over ten minutes. The lighter peaks at {peak:.2f} and is held as suspected because only "
               f"the gas cue is active. Smouldering litter is called a fire after {fire[0]} seconds at {fire[1]:.2f}, because the "
               "carbon monoxide cue agrees with the gas cue.", "".join(b), css,
               f'<clipPath id="pc">{rect(left - 1, 0, right - left + 2, end + 14, "#fff")}</clipPath>')


# Each edge was checked in the repository's code. See README, "What it is made of".
PROJECTS = ["LivingMap", "Tunance", "PyroNet", "Offlinex", "Derja bot", "CGI ENIT"]
METHODS = {"Evidence fusion": "Tunance PyroNet", "Error-detecting codes": "LivingMap Tunance PyroNet",
           "Outlier and drift tests": "Tunance PyroNet", "Shortest paths": "LivingMap", "Ageing information": "LivingMap",
           "Boosted trees": "PyroNet Offlinex", "Thompson sampling": "Offlinex", "Constrained LLMs": "Tunance Derja_bot",
           "Optimistic updates": "CGI_ENIT"}
TOOLS = {"Python": "LivingMap Tunance PyroNet Offlinex", "C / C++": "LivingMap PyroNet", "ROS 2": "LivingMap",
         "NumPy": "Tunance PyroNet Offlinex", "scikit-learn": "Tunance PyroNet Offlinex", "PyTorch": "Offlinex",
         "FastAPI": "LivingMap Tunance Offlinex", "React": "Tunance Offlinex CGI_ENIT", "Node.js": "Derja_bot"}


def _best_side(adj, m):
    """Order of one side that minimises crossings against a fixed middle: exact subset DP."""
    k = len(adj)
    c = [[sum(1 for a in adj[i] for b in adj[j] if a > b) for j in range(k)] for i in range(k)]   # cost of i above j
    best = [(0, ())] + [None] * ((1 << k) - 1)
    for s in range(1, 1 << k):
        opt = None
        for j in range(k):
            if s >> j & 1:
                prev = best[s ^ (1 << j)]
                v = prev[0] + sum(c[i][j] for i in prev[1])
                if opt is None or v < opt[0]:
                    opt = (v, prev[1] + (j,))
        best[s] = opt
    return best[-1]


def order_graph():
    sides = [{k: [p.replace("_", " ") for p in v.split()] for k, v in S.items()} for S in (METHODS, TOOLS)]
    best = None
    for perm in permutations(PROJECTS):
        if perm > perm[::-1]:
            continue
        pos = {p: i for i, p in enumerate(perm)}
        res = [_best_side([sorted(pos[p] for p in ps) for ps in S.values()], 6) for S in sides]
        tot = res[0][0] + res[1][0]
        if best is None or tot < best[0]:
            best = (tot, perm, [[list(S)[i] for i in r[1]] for S, r in zip(sides, res)])
    return best, sides


def methods(narrow=False, _cache={}):
    if not _cache:
        _cache["v"] = order_graph()
    (cross, mids, (L, R)), sides = _cache["v"]
    W = 400 if narrow else 840
    m = 14 if narrow else 36
    fs = 14 if narrow else 17
    top, gap = 56, (37 if narrow else 36)
    H = top + 8 * gap + 58
    lx = m + max(width(s, fs) for s in L) + 9
    rx = W - m - max(width(s, fs) for s in R) - 9
    cx = (lx + rx) / 2 + (0 if narrow else 10)
    YS = lambda i: top + i * gap
    YM = lambda i: top + (i + .25) * 8 * gap / 5.5
    half = max(width(p, fs, "bold") for p in mids) / 2 + (6 if narrow else 14)
    b = [text(m, 26, "method", fs - 1), text(cx, 26, "project", fs - 1, anchor="middle"), text(W - m, 26, "tool", fs - 1, anchor="end")]
    feat = {"LivingMap", "Tunance", "PyroNet"}
    for side, names, x, inner in ((0, L, lx, cx - half), (1, R, rx, cx + half)):
        for i, s in enumerate(names):
            for p in sides[side][s]:
                y0, y1 = YS(i), YM(mids.index(p))
                h = (inner - x) * .5
                b.append(f'<path d="M{n(x)} {n(y0)}C{n(x + h)} {n(y0)} {n(inner - h)} {n(y1)} {n(inner)} {n(y1)}" fill="none" '
                         f'stroke="{HOLD if side == 0 else MUTED}" stroke-width="{1.5 if p in feat else 1.1}" opacity="{.85 if p in feat else .5}"/>')
            b.append(circle(x, YS(i), 3, HOLD if side == 0 else MUTED))
            b.append(text(m if side == 0 else W - m, YS(i) + fs * .33, s, fs, BONE, anchor="start" if side == 0 else "end"))
    for i, p in enumerate(mids):
        b.append(text(cx, YM(i) + fs * .33, p, fs, BONE, "bold", "middle"))
    alpha = _crossings(sides, sorted(mids), [sorted(L), sorted(R)])
    s1 = f"Ordered for the fewest crossings: {cross}, against {alpha} alphabetically."
    b.append(text(m, H - 16, s1, fs - 1))
    return svg(W, H, "Methods, projects and tools",
               "; ".join(f"{p} uses " + ", ".join([s for S in sides for s, ps in S.items() if p in ps]) for p in mids) + ". " + s1, "".join(b))


def _crossings(sides, mids, orders):
    tot = 0
    for S, o in zip(sides, orders):
        E = [(i, mids.index(p)) for i, s in enumerate(o) for p in S[s]]
        tot += sum((a[0] - c[0]) * (a[1] - c[1]) < 0 for k, a in enumerate(E) for c in E[k + 1:])
    return tot
