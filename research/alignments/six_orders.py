"""All orders of one three-letter base and its two one-alif extensions."""

from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

from joined import KNOWN, letters, library
from alif import quran, only_letters
from sentences import save
from materials import cache, load

ORDERS = tuple("".join(c) for c in permutations("123"))
PAIRS = tuple("".join(c) for c in permutations("123", 2))


def words(r):
    return ["ال" + t for t in letters(r)]


NAMES = {w: (r, str(i)) for r in KNOWN for i, w in enumerate(words(r), 1)}


def sets(folder, original, related, path):
    records = {"BB": [], "BH": []}
    for k, n, t in cache(original):
        records[k[:2]].append((k, n, t))
    yield from records.items()
    yield "AB", cache(related, True)
    yield "Q", quran(path)
    yield "BRL", library(folder)


def which(a, b, c):
    # There is a unique shortest word and its three letters give the base.
    if not (len(a) + len(b) + len(c) == 17 and min(len(a), len(b), len(c)) == 5):
        return None
    t = [a, b, c]
    base = min(t, key=len)
    r = base[2:]
    if not only_letters(r):
        return None
    target = words(r)
    if set(t) == set(target):
        return r, "".join(str(target.index(w) + 1) for w in t)


def check(row):
    """Drop the first attached conjunction only at the start of the unit."""
    triple = {}
    double = []
    for i, w in enumerate(row[:-1]):
        if w.startswith("ال"):
            a, extra = w, False
        elif w.startswith("وال"):
            a, extra = w[1:], True
        else:
            continue
        b = row[i + 1]
        if a in NAMES and b in NAMES:
            r, u = NAMES[a]
            s, v = NAMES[b]
            if r == s and u != v:
                double.append((i, r, u + v, extra))
        if (
            len(a) in (5, 6)
            and len(b) in (5, 6)
            and i + 2 < len(row)
            and b.startswith("ال")
        ):
            hit = which(a, b, row[i + 2])
            if hit:
                triple[i] = (*hit, extra)
    return triple, double


def compare(rows):
    out = {}
    for mode in ("plain", "plus"):
        out[mode] = dict(
            triples=[], adjacent=[], pairs={r: {k: [] for k in PAIRS} for r in KNOWN}
        )
    for k, n, t in rows:
        if "ال" not in t:
            continue
        tri, duo = check(t.split())
        if not (tri or duo):
            continue
        for mode, info in out.items():
            take = {i: e for i, e in tri.items() if not e[2] or mode == "plus"}
            for i, (r, order, extra) in take.items():
                info["triples"].append([k, n, i + 1, r, order, extra])
                if i + 3 in take:
                    info["adjacent"].append([k, n, i + 1, r, order, *take[i + 3][:2]])
            for i, r, order, extra in duo:
                if extra and mode == "plain":
                    continue
                where = (
                    "within"
                    if i in take or i - 1 in take
                    else ("touch" if i - 2 in take or i + 1 in take else "apart")
                )
                info["pairs"][r][order].append([k, n, i + 1, where, extra])
    for info in out.values():
        ctr = Counter(v[4] for v in info["triples"])
        info["counts"] = {o: ctr[o] for o in ORDERS}
        info["bases"] = sorted(set(v[3] for v in info["triples"]))
    return out


def check_source(info, existing):
    expected = existing["events"].get("slot1", {})
    assert sorted(e[:4] for e in info["plain"]["triples"] if e[4] == "123") == sorted(
        [*a[:3], r] for r, allrows in expected.items() for a in allrows
    )


def validate():
    for b in ("بهي", "علي", "بان", "بنا"):
        x, y, z = words(b)
        for code, p in zip(ORDERS, permutations([x, y, z])):
            assert which(*p) == (b, code)
            assert not which(p[0], p[1], p[2][:-1] + "خ")
        data = compare([("T", 1, " ".join(["و" + y, x, z, x, y, z]))])
        assert [hit[4] for hit in data["plain"]["triples"]] == ["312", "123"]
        assert len(data["plus"]["adjacent"]) == 1
    # Independent membership check by direct comparison with all six fixed sequences.
    v = words("علي")
    trial = compare([("S", j, " ".join(p)) for j, p in enumerate(permutations(v))])
    assert all(h == 1 for h in trial["plain"]["counts"].values())
    assert all(
        len(rows) == 2 and all(a[3] == "within" for a in rows)
        for rows in trial["plain"]["pairs"]["علي"].values()
    )


def run(folder, original, related, path, out):
    validate()
    collected = load(out / "joined.json.gz")["sets"]["articles"]["tables"]
    result = {}
    for name, rows in sets(folder, original, related, path):
        result[name] = compare(rows)
        check_source(result[name], collected[name])
    return result


if __name__ == "__main__":
    dest = Path(sys.argv[5])
    save(dest / "six-orders.json.gz", run(*sys.argv[1:5], dest))
