"""The chart, from data/chart.json. One drawing for a wide page (764 units) and one for a phone (343), in the kit's colours."""
from kit.figures.canvas import Canvas, text_width
import words as W
SHORT = ("short4096", "fsize", "fullDisk"); BROKEN = ("cut", "empty")


def square(c, x, y, s, group):
    if group == "A": c.rect(x, y, s, s, "alert")
    elif group == "B": c.rect(x + .6, y + .6, s - 1.2, s - 1.2, "surface", stroke="alert", width=1.2); c.path(f"M{x + s:.2f} {y:.2f}V{y + s:.2f}H{x:.2f}Z", fill="alert")
    elif group == "C": c.rect(x + .6, y + .6, s - 1.2, s - 1.2, "surface", stroke="trace", width=1.2)
    else: c.rect(x, y, s, s, "trace")


def bar(c, x, y, w, h, after):
    """the file afterwards: the good old one full and quiet, the damaged one as far as it goes"""
    if after == "old": c.rect(x, y, w, h, "trace"); return
    c.rect(x + .5, y + .5, w - 1, h - 1, "surface", stroke="alert", width=1)
    if after == "cut": c.rect(x, y, w * .51, h, "alert")


def says(cell):
    how = "“saved”" if cell["said"] == "success" else "error"
    return f'{ {"old": "kept", "cut": "cut", "empty": "empty"}[cell["after"]] }, {how}' + (f' ({cell["way"]})' if cell["way"] in ("sync", "async") else "")


COUNTED = (("damaged, success", "cut", "damaged, “saved”"), ("damaged, error", "cut", "damaged, error"), ("kept, success", "old", "kept, “saved”"), ("kept, error", "old", "kept, error"))
def lines_of(D, g, cond): return [(D["conditions"][g][cond][k], a, t) for k, a, t in COUNTED if k in D["conditions"][g][cond]]


