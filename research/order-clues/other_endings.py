"""Test equal-total pairs on the same formula with new rhymes or a different person."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import chain
from pathlib import Path
import json, sys
from stage import read
from cadence import PRIOR, LEAD, NAMES, distribution, first
from twins import load, profile

SET = {172: {"ام": "العلام", "ان": "المنان"}, 45: {"اد": "الجواد", "اب": "الوهاب"}}
ADDRESS = {("انك", "انت"): 2, ("وانك", "انت"): 2, ("انه", "هو"): 3, ("وانه", "هو"): 3}
LABELS = ("2-45", "3-172", "3-45", "2-172")


def stream(files):
    for k, n, t in chain.from_iterable(map(read, files)):
        if k in PRIOR or "المقتدر العزيز" not in t:
            continue
        w = t.split()
        for i in range(1, len(w) - 2):
            if w[i : i + 2] != LEAD:
                continue
            yield (k, n, i + 3), w, i


def slots(files):
    for (k, n, j), w, i in stream(files):
        if i < 3:
            continue
        form = ADDRESS.get(tuple(w[i - 2 : i]))
        if not form:
            continue
        q = i - 3
        if w[q] == "و":
            q -= 1
        if q < 0:
            continue
        yield (k, n, j), w, i, q, form


def models(original):
    counts = defaultdict(Counter)
    for (k, n, j), w, i in stream([original]):
        counts[k[:2]][w[i + 2]] += 1
        counts[k][w[i + 2]] += 1
    return counts


def control(training, k, author, cue):
    c = (
        training[author] - training.get(k, Counter())
        if k.startswith(author)
        else training[author]
    )
    if not c:
        return None
    return min(c, key=lambda x: (not x.endswith(cue[-2:]), -c[x], x))


def predict(files, twin):
    names = load()
    for total, a, b in [(45, 31, 34), (172, 17, 70)]:
        assert profile(names[a]) == profile(names[b])
        assert profile(names[a])[2] + 31 == total
        assert {"ال" + names[x][2] for x in [a, b]} == set(SET[total].values())
    assert SET[172] == NAMES
    earlier = {tuple(t[:3]) for test in twin["tests"].values() for t in test["calls"]}
    training = models(files[0])
    out = {"counts": Counter(), "calls": []}
    for pos, w, i, q, form in slots(files):
        k, n, j = pos
        out["counts"][k[:2] + str(form)] += 1
        cue = w[q]
        for total, d in SET.items():
            pick = d.get(cue[-2:])
            if not pick:
                continue
            row = [
                k,
                n,
                j,
                cue,
                w[i - 2],
                f"{form}-{total}",
                pos in earlier,
                control(training, k, "BH", cue),
                control(training, k, "BB", cue),
                pick,
            ]
            out["calls"].append(row)
    out["calls"].sort()
    return out


def summary(rows):
    good = sum(r[-2] == r[-1] for r in rows)
    counts = Counter(r[-1] for r in rows)
    actual = Counter(r[-2] for r in rows)
    z = dict(
        n=len(rows),
        correct=good,
        strongest=max(counts.values(), default=0),
        words=counts,
        forecasts=actual,
        misses_with_ending=sum(r[-2] != r[-1] and r[-1].endswith(r[3][-2:]) for r in rows),
        bh_ending=sum(r[7] == r[-1] for r in rows),
        bb_ending=sum(r[8] == r[-1] for r in rows),
    )
    if rows:
        a, b = SET[int(rows[0][5].split("-")[1])].values()
        d = distribution(counts[a], counts[b], len(rows) - counts[a] - counts[b], actual[a])
        p = Fraction(sum(v for u, v in d.items() if u >= good), sum(d.values()))
    else:
        p = Fraction(1)
    z.update(tail=float(p), ratio=str(p))
    return z


def score(files, p):
    words = {}
    unique = defaultdict(set)
    details = Counter()
    using = defaultdict(Counter)
    for pos, w, i, q, form in slots(files):
        words[pos] = w[i + 2]
        if not pos[0].startswith("BH") or form != 2:
            continue
        details[w[i + 2]] += 1
        cue = w[q]
        using[cue[-2:]][w[i + 2]] += 1
        if cue[-2:] in NAMES:
            for r in [0, 1, 3, 6, 12, 24]:
                unique[r].add((tuple(w[max(0, q - r) : i + 2]), tuple(w[i + 3 : i + 3 + r])))
    rows = [r + [words[tuple(r[:3])]] for r in p["calls"]]
    known = {r[3] for r in rows if r[0].startswith("BH") and r[5] == "2-172"}
    out = dict(
        actual=rows,
        all_second_person=details,
        cue_to_answer=using,
        unique_inputs={r: len(v) for r, v in unique.items()},
        tests={},
        combined={},
    )
    for a in ("BH", "BB", "AB"):
        result = {}
        for test in LABELS:
            matches = [r for r in rows if r[0].startswith(a) and r[5] == test]
            works = first(matches, lambda t: t[0])
            result[test] = dict(
                all=summary(matches),
                first=summary(works),
                distinct=summary(first(works, lambda r: tuple(r[3:5]))),
                new_cue=summary(first([r for r in matches if r[3] not in known], lambda r: r[0])),
                outside_previous=summary(first([r for r in matches if not r[6]], lambda r: r[0])),
            )
        if a == "BH":
            current = 0
            for j, k in enumerate(sorted(LABELS[:3], key=lambda k: result[k]["first"]["tail"])):
                row = result[k]["first"]
                current = max(current, min(1, (3 - j) * row["tail"]))
                row["holm"] = current
        out["tests"][a] = result
        allr = [r for r in rows if r[0].startswith(a)]
        out["combined"][a] = {
            "all": len(allr),
            "exact": sum(r[-1] == r[-2] for r in allr),
            "words": Counter(r[-1] for r in allr),
        }
    return out


if __name__ == "__main__":
    task, original, commentary, source, dest = sys.argv[1:]
    files = [original, commentary]
    inp = json.loads(Path(source).read_bytes())
    if task == "call":
        data = predict(files, inp)
        print(data["counts"], len(data["calls"]))
    elif task == "score":
        data = score(files, inp)
        for a, z in data["tests"].items():
            for k, x in z.items():
                r = x["first"]
                print(
                    a,
                    k,
                    r["n"],
                    r["correct"],
                    r["strongest"],
                    r["bh_ending"],
                    r["bb_ending"],
                    r["tail"],
                )
    else:
        raise ValueError(task)
    Path(dest).write_text(
        json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
