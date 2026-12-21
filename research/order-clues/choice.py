"""Forecast completions in unseen records of the exact testimony.

'call' exposes only the training labels to the prediction functions.
'score' requires and validates the committed, unaltered prediction table.
"""

import json, sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from stage import read
from parallel import PREFIX
from positions import val

TRAIN = {"BH00029", "BH00032", "BH01363", "BH01816", "BH02378", "BH02737", "BH03456", "BH04148"}
M = "محمد"
N = "نبيل"
RULES = ("right", "values", "left")
KEY = PREFIX.split()


def rows(cache, open_test=False):
    seen = set()
    for k, i, t in read(cache):
        if not k.startswith("BH") or PREFIX not in t:
            continue
        w = t.split()
        for j in range(len(w) - len(KEY)):
            if w[j : j + len(KEY)] != KEY:
                continue
            slot = j + len(KEY)
            f = k not in seen
            seen.add(k)
            yield dict(
                pin=k,
                paragraph=i,
                word=slot + 1,
                first=f,
                left=w[max(0, j - 4) : j][::-1],
                right=w[slot + 1 : slot + 5],
                answer=w[slot] if k in TRAIN or open_test else None,
            )


def majority(votes):
    c = Counter(votes)
    assert not set(c) - {M, N}
    return M if c[M] > c[N] else N


def features(row, method):
    if method == "values":
        return list(map(val, row["right"]))
    return row[method]


def predict(examples, row, method):
    def affinity(other):
        return sum(
            w
            for x, y, w in zip(features(other, method), features(row, method), (8, 4, 2, 1))
            if x == y and (method != "values" or x > 0)
        )

    scores = list(map(affinity, examples))
    best = max(scores)
    votes = Counter(r["answer"] for r, s in zip(examples, scores) if s == best)
    fallback = not best or votes[M] == votes[N]
    call = majority([x["answer"] for x in examples]) if fallback else majority(votes.elements())
    return dict(
        call=call,
        score=best,
        fallback=fallback,
        nearest=[e["pin"] for e, s in zip(examples, scores) if s == best and best],
    )


def direct(words, by_value):
    forms = {M: "عدم", N: "علن"}
    data = [val(s) for s in words] if by_value else words
    hits = [k for k, s in forms.items() if (val(s) if by_value else s) in data]
    return hits[0] if len(hits) == 1 else None


def locator(q):
    return {k: q[k] for k in ("pin", "paragraph", "word", "first")}


def make(cache):
    examples = []
    test = []
    extra = []
    for r in rows(cache):
        if r["pin"] in TRAIN:
            (examples if r["first"] else extra).append(r)
        else:
            assert r["answer"] is None
            test.append(r)
    assert (
        len(examples) == 8
        and sum(q["first"] for q in test) == 11
        and len(test) + len(extra) == 12
    )
    calls = []
    for x in test:
        calls.append(
            {
                **locator(x),
                **{m: predict(examples, x, m) for m in RULES},
                "repeat": len(x["right"]) == 4
                and any(y["right"] == x["right"] for y in examples),
                "projected_total": direct(x["right"], True),
                "projected_letters": direct(x["right"], False),
            }
        )
    return dict(
        train=[{**locator(y), "answer": y["answer"]} for y in examples + extra],
        baseline=majority(r["answer"] for r in examples),
        test=calls,
    )


def count(pred, actual):
    return sum(x == y for x, y in zip(pred, actual))


def evaluate(calls, actual):
    assert len(calls) == len(actual) > 0
    total = len(actual)
    out = {}
    for method in RULES:
        pred = [r[method]["call"] for r in calls]
        n = count(pred, actual)
        hits = 0
        trials = 0
        for choices in combinations(range(total), actual.count(M)):
            ref = [M if i in choices else N for i in range(total)]
            hits += count(pred, ref) >= n
            trials += 1
        out[method] = dict(
            correct=n,
            forecast_counts=Counter(pred),
            tail=hits,
            permutations=trials,
            p=float(Fraction(hits, trials)),
            fallback=sum(r[method]["fallback"] for r in calls),
            nonfallback_correct=sum(
                not r[method]["fallback"] and r[method]["call"] == s
                for r, s in zip(calls, actual)
            ),
        )
    floor = 0.0
    for j, method in enumerate(sorted(RULES, key=lambda a: out[a]["p"])):
        floor = min(1.0, max(floor, (len(RULES) - j) * out[method]["p"]))
        out[method]["holm"] = floor
    for m in ("projected_letters", "projected_total"):
        p = [r[m] for r in calls]
        out[m] = dict(covered=sum(bool(x) for x in p), correct=count(p, actual))
    return dict(
        n=total,
        actual=Counter(actual),
        stronger_constant=max(Counter(actual).values()),
        right_vs_values_disagreement=sum(
            r["right"]["call"] != r["values"]["call"] for r in calls
        ),
        methods=out,
    )


def score(cache, plan, proof):
    assert make(cache) == plan, "committed calls differ from rerun"
    ref = [r for r in rows(cache, open_test=True) if r["pin"] not in TRAIN]
    tt = plan["test"]
    assert [locator(x) for x in ref] == [locator(x) for x in tt]
    assert all(r["answer"] in (M, N) for r in ref)
    indices = [i for i, r in enumerate(tt) if r["first"]]

    def stats(keep):
        if not keep:
            return None
        labels = [ref[i]["answer"] for i in keep]
        return {
            **evaluate([tt[i] for i in keep], labels),
            "training_constant": labels.count(plan["baseline"]),
        }

    if proof:
        for r in rows(cache, open_test=True):
            print(
                r["pin"],
                r["paragraph"],
                r["word"],
                r["answer"],
                r["right"],
                r["left"],
                file=proof,
            )
    return dict(
        primary=stats(indices),
        without_training_copies=stats([i for i in indices if not tt[i]["repeat"]]),
        scored=[
            {
                **locator(x),
                "answer": x["answer"],
                "correct": {m: r[m]["call"] == x["answer"] for m in RULES},
            }
            for x, r in zip(ref, tt)
        ],
    )


if __name__ == "__main__":
    action, cache, path = sys.argv[1:4]
    if action == "call":
        out = make(cache)
        outpath = path
    elif action == "score":
        debug = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
        out = score(cache, json.loads(Path(path).read_text(encoding="utf8")), debug)
        outpath = sys.argv[4]
        print(out["primary"])
    else:
        raise ValueError(action)
    Path(outpath).write_text(
        json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
