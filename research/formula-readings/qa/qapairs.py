"""python3 -B qapairs.py RAW QURAN OUT PRIVATE"""

import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

FOLD = str.maketrans(dict(zip("ٱىةکیۀہھ", "ايهكيههه")))


def key(token):
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", token)
        if not unicodedata.category(c).startswith("M") and c != "ـ"
    ).translate(FOLD)


def read(raw):
    with (raw / "forms.tsv").open() as f:
        for row in f:
            if not row.strip():
                continue
            pin, p, *words = row.rstrip("\n").split("\t")
            if pin.startswith(("BB", "BH")):
                yield pin, int(p), words, [key(w) for w in words]


def grams(words, k):
    return (tuple(words[i : i + k]) for i in range(len(words) - k + 1))


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def extend(s, t, i, j):
    n = 0
    while i + n < len(s) and j + n < len(t) and s[i + n] == t[j + n]:
        n += 1
    return n


def scan(sources, target, index4):
    found = set()
    for j, g in enumerate(grams(target, 4)):
        for p, i in index4.get(g, ()):
            s = sources[p]
            if i and j and s[i - 1] == target[j - 1]:
                continue
            n = extend(s, target, i, j)
            if n >= 8:
                found.add((p, i, i + n, j, j + n, "exact", n))
            for di, dj, name in (
                (1, 1, "substitution"),
                (1, 0, "source-extra"),
                (0, 1, "target-extra"),
            ):
                a, b = i + n + di, j + n + dj
                if (
                    a + 4 > len(s)
                    or b + 4 > len(target)
                    or tuple(s[a : a + 4]) != tuple(target[b : b + 4])
                ):
                    continue
                if name == "substitution" and s[i + n] == target[j + n]:
                    continue
                m = extend(s, target, a, b)
                if n + m >= 9:
                    found.add((p, i, a + m, j, b + m, name, n + m))
    # Retain nonredundant matches; exact run inside near match remains an independent exact control.
    return sorted(found)


def quran5(path):
    index = defaultdict(set)
    for sura in json.load(path.open()):
        for v in sura["verses"]:
            words = [key(w) for w in v["text"].split()]
            for g in grams(words, 5):
                index[g].add(f"{sura['id']}:{v['id']}")
    return index


def main():
    raw, qp, out, priv = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    priv.mkdir(parents=True, exist_ok=True)
    source = {}
    sorig = {}
    for pin, p, orig, w in read(raw):
        if pin == "BB00002":
            source[p] = w
            sorig[p] = orig
    index4 = defaultdict(list)
    index8 = set()
    for p, w in source.items():
        for i, g in enumerate(grams(w, 4)):
            index4[g].append((p, i))
        index8.update(grams(w, 8))
    q5 = quran5(qp)
    freq = defaultdict(set)
    hits = []
    works = Counter()
    rows = Counter()
    words = Counter()
    unique = set()
    for pin, p, orig, w in read(raw):
        if pin not in unique:
            works[pin[:2]] += 1
            unique.add(pin)
        rows[pin[:2]] += 1
        words[pin[:2]] += len(w)
        if pin != "BB00002":
            for g in grams(w, 8):
                if g in index8:
                    freq[g].add(pin)
        if not pin.startswith("BH"):
            continue
        for sp, sa, sb, a, b, kind, matched in scan(source, w, index4):
            hits.append((pin, p, orig, w, sp, sa, sb, a, b, kind, matched))
    public = []
    review = []
    for pin, p, orig, w, sp, sa, sb, a, b, kind, matched in hits:
        s = source[sp]
        exact_windows = set(grams(w[a:b], 8)) & set(grams(s[sa:sb], 8))
        rare = []
        qrefs = set()
        for g in grams(w[a:b], 5):
            qrefs.update(q5.get(g, ()))
        for g in exact_windows:
            ps = freq[g]
            if (
                sum(x.startswith("BH") for x in ps) <= 12
                and sum(x.startswith("BB") for x in ps) <= 4
                and not any(t in q5 for t in grams(g, 5))
            ):
                rare.append(g)
        if not exact_windows:
            # A distributed match may have no eight-word anchor; report it separately.
            quality = "distributed"
        elif rare:
            quality = "rare"
        else:
            quality = "common"
        f_bh = min((sum(x.startswith("BH") for x in freq[g]) for g in exact_windows), default=-1)
        f_bb = min((sum(x.startswith("BB") for x in freq[g]) for g in exact_windows), default=-1)
        code = sha256(f"{pin}:{p}:{sp}:{sa}:{sb}:{a}:{b}:{kind}".encode()).hexdigest()[:16]
        public.append(
            [
                code,
                pin,
                p,
                a + 1,
                b,
                sp,
                sa + 1,
                sb,
                kind,
                matched,
                quality,
                len(rare),
                f_bh,
                f_bb,
                " ".join(sorted(qrefs)),
                sha256(" ".join(w[a:b]).encode()).hexdigest(),
            ]
        )
        review.append(
            [
                code,
                pin,
                p,
                sp,
                kind,
                quality,
                matched,
                " ".join(orig[max(0, a - 30) : a]),
                " ".join(orig[a:b]),
                " ".join(orig[b : b + 45]),
                " ".join(sorig[sp][sa:sb]),
            ]
        )
    public.sort(key=lambda r: (r[1], r[2], r[3], r[5], r[6], r[8]))
    rank = {r[0]: i for i, r in enumerate(public)}
    review.sort(key=lambda r: rank[r[0]])
    write(
        out / "hits.csv",
        "code pin paragraph start end qa_paragraph qa_start qa_end kind matched quality rare8 min_bh8 min_otherbb8 quran5 sha256",
        public,
    )
    write(
        priv / "review.csv",
        "code pin paragraph qa_paragraph kind quality matched before target after source",
        review,
    )
    pairs = []
    by = defaultdict(list)
    for r in public:
        by[r[1]].append(r)
    for pin, ls in by.items():
        for x, y in combinations(ls, 2):
            d = y[2] - x[2]
            if d > 2:
                continue
            if x[5] == y[5] or (d == 0 and x[4] >= y[3]):
                continue
            pairs.append(
                [
                    pin,
                    x[0],
                    y[0],
                    x[2],
                    y[2],
                    x[5],
                    y[5],
                    d,
                    "descending" if x[5] > y[5] else "ascending",
                    x[10],
                    y[10],
                ]
            )
    write(
        out / "pairs.csv",
        "pin first second first_paragraph second_paragraph qa_first qa_second paragraph_distance direction first_quality second_quality",
        pairs,
    )
    write(
        out / "counts.csv",
        "panel works paragraphs words",
        [(p, works[p], rows[p], words[p]) for p in sorted(works)],
    )
    print(
        "QA paragraphs",
        len(source),
        "index4",
        len(index4),
        "hits",
        len(public),
        Counter((r[8], r[10]) for r in public),
        "pairs",
        len(pairs),
    )


if __name__ == "__main__":
    main()
