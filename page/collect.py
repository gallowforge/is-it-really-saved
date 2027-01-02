#!/usr/bin/env python3
"""collect.py   from data/named.tsv (the runs of the functions with a name here) and data/not-named.json (the others, only as counts) to data/chart.json, every name and count on the page, except the 10 separate faults (typed in page/words.py)."""
import csv, json
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent; SHORT = ("short4096", "fsize", "fullDisk"); BROKEN = ("cut", "empty", "nul", "mixed")
O = json.loads((R / "data/not-named.json").read_text()); lines = list(csv.DictReader(open(R / "data/named.tsv"), delimiter="\t", quoting=csv.QUOTE_NONE)); F = {}
for l in lines:
    f = F.setdefault(l["function"], {"name": l["function"], "version": l["version"], "language": l["language"], "reported": l["reported"], "runs": []})
    f["runs"].append({"way": l["way"], "tests": int(l["tests"]), "condition": l["condition"], "after": l["file_after"], "said": l["said"], "n": int(l["runs"])})
def group(runs):
    s = {(r["said"] == "success", r["after"] in BROKEN) for r in runs if r["condition"] in SHORT}
    return "A" if (True, True) in s else "B" if (False, True) in s else "C" if (True, False) in s else "D"
worst = lambda r: (r["after"] in BROKEN and r["said"] == "success", r["after"] in BROKEN, r["said"] == "success", r["said"] == "error")
for f in F.values():
    f["group"] = group(f["runs"]); assert all(group([r for r in f["runs"] if r["tests"] == t]) == f["group"] for t in (1, 2)), f["name"]
    assert all((r["after"], r["said"]) == ("new", "success") for r in f["runs"] if r["condition"] == "room"), f["name"]
    f["cells"] = {}
    for c in SHORT:
        g = [r for r in f["runs"] if r["condition"] == c]; w = max(g, key=worst); mixed = {(r["after"], r["said"]) for r in g} != {(w["after"], w["said"])}
        f["cells"][c] = {"after": w["after"], "said": w["said"], "way": w["way"] if mixed else ""}
P = sorted(F.values(), key=lambda f: ("ABCD".index(f["group"]), f["name"].lower())); named = Counter(f["group"] for f in P); total = {g: named[g] + O["functions"].get(g, 0) for g in "ABCD"}
languages = [{"name": l, "named": sum(f["language"] == l for f in P), **{g: sum(f["language"] == l and f["group"] == g for f in P) + O["languages"][l].get(g, 0) for g in "ABCD"}} for l in O["languages"]]
for l in languages: l["n"] = sum(l[g] for g in "ABCD")
assert all(sum(l[g] for l in languages) == total[g] for g in "ABCD") and all(sum(O["conditions"][g][c].values()) == O["functions"].get(g, 0) for g in "ABCD" for c in SHORT)
a = O["all"]; hit, of = (sum(x[i] for x in a["success_over_damage"]) for i in (0, 1))
N = {"n": sum(total.values()), **total, "named": len(P), "held": sum(O["functions"].values()), "held_by": O["functions"], "runs": sum(a["runs"]), "every": hit, "of": of,
     **{k: a[k] for k in ("kills", "damaged_by_kill", "kills_A", "damaged_by_kill_A", "needs_a_larger_write", "damaged_with_nothing_free", "tested_once", "tested_once_kept", "recipes_kept", "recipes")}}
(R / "data/chart.json").write_text(json.dumps({"numbers": N, "languages": languages, "conditions": O["conditions"], "functions": P}, indent=1) + "\n"); print(json.dumps(N))
