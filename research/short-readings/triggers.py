"""Report what actual words, spellings and repeated pieces are behind the ranked samples."""

import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import lang, paras, vocab, write
from exchange import read
from scales import corpus


def run(raw, out):
    forms, values = vocab(raw)
    groups = defaultdict(list)
    for r in read(out, "trail-blocks"):
        groups[r["work"]].append(r)
    excluded = {r["work"] for r in read(out, "trail-excluded")}
    usedforms = Counter()
    pins = defaultdict(set)
    after = defaultdict(Counter)
    usage = Counter()
    spelling = Counter()
    diagnostics = []
    totals = defaultdict(list)
    for p, b, w in corpus(raw):
        if p in excluded:
            continue
        for nr, a, ls in paras(b, w):
            if len(ls) < 8:
                continue
            t = [forms[i] for i in ls]
            ln = lang(t)
            if ln not in ("ar", "fa"):
                continue
            spelling[p[:2], ln, 0] += t.count("كلشيء")
            spelling[p[:2], ln, 1] += sum((x, y) == ("كل", "شيء") for x, y in pairwise(t))
        for row in groups.get(p, []):
            m = row["mark"]
            ls = list(map(int, row["end_positions"].split()))
            assert len(ls) == 12 and ls == sorted(set(ls))
            chunks = Counter(tuple(w[i : i + 3]) for i in ls[:8])
            word = Counter(forms[w[i - 1]] for i in ls[:8])
            following = Counter(forms[w[i]] for i in ls[:8])
            diagnostics.append(
                [
                    row["id"],
                    len(word),
                    word.most_common(1)[0][1],
                    len(following),
                    len(chunks),
                    max(chunks.values()),
                    len(set(w[i - 1] for i in ls)),
                ]
            )
            totals[m].append(tuple(int(row[x]) for x in ("main", "late", "prose")))
            if not m.isdigit():
                continue
            for i in ls:
                idx = w[i - 1]
                f = forms[idx]
                assert values[idx] == int(m)
                usedforms[m, f] += 1
                pins[m, f].add(p)
                pins[m, None].add(p)
                after[m, f][forms[w[i]]] += 1
                usage[m, "words"] += 1
                usage[m, "bare"] += int("ء" in f)
                usage[m, "terminal"] += int(f.endswith("ء"))
                usage[m, "same"] += int(values[idx] - f.count("ء") == int(m))
                usage[m, "name"] += int(f == "بهاء")
                usage[m, "name_next"] += int(f == "بهاء" and forms[w[i]] == "الله")
    ranks = []
    for m in sorted({a for a, b in usedforms}, key=int):
        vals = sorted([(-n, f) for (a, f), n in usedforms.items() if a == m])
        best = vals[0]
        ranks.append(
            [
                m,
                len(pins[m, None]),
                len(vals),
                best[1],
                -best[0],
                *[usage[m, q] for q in ("words", "bare", "terminal", "same", "name", "name_next")],
            ]
        )
    write(
        out,
        "numeric-forms",
        "mark normalized occurrences works next_distinct uniform_next",
        [
            [
                m,
                f,
                n,
                len(pins[m, f]),
                len(after[m, f]),
                next(iter(after[m, f])) if len(after[m, f]) == 1 else "",
            ]
            for (m, f), n in sorted(usedforms.items(), key=lambda x: (int(x[0][0]), -x[1], x[0][1]))
        ],
    )
    write(
        out,
        "numeric-summary",
        "mark works forms common frequency total hamza final_hamza same_without_hamza baha baha_allah",
        ranks,
    )
    write(
        out,
        "spellings",
        "author language joined separate",
        [[a, l, spelling[a, l, 0], spelling[a, l, 1]] for a in ("BB", "BH") for l in ("ar", "fa")],
    )
    write(
        out,
        "trail-reuse",
        "id marks8 most8 followers8 pieces8 largest8 marks12",
        sorted(diagnostics),
    )
    checks = []
    for m, ls in sorted(totals.items()):
        checks.append(
            [
                m,
                len(ls),
                *[median(v) for v in zip(*ls)],
                sum(i > j for i, j, k in ls),
                sum(i == j for i, j, k in ls),
                sum(i < j for i, j, k in ls),
                sum(i >= k for i, j, k in ls),
            ]
        )
    write(
        out,
        "trail-contrast",
        "mark groups median_main median_late median_prose better tied worse at_least_prose",
        checks,
    )
    print(len(diagnostics), "groups. Numerical counts", ranks)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