def tiles(c, D, y, wide):
    N = D["numbers"]; x0 = 262 if wide else 0; per = 43 if wide else 22; gap = 2.6 if wide else 3; s = (c.w - x0 - gap * (per - 1)) / per; big = 20 if wide else 19
    for g in "ABCD":
        hot = g in "AB"
        if wide:
            w = c.text(26, y + 15, str(N[g]), big, 600, "alert" if hot else "ink", anchor="end"); c.text(34, y + 9.5, W.GROUPS[g][0], "small", 600); c.text(34, y + 22, W.GROUPS[g][1], "small", color="muted"); top = y + (24 - s) / 2 - .5
            for i in range(N[g]): square(c, x0 + i * (s + gap), top, s, g)
            y += 27.4
        else:
            w = c.text(0, y + 15, str(N[g]), big, 600, "alert" if hot else "ink"); c.text(w + 7, y + 14.6, W.GROUPS[g][0], 13, 600); c.text(0, y + 30, W.GROUPS[g][1], 12, color="muted"); y += 37
            for i in range(N[g]): square(c, i % per * (s + gap), y + i // per * (s + gap), s, g)
            y += (N[g] - 1) // per * (s + gap) + s + 14
    return y


def how(c, y, wide):
    """what happens, in three steps, each a file"""
    z = 10.5 if wide else 12; c.line(0, y, c.w, y, "ink", 1.3); c.text(0, y + 17, W.HOW, 11.5 if wide else 13, 600); y += 26; w = 236 if wide else c.w; h = 9
    for i, (one, two) in enumerate(W.STEPS):
        x = i * 264 if wide else 0
        if i == 0: c.rect(x + .5, y + .5, w - 1, h - 1, "surface", stroke="ink", width=1); c.rect(x, y, w * .512, h, "ink")
        elif i == 1: c.rect(x, y, w * .512, h, "ink")
        else: c.rect(x + .5, y + .5, w - 1, h - 1, "surface", stroke="alert", width=1); c.rect(x, y, w * .512, h, "alert")
        c.text(x, y + h + z + 4, one, z, 600); c.text(x, y + h + 2 * z + 7.5, two, z, color="muted")
        if not wide: y += h + 2 * z + 22
    return y + h + 2 * z + 29 if wide else y + 4


def draw(D, wide, mode="web"):
    c = Canvas(764 if wide else 343, mode); N = D["numbers"]; z = 10.5 if wide else 12; label = 11.5 if wide else 13
    y = tiles(c, D, 0, wide); y = how(c, y + (4 if wide else 2), wide); X = (222, 408, 594)
    if wide:
        for x, k in zip(X, SHORT): c.text(x, y, W.CONDITIONS[k][0], z, 600); c.text(x, y + 13, W.CONDITIONS[k][1], z, color="muted")
        c.text(0, y + 13, "Function, version", z, color="muted"); y += 21
    def cells(x, y, items, k):
        for i, (n, after, t) in enumerate(items):
            v = y + i * 14.2; q = 0
            bar(c, x, v - 7.2, 26, 7, after)
            if n: q = c.text(x + 33, v, str(n), z, 600, "alert" if after != "old" else "ink") + 4
            c.text(x + 33 + q, v, t, z, 600 if after != "old" else 400, "alert" if after != "old" and "saved" in t else "ink")
    def row(name, version, get, first):
        nonlocal y
        c.line(0, y, c.w, y, "line", .8); items = {k: get(k) for k in SHORT}
        if wide:
            w = c.text(0, y + 12.6, name, z, 600, "ink" if version else "muted")
            if version: c.text(w + 5, y + 12.6, version, z, color="muted"); assert w + 5 + text_width(version, z) < X[0] - 6, name
            for x, k in zip(X, SHORT): cells(x, y + 12.6, items[k], k)
            y += 3.6 + 14.2 * max(map(len, items.values()))
        else:
            w = c.text(0, y + 17, name, label, 600, "ink" if version else "muted")
            if version:
                if w + 6 + text_width(version, z) > c.w: y += 15; w = -6
                c.text(w + 6, y + 17, version, z, color="muted")
            y += 34
            for k in SHORT: c.text(0, y, W.CONDITIONS[k][0], z, color="muted"); cells(118, y, items[k], k); y += 16 * len(items[k]) + (0 if len(items[k]) == 1 else -1)
            y -= 5
    for g in "ABC":
        c.line(0, y, c.w, y, "ink", 1.3); w = c.text(0, y + 17, str(N[g]), 15 if wide else 18, 600, "alert" if g != "C" else "ink"); c.text(w + 7, y + 16.6, W.GROUPS[g][0], label, 600); y += 24
        for i, f in enumerate(f for f in D["functions"] if f["group"] == g): row(f["name"] + (" " + W.WAY[f["name"]] if f["name"] in W.WAY else ""), f["version"], lambda k: [("", f["cells"][k]["after"], says(f["cells"][k]))], i == 0)
        n = N["held_by"].get(g, 0)
        if n: row(f"{n} more, not named yet" if n < N[g] else "not named yet", "", lambda k: lines_of(D, g, k), False)
        y += 4
    c.line(0, y, c.w, y, "ink", 1.3); w = c.text(0, y + 17, str(N["D"]), 15 if wide else 18, 600); c.text(w + 7, y + 16.6, W.GROUPS["D"][0] + (", in all three conditions" if wide else ""), label, 600); y += 34 if wide else 40
    for l in D["languages"]:
        names = [f["name"] for f in D["functions"] if f["group"] == "D" and f["language"] == l["name"]]; more = l["D"] - len(names); more = f"{more} not named yet" if more else ""
        lead = 14 if wide else 17; x0 = 172 if wide else 0; c.text(0, y, l["name"], z, 600); y += 0 if wide else lead; t = ""; parts = [n + ("," if i < len(names) - 1 or more else "") for i, n in enumerate(names)]
        for p in parts:                                   # each line is one text, so that its spaces are all the same
            if t and x0 + text_width(f"{t} {p}", z) > c.w: c.text(x0, y, t, z); y += lead; t = ""
            t = f"{t} {p}".strip()
        if more and x0 + text_width(f"{t}  {more}", z) > c.w: c.text(x0, y, t, z); y += lead; c.text(x0, y, more, z, color="muted")
        else:
            w = c.text(x0, y, t, z)
            if more: c.text(x0 + w + 3, y, more, z, color="muted")
        y += lead + (2 if wide else 8)
    y -= 8 if wide else 12; c.line(0, y, c.w, y, "ink", 1.3); c.h = y + 2
    bad = c.problems(); assert not bad, bad
    return c


def legend(mode="web"):
    out = []
    for after, t in W.KEYS: q = Canvas(26, mode); q.h = 12; bar(q, 0, 2.5, 26, 7, after); out.append((q, t))
    return out
