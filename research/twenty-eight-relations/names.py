"""Compare both orders of the 28 mediators. Positions use the points-and-direction corpus."""

from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import csv
import gzip
import io
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "points-and-direction"))
from voice import all_works  # noqa: E402
from school import samples  # noqa: E402
from forecast import brl  # noqa: E402
from directions import cue  # noqa: E402

# Read from the SA002 mediator side. Slot 28 is an endpoint, lacking a direct
# recipient in the ascending stretch. Read the entire two-word forms for 9 and 28.
TITLES = (
    "البديع الباعث الباطن الاخر الظاهر الحكيم المحيط الشكور غني_الدهر المقتدر "
    "الرب العليم القاهر النور المصور المحصي المبين القابض الحي المحيي المميت "
    "العزيز الرزاق المذل القوي اللطيف الجامع رفيع_الدرجات"
).split()
assert len(set(TITLES)) == len(TITLES) == 28
ALT = ("المحيي", "المحي", "الحق")
HEAD = {
    p + name.split("_")[0]: (20 if name in ALT else i + 1, name)
    for i, name in enumerate(TITLES + list(ALT[1:]))
    for p in ("", "و", "ف")
}
ELEMENTS = {18, 19, 20, 21}


def panel(x):
    return "Q" if x.key.startswith("Q.") else x.key[:2] if x.key[0].isupper() else "BRL"


def inputs(args):
    collection, extra, simple, early, school, official = map(Path, args)
    return chain(all_works(collection, extra, simple, early), samples(school), brl(official))


def write(name, fields, rows):
    dest = HERE / name
    handle = (
        io.StringIO(newline="")
        if name.endswith(".gz")
        else dest.open("w", encoding="utf-8", newline="")
    )
    with handle as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(sorted(rows))
        if name.endswith(".gz"):
            with (
                dest.open("wb") as output,
                gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as gz,
            ):
                gz.write(f.getvalue().encode("utf8"))


def dump(name, obj):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def names(words):
    for i, word in enumerate(words):
        if word not in HEAD:
            continue
        k, key = HEAD[word]
        if "_" in key and words[i + 1 : i + 2] != [key.split("_")[1]]:
            continue
        yield i, k, key


def arcs(z):
    """Each maximal run. Adjacent runs with opposite signs share their pivot."""
    i = 0
    while i + 2 < len(z):
        diff = z[i + 1][1] - z[i][1]
        if abs(diff) != 1 or z[i + 1][0] - z[i][0] > 20:
            i += 1
            continue
        j = i + 1
        while j + 1 < len(z) and z[j + 1][1] - z[j][1] == diff and z[j + 1][0] - z[j][0] <= 20:
            j += 1
        if j - i >= 2:
            yield i, j, diff
        i = j


def gaps(z):
    """All four-rank orderings allowing intervening members of other ranks.
    Require four successive mentions within this band itself. Gaps <=20.
    Iterate each source list in O(4*n) using one bin per starting rank.
    """
    bins = defaultdict(list)
    for j, (p, k, word) in enumerate(z):
        for low in range(max(1, k - 3), min(25, k) + 1):
            q = bins[low]
            q.append(j)
            if len(q) > 4:
                q.pop(0)
            if len(q) != 4 or max(z[b][0] - z[a][0] for a, b in zip(q, q[1:])) > 20:
                continue
            if len({z[m][1] for m in q}) == 4:
                yield low, tuple(q)


def indicators(x, p):
    terms = []
    for i in range(max(0, p - 150), p):
        mark = cue(x.w[i])
        if mark:
            terms.append((i, mark))
    return (
        " ".join(x.loc(i) + ":" + m for i, m in terms),
        "".join(m for i, m in terms if "D" in m or "A" in m),
    )


def seq(z):
    return " ".join(str(k) for p, k, label in z)


def printed(x, z):
    return " ".join(x.w[p] + ("_" + x.w[p + 1] if "_" in key else "") for p, k, key in z)


def locs(x, z):
    return x.refs([p for p, k, label in z])


def flank(x, z, i, d):
    if 0 <= i + d < len(z) and abs(z[i][0] - z[i + d][0]) <= 20:
        return x.loc(z[i + d][0]) + ":" + str(z[i + d][1])
    return ""


def score(x, alt, z, out, tot):
    a = panel(x)
    tot[a]["name_occurrences"] += len(z)
    for i, j, d in arcs(z):
        block = z[i : j + 1]
        group = "D" if d == 1 else "A"
        out["runs"].append(
            [
                x.key,
                alt,
                len(block),
                group,
                seq(block),
                locs(x, block),
                printed(x, block),
                *indicators(x, block[0][0]),
            ]
        )
        tot[a]["maximal_" + str(len(block)) + "_" + group] += 1
    prev = {}
    for low, ids in gaps(z):
        first, last = ids[0], ids[-1]
        block = [z[k] for k in ids]
        skip = last - first - 3
        order = "".join(str(k - low + 1) for p, k, name in block)
        code = "1234" if order == "1234" else "4321" if order == "4321" else "other"
        tot[a]["allow_extra_" + code] += 1
        if not skip:
            tot[a]["consecutive_" + code] += 1
        p = block[0][0]
        expect = low + (4 if code == "1234" else -1) if code != "other" else 0
        pred = expect if 1 <= expect <= 28 else 0
        next_word = flank(x, z, last, 1)
        outcome = "n/a" if not pred else "hit" if next_word.endswith(":" + str(pred)) else "miss"
        prevkey = (low, bool(skip))
        old = prev.get(prevkey)
        lastorder = old[1] if old and 0 < p - old[0] <= 150 else ""
        prev[prevkey] = (block[3][0], order)
        out["quartets"].append(
            [
                x.key,
                alt,
                low,
                order,
                skip,
                locs(x, block),
                printed(x, block),
                flank(x, z, first, -1),
                next_word,
                pred,
                outcome,
                lastorder,
                *indicators(x, p),
            ]
        )


def main(args):
    out = defaultdict(list)
    count = defaultdict(Counter)
    totals = {a: defaultdict(Counter) for a in ALT}
    for x in inputs(args):
        a = panel(x)
        count[a]["records"] += 1
        count[a]["tokens"] += len(x.w)
        z = list(names(x.w))
        for alt in ALT:
            arr = [t for t in z if t[1] != 20 or t[2] == alt]
            score(x, alt, arr, out, totals[alt])
        if x.key == "BH00058":
            out["gate"] += [[x.loc(p), k, w] for p, k, w in z if 51 <= x.at[p][0] <= 53]
    write(
        "runs.csv", "source water length direction ranks positions words flags movement", out["runs"]
    )
    write(
        "quartets.csv",
        "source water low order skipped positions words prior next expect result previous_order flags movement",
        out["quartets"],
    )
    write("gate.csv", "position rank word", out["gate"])
    dump("names.json", dict(coverage=count, counts=totals, order=TITLES))
    print(dict(count))


if __name__ == "__main__":
    main(sys.argv[1:])
