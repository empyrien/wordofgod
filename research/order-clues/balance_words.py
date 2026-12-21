"""An ordinary verbal alternative to retrieving a second half via its total."""

from collections import Counter, defaultdict
from itertools import groupby
from bisect import bisect_right
import re, sys
from paired import C1, C2
from circle_text import joined, quran, conjunctions
from stage import read
from positions import val
from two_totals import tracks, filtered, prefix
from number_lookup import write
from balance_score import openiti
from measure import phrase_frames


def forms(s):
    w = s.split()
    return {
        "two_lengths": tuple(map(len, w[:2])),
        "opening_width": len("".join(w[:2])),
        "shape": (len("".join(w[:2])), tuple(map(len, w[2:]))),
        "center": joined(s)[9],
        "third": w[2] if len(w) >= 3 else None,
        "third_article": (w[2], w[3][:2]) if len(w) >= 4 else None,
        "penultimate": w[-2] if len(w) >= 2 else None,
        "number": val(joined(s)),
    }


def score(bank):
    f = forms(C1)
    data = {s: forms(s) for s in bank}
    counts = {}
    for key, v in f.items():
        goal = 824 if key == "number" else v
        survivors = [s for s in data if s != C1 and data[s][key] == goal]
        reduced = [s for s in survivors if data[s]["number"] == 824]
        rates = Counter(a[key] for s, a in data.items() if len(s.split()) == 4)
        counts[key] = dict(
            other=len(survivors),
            has_answer=C2 in survivors,
            plus824=len(reduced),
            four_word_total=sum(rates.values()),
            four_with_one_partner=sum(v for v in rates.values() if v == 2),
        )
    for label in ("third", "third_article"):
        survivors = [
            s
            for s in data
            if s != C1 and data[s]["shape"] == f["shape"] and data[s][label] == f[label]
        ]
        counts["shape_" + label] = [len(survivors), C2 in survivors]
    by_prefix = [s for s in data if prefix(s, 1) == 121 and prefix(s) == 187]
    return dict(
        n=len(data), given=counts, first_121_66=len(by_prefix), first_seen=C1 in by_prefix
    )


def examine(q):
    out = {}
    for cut in [False, True]:
        bank = tracks(q, cut)
        for scope in ["end", "all"]:
            out[scope + ("_clip" if cut else "")] = score(filtered(q, bank, scope))
    spans = defaultdict(set)
    for k, w in q.items():
        if len(w) < 2 or w[-2] != "ونعم":
            continue
        for j in range(len(w) - 1):
            spans[" ".join(w[-2:])].add(" ".join(w[j:]))
    out["any_width"] = dict(
        tails=len(spans),
        other_spans=sum(map(len, spans.values())) - 1,
        other_four=sum(len(s.split()) == 4 and s != C1 for vals in spans.values() for s in vals),
        ending_in_different_name=sum(len(v) for k, v in spans.items() if k != "ونعم الوكيل"),
        has_second=any(C2 in v for v in spans.values()),
    )
    return out


def openings(cache, extra):
    tests = ([110, 77], [110, 77, 110], [110, 77, 110, 304], [121, 66])
    counters = defaultdict(lambda: defaultdict(set))
    locations = defaultdict(dict)
    for file in (cache, extra):
        for k, i, s in read(file):
            a = k[:2]
            w = conjunctions(s).split()
            for j, b in phrase_frames(w):
                x = " ".join(w[j:b])
                if b - j < 3 or val(joined(x)) <= 0:
                    continue
                counters[a]["all"].add(x)
                values = list(map(val, w[j:b][:4]))
                for target in tests:
                    if values[: len(target)] == target:
                        label = "-".join(map(str, target))
                        counters[a][label].add(x)
                        locations[a].setdefault(x, [k, i, j + 1, label, b - j])
    return dict(
        distinct={a: {t: len(v) for t, v in r.items()} for a, r in counters.items()},
        examples={a: list(v.values()) for a, v in locations.items()},
    )


def books(folder, proof):
    left = joined(C1)
    right = joined(C2)
    expressions = {
        "second": right,
        "plus_waw": "و" + right,
        "plus_huwa": "وهو" + right,
        "loss_nim": right[3:],
        "plus_waw_loss": "و" + right[3:],
        "strength": "ولاحولولاقوة",
        "strength_gap": "ولاحوولاقوة",
    }
    all_rows = []
    for k, group in groupby(openiti(folder), key=lambda x: x[0]):
        positions, ids, parts = [], [], []
        p = 0
        for _, i, t in group:
            positions.append(p)
            ids.append(i)
            u = joined(t)
            parts.append(u)
            p += len(u)
        tape = "".join(parts)
        for found in re.finditer(left, tape):
            j = found.start()
            n = found.end()
            a = bisect_right(positions, j) - 1
            following = tape[n : n + 72]
            z = next(
                (name for name, phrase in expressions.items() if following.startswith(phrase)),
                "other",
            )
            all_rows.append([k, ids[a], j - positions[a] + 1, z, following.find(right)])
            if proof:
                print(
                    k, ids[a], j - positions[a] + 1, z, tape[max(0, j - 6) : n + 50], file=proof
                )
    return dict(
        cases=all_rows,
        counts=Counter(x[3] for x in all_rows),
        texts=len({x[0] for x in all_rows}),
    )


def run(cache, extra, folder, simple, uth, proof):
    return dict(
        spellings={
            "simple": examine(quran(simple, "simple")),
            "uthmani": examine(quran(uth, "uthmani")),
        },
        openings=openings(cache, extra),
        earlier=books(folder, proof),
        checks={
            w: val(w)
            for w in ["هو", "و", "حسبنا", "الله", "وكيل", "بميزان", "وحساب", "علي", "قدر"]
        },
    )


if __name__ == "__main__":
    proof = open(sys.argv[7], "w", encoding="utf-8") if len(sys.argv) > 7 else None
    write(run(*sys.argv[1:6], proof), sys.argv[6])
    if proof:
        proof.close()
