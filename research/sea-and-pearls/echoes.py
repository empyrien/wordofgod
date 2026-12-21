"""Ten-place outcomes after an intervening noun. See echo-plan.md."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from sun import A, T, ABC, SUN, RANK, paragraphs, records, HERE, emit


MARKERS = ("شمس", "قمر", "نجم", "نور", "بحر", "سماء", "افق")
BARE = A[2:]
OPPOSITE = {A: T, T: A, BARE: T[2:], T[2:]: BARE}
EXTENDED = {"ء": 1, "ئ": 10, "ؤ": 6, "پ": 2, "چ": 3, "ژ": 7, "گ": 20}


def invocation(w, i):
    prev = " " + " ".join(w[max(0, i - 40) : i]) + " "
    return next(
        (
            m
            for m in ("يا رب", "يا الهي", "الهي", "اللهم", "يا مولاي")
            if " " + m + " " in prev
        ),
        "",
    )


def arithmetic():
    with (HERE / "sun-types.csv").open(encoding="utf8") as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["length"] == "5" and r["spacing"] == "separate"
        ]
    results = []
    for t in (5, 400):
        code = RANK | EXTENDED | {"ة": t}

        def number(w):
            if all(c in code for c in w):
                return sum(code[c] for c in w)

        for p in ("BH", "BB", "AB", "BRL"):
            panel = [r for r in rows if r["panel"] == p]
            checked = matches = mirror = 0
            added = []
            for r in panel:
                a, m, b = (number(r[k]) for k in ("a", "m", "b"))
                if None in (a, m, b):
                    continue
                checked += 1
                if abs(a - b) == m:
                    matches += 1
                    mirror += int(r["mirror"])
                    if not r["agrees"]:
                        added.append(
                            [
                                r["a"],
                                r["m"],
                                r["x"],
                                r["b"],
                                a,
                                m,
                                b,
                                r["first"],
                                r["last"],
                            ]
                        )
            results.append(
                dict(
                    panel=p,
                    ta_marbuta=t,
                    types=len(panel),
                    assessed=checked,
                    matched=matches,
                    mirrored=mirror,
                    new=added,
                )
            )
    return results


def original(k, panel, n, w, table, pairs):
    for i, a in enumerate(w):
        if a not in OPPOSITE:
            continue
        b = OPPOSITE[a]
        addr = invocation(w, i)
        mode = "add" if a in (A, BARE) else "drop"
        for j in range(i + 1, min(len(w), i + 11)):
            if w[j] == b:
                pairs.append(
                    dict(
                        panel=panel,
                        id=k,
                        paragraph=n,
                        start=i + 1,
                        mode=mode,
                        a=a,
                        b=b,
                        distance=j - i,
                        address=addr,
                        inside=" ".join(w[i + 1 : j]),
                    )
                )
        after = w[i + 1 : i + 10]
        for m in MARKERS:
            if m not in after:
                continue
            j = i + 1 + after.index(m)
            last = w[j + 1 : i + 11]
            table.append(
                dict(
                    panel=panel,
                    id=k,
                    paragraph=n,
                    start=i + 1,
                    mode=mode,
                    a=a,
                    m=m,
                    offset=j - i,
                    address=addr,
                    guess=b,
                    available=len(last),
                    answer=j + 1 + last.index(b) - i if b in last else 0,
                )
            )


def consider(k, p, n, w, output):
    for j, m in enumerate(w):
        if m != SUN:
            continue
        for i in range(max(0, j - 9), j):
            a = w[i]
            body = a.removeprefix("ال")
            if len(body) < 4:
                continue
            art = a[: len(a) - len(body)]
            after = set(w[j + 1 : i + 11])
            output.append((p, k, n, i + 1, j + 1, a, body, art, after))


def assess(cases, documents, has, rows):
    numbers = defaultdict(lambda: [0, 0, 0, 0])
    winners = defaultdict(set)
    first = set()
    # A single starting place can contain two suns. Break ties by the earlier sun.
    for p, k, n, i, j, a, body, art, after in sorted(
        cases, key=lambda r: (r[0], r[1], r[2], r[3], r[4])
    ):
        for mode in ("add", "drop"):
            if mode == "drop" and (len(body) < 5 or body[0] not in ABC):
                continue
            base = body if mode == "add" else body[1:]
            for c in ABC if mode == "add" else body[0]:
                if c == "ت" and base == BARE:
                    continue
                b = art + c + body if mode == "add" else art + base
                yes = int(b in after)
                other = documents[p][b] - int(k in has[p, b])
                options = ("all", "vocabulary") if other else ("all",)
                marked = False
                for test in options:
                    idx = (p, mode, c, test)
                    counts = numbers[idx]
                    counts[0] += 1
                    counts[1] += yes
                    if (k, idx) not in first:
                        counts[2] += 1
                        counts[3] += yes
                        first.add((k, idx))
                        marked = marked or test == "vocabulary"
                    if yes:
                        winners[idx].add(base)
                if yes:
                    rows.append(
                        dict(
                            panel=p,
                            id=k,
                            paragraph=n,
                            start=i,
                            sun=j,
                            a=a,
                            b=b,
                            mode=mode,
                            letter=c,
                            other_works=other,
                            first_eligible=int(marked),
                        )
                    )
    return [
        dict(
            panel=p,
            mode=m,
            letter=c,
            screen=t,
            sites=a,
            correct=b,
            first=d,
            first_correct=e,
            different_bases=len(winners[p, m, c, t]),
        )
        for (p, m, c, t), (a, b, d, e) in sorted(numbers.items())
    ]


def scan(volumes, collection):
    table, pairs, cases = [], [], []
    documents = defaultdict(Counter)
    # Only need each work's vocabulary for cases where a candidate could be tested.
    has = defaultdict(set)
    for item in records(volumes, collection):
        k = item.key
        p = k[:2] if k[0].isupper() else "BRL"
        vocab = set(item.w)
        documents[p].update(vocab)
        prev = len(cases)
        for n, w in paragraphs(item):
            if not set(w).isdisjoint(OPPOSITE):
                original(k, p, n, w, table, pairs)
            if SUN in w:
                consider(k, p, n, w, cases)
        if prev < len(cases):
            for r in cases[prev:]:
                body, art = r[6], r[7]
                for b in [art + body[1:]] + [art + c + body for c in ABC]:
                    if b in vocab:
                        has[p, b].add(k)
    hits = []
    scores = assess(cases, documents, has, hits)
    return table, pairs, hits, scores


def summarize(table, pairs, scores):
    result = {}
    for p in ("BH", "BB", "AB", "BRL"):
        section = {}
        for mode in ("add", "drop"):
            sample = [r for r in pairs if r["panel"] == p and r["mode"] == mode]
            group = dict(
                close=len(sample),
                address=sum(bool(r["address"]) for r in sample),
                contains_sun=sum(SUN in r["inside"].split() for r in sample),
            )
            for m in MARKERS:
                sel = [
                    r
                    for r in table
                    if r["mode"] == mode and r["panel"] == p and r["m"] == m
                ]
                group[m] = [len(sel), sum(r["answer"] > 0 for r in sel)]
            ts = [
                r
                for r in scores
                if r["panel"] == p and r["mode"] == mode and r["letter"] == "ت"
            ]
            group["other_bases"] = ts
            section[mode] = group
        result[p] = section
    return result


def run(volumes, collection, dest):
    table, pairs, hits, scores = scan(volumes, collection)
    dest.mkdir(exist_ok=True, parents=True)
    for name, rows in (
        ("markers", table),
        ("pairs", pairs),
        ("hits", hits),
        ("trials", scores),
    ):
        emit(dest, "echo-" + name, rows)
    result = dict(writing=arithmetic(), outcomes=summarize(table, pairs, scores))
    (dest / "echo.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print("BH", result["outcomes"]["BH"])
    print("T results", [r for r in hits if r["letter"] == "ت"][:8])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
