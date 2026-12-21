"""Simple written agreement, before collation. No grammatical analysis of the words is assumed."""

import sys
from collections import Counter, defaultdict
from verbs import rows
from read_streams import family
from number_lookup import write


def form(x):
    return "ha" if x.endswith("ها") else "h" if x.endswith("ه") else "other"


def series(w):
    return {
        i
        for i in range(len(w) - 3)
        if w[i] in ("من", "ومن") and w[i + 1] == "كل" and w[i + 3].startswith("ا")
    }


def run(paths):
    hits = []
    unique = defaultdict(dict)
    examples = {}
    patterns = []
    faults = []
    for _, k, n, w in rows(*paths):
        for i in range(len(w) - 1):
            if w[i] in ("ظهوراتك", "ظهورك") and w[i + 1] in ("اظهره", "اظهرها"):
                hits.append(dict(pin=k, family=family(k), n=n, pos=i + 1, x=w[i], y=w[i + 1]))
        starts = series(w)
        strict = set()
        for i in sorted(starts):
            if i - 4 in starts:
                continue
            j = i
            while j in starts:
                j += 4
            if j - i >= 12:
                strict.update(range(i, j, 4))
                patterns.append(dict(pin=k, n=n, start=i + 1, pairs=(j - i) // 4))
        if (k, n) in [("BB00427", 5), ("BB00250", 2)]:
            examples[k] = [[i + 1, *w[i + 2 : i + 4]] for i in sorted(strict)]
        for i in sorted(starts):
            x, y = w[i + 2 : i + 4]
            if not x.endswith("اتك"):
                continue
            suffix = form(y)
            f = family(k)
            for lab in ["any"] + (["three"] if i in strict else []):
                u = unique[k[:2], lab]
                u.setdefault("all", []).append(suffix)
                u.setdefault("families", set()).add(f)
                u.setdefault("unique", {})[f, x, y] = suffix
                u.setdefault("pairs", {})[x, y] = suffix
                u.setdefault("by_family", defaultdict(set))[suffix].add(f)
            if suffix != "ha":
                faults.append(dict(pin=k, n=n, pos=i + 1, x=x, y=y, part_of_three=i in strict))
    table = {}
    for (c, lab), q in sorted(unique.items()):
        table[c + "/" + lab] = dict(
            counts=Counter(q["all"]),
            families=len(q["families"]),
            families_by_suffix={s: len(t) for s, t in q["by_family"].items()},
            family_pair=Counter(q["unique"].values()),
            pair=Counter(q["pairs"].values()),
        )
    return dict(examples=examples, hits=hits, exceptions=faults, table=table, patterns=patterns)


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
