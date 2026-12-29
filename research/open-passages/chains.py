"""Compare the committed grammatical readings, then take each first legal successor."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from actions import limit
from strips import panels, source_map, tag, write

HERE = Path(__file__).resolve().parent
D = HERE / "data"


def read(folder, name):
    return list(csv.DictReader((folder / (name + ".csv")).open()))


def close(raw, data, priv):
    sites = read(data, "action-sites")

    def byid(name):
        rows = read(D, name)
        d = {r["id"]: r for r in rows}
        assert len(d) == len(rows) == len(sites) and set(d) == {r["id"] for r in sites}
        return d

    a = byid("action-project")
    b = byid("action-opus")
    allsites = defaultdict(list)
    numbers = defaultdict(Counter)
    for s in sites:
        k = s["id"]
        p = s["work"]
        x = a[k]
        y = b[k]
        c = numbers[p]
        c["sites"] += 1
        c["first"] += x["decision"] != "X"
        c["second"] += y["decision"] != "X"
        if x["decision"] == "X" or y["decision"] != x["decision"] or x["tense"] != y["tense"]:
            continue
        c["role"] += 1
        if x["root"] != y["root"] and {x["root"], y["root"]} != {"جيء", "جيا"}:
            continue
        allsites[p].append(
            (int(s["paragraph"]), int(s["word"]), x["decision"], x["tense"], x["root"], k)
        )
    src = source_map(raw, set(allsites))
    results = []
    paths = []
    openings = []
    after = []
    separate = []
    for p, vs in sorted(allsites.items()):
        c = numbers[p]
        choices = defaultdict(list)
        chosen = []
        for q in sorted(vs):
            choices[q[0]].append(tuple(map(int, q[2])))
            if chosen and (q[0] <= chosen[-1][0] or q[2][0] != chosen[-1][2][1]):
                continue
            chosen.append(q)
        bound = limit([choices[k] for k in sorted(choices)])
        assert len(chosen) <= bound
        forms = src[p][2]
        for i, q in enumerate(chosen, 1):
            paths.append([p, i, *q])
        replacements = []
        if len(chosen) >= 12:
            seq = chosen[:12]
            for q in seq:
                opts = [
                    u
                    for u in vs
                    if u not in seq and u not in replacements and q[2:4] == u[2:4] and u[4] != q[4]
                ]
                if opts:
                    replacements.append(min(opts, key=lambda u: (abs(u[1] - q[1]), u[1])))
            true = [t[1] - 1 for t in seq]
            variants = {"linked": true, "prose": list(range(true[0], true[0] + 12))}
            if len(replacements) == 12:
                variants["matched"] = [t[1] - 1 for t in replacements]
            for kind, ix in variants.items():
                for size, deck in ((8, openings), (12, after)):
                    z = ix[:size]
                    deck.append((p, kind, p, z, [forms[k] for k in z]))
                    if kind == "linked":
                        r = sorted(z, key=lambda u: tag(f"verb-shuffle/{p}/{size}/{u}"))
                        deck.append((p, "words", p, r, [forms[k] for k in r]))
        results.append(
            [
                p,
                c["sites"],
                c["first"],
                c["second"],
                c["role"],
                len(vs),
                bound,
                len(chosen),
                len(replacements),
            ]
        )
        separate.append([p, " ".join(forms[u[1] - 1] for u in chosen)])
    write(
        data,
        "action-lengths",
        "work checked project opus same_role_tense agreement upper_bound greedy replacements",
        results,
    )
    write(data, "action-paths", "work step paragraph word roles tense root id", paths)
    write(priv, "sequences", "work selected", separate)
    if openings:
        n = max(Counter(r[0] for r in openings).values())
        panels(openings, "actions", n, priv, data)
        panels(after, "after", n, priv, data)
    print(results)


if __name__ == "__main__":
    close(*map(Path, sys.argv[1:]))
