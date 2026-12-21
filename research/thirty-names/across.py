"""Sensitivity to paragraph boundaries and letter order. No resetting inside a work."""

from collections import Counter, defaultdict
import sys
from pathlib import Path
from initials import ORDERS, H, BY, MARKS, HERE
from initials import full, short, seqcode, runindex, bare, c
from roster import corpus
from openings import save


def add_la(o):
    return o[:-1] + ("لا",) + o[-1:]


SWAP = H[:-3] + ("ه", "و", "ي")
EXTRA = {
    "hija29": add_la(H),
    "swap28": SWAP,
    "swap29": add_la(SWAP),
    "swap30": SWAP[:-1] + ("لا", "ا", "ي"),
}
CHECK = {**ORDERS, **EXTRA, **{k + "_back": v[::-1] for k, v in EXTRA.items()}}
SEEDS = runindex(CHECK)
KINDS = ("by", "by_ya", "ya")


def calls(w):
    marks = {k: [] for k in KINDS}
    for i, t in enumerate(w[:-1]):
        if t in MARKS:
            marks["ya"].append(i + 1)
        if t in BY:
            if w[i + 1] in MARKS:
                if i + 2 < len(w):
                    marks["by_ya"].append(i + 2)
                    marks["by"].append(i + 2)
            else:
                marks["by"].append(i + 1)
    return marks


def loc(pt):
    return ".".join(map(str, pt))


def best_run(text, items, orders):
    # Longest common contiguous subsequence, with the same lam-alif rule.
    best = 0
    for i, x in enumerate(text):
        for o in orders:
            j = o.index(x) if x in o else len(o)
            for u in (
                j,
                *(
                    [
                        i0
                        for i0, q in enumerate(o)
                        if (q == x and i0 != j) or (q == "لا" and x == "ل")
                    ]
                    if x in "ال"
                    else []
                ),
            ):
                if u == len(o):
                    continue
                h = 0
                while (
                    i + h < len(items)
                    and u + h < len(o)
                    and items[i + h].startswith(o[u + h])
                ):
                    h += 1
                best = max(best, h)
    return best


def main(base, school, out):
    sums = defaultdict(Counter)
    words = defaultdict(Counter)
    results = []
    pairs = []
    maxima = {}
    for pin, w, at in corpus(base, school):
        panel = pin[:2]
        marks = calls(w)
        for kind, ix in marks.items():
            v = sums[(panel, kind)]
            v["works"] += 1
            v["with_calls"] += bool(ix)
            v["calls"] += len(ix)
            for n in (8, 28, 29, 30):
                if len(ix) >= n:
                    v["eligible" + str(n)] += 1
                    v["count" + str(n)] += len(ix) - n + 1
            if not ix:
                continue
            v["longest_list"] = max(v["longest_list"], len(ix))
            orig = [w[j] for j in ix]
            forms = [bare(t) for t in orig]
            if kind == "ya" and panel in ("BB", "BH"):
                words[panel].update(t for t in forms if t.startswith(("ب", "ر")))
                for i, t in enumerate(forms):
                    if t != "بر":
                        continue
                    later = [j for j in range(i + 1, len(forms)) if forms[j] == "رب"]
                    for j in later:
                        pairs.append(
                            dict(
                                pin=pin,
                                a=loc(at[ix[i]]),
                                b=loc(at[ix[j]]),
                                gap=j - i,
                                same_p=int(at[ix[i]][0] == at[ix[j]][0]),
                                width=ix[j] - ix[i] + 1,
                            )
                        )
            if len(ix) < 8:
                continue
            for mode, items in [("written", orig), ("strip", forms)]:
                text = seqcode(items)

                def record(which, label, i, j, h, errors=""):
                    results.append(
                        dict(
                            pin=pin,
                            kind=kind,
                            policy=mode,
                            test=which,
                            order=label,
                            first=i + 1,
                            letter=j + 1,
                            n=h,
                            start=loc(at[ix[i]]),
                            end=loc(at[ix[i + h - 1]]),
                            list_size=len(items),
                            errors=errors,
                            readings=" ".join(orig[i : i + h]),
                        )
                    )

                if panel in ("BB", "BH"):
                    for policy, options in (("planned", ORDERS), ("extended", CHECK)):
                        best = best_run(text, items, list(options.values()))
                        key = (panel, kind, mode, policy)
                        if best > maxima.get(key, (0, None))[0]:
                            maxima[key] = (best, pin)
                for label, o in CHECK.items():
                    if len(o) > len(items):
                        continue
                    for start, errors in full(items, text, o):
                        record(
                            "whole", label, start, 0, len(o), " ".join(map(str, errors))
                        )
                for start, label, j, h in short(items, text, SEEDS, CHECK):
                    record("run", label, start, j, h)
    fields = "works with_calls calls longest_list eligible8 eligible28 eligible29 eligible30 count8 count28 count29 count30".split()
    totals = [
        dict(panel=a, kind=b, **{k: v[k] for k in fields})
        for (a, b), v in sorted(sums.items())
    ]
    positions = [
        dict(panel=a, kind=b, policy=m, orders=z, best=v[0], example=v[1])
        for (a, b, m, z), v in sorted(maxima.items())
    ]
    alternatives = [
        dict(panel=p, initial=t[0], word=t, n=v)
        for p, d in sorted(words.items())
        for t, v in sorted(d.items(), key=lambda x: (x[0][0], -x[1], x[0]))
    ]
    for name, data in (
        ("across", results),
        ("across-counts", totals),
        ("longest", positions),
        ("across-choices", alternatives),
        ("pairs", pairs),
    ):
        c.write(out / (name + ".csv"), data)
    save(out / "orders.json", {k: " ".join(v) for k, v in CHECK.items()})
    return results, totals, positions, pairs


if __name__ == "__main__":
    print([len(a) for a in main(*map(Path, sys.argv[1:]), HERE)])
