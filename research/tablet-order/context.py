"""Location, local order and vocabulary sensitivity for name clustering."""

from volumes import load, save, documents, official, mark, incidence, dice
from volume_test import design, metric
from archive import pages
from collections import Counter
from math import log, sqrt, fsum
from functools import lru_cache
import numpy as np
import sys


def body(d, kind):
    if kind == "run":
        return sorted(set(d.names()))
    if kind == "full":
        raise ValueError(kind)
    terms = []
    for p, row in d.paragraphs.items():
        w = [mark(t[0]) for t in row]
        terms.extend(
            [
                t
                if kind != "alone"
                or not ((j > 0 and w[j - 1]) or (j + 1 < len(w) and w[j + 1]))
                else None
                for j, t in enumerate(w)
            ]
        )
    return sorted(set(t for t in terms[10:-10] if t))


def subpanel(D, rows, kind, local=False):
    trace = []
    n = 0
    for p, r in rows:
        if p == "-":
            trace.append(None)
            continue
        block = n // 20
        n += 1
        if not r:
            trace.append(None)
            continue
        titles = r["titles"] if kind == "full" else body(D[r["pin"]], kind)
        code = r["code"] + ("/" + str(block) if local else "")
        trace.append(dict(r, code=code, titles=titles) if titles else None)
    return [(j, r) for j, r in enumerate(trace) if r]


def shuffles(D, panel, kind, local):
    rng = np.random.default_rng(231077)
    total = np.zeros(10000)
    summary = {}
    for volume, trace in panel.items():
        inputs = subpanel(D, trace, kind, local)
        if len(inputs) < 2:
            continue
        pos, rows = zip(*inputs)
        pairs, groups, a, b = design(rows, pos, False, False)
        P = incidence(rows)
        m, d = dice(P, None)
        s = 2 * m / d
        scores = np.zeros(10000)
        indices = np.tile(np.arange(len(rows), dtype=np.int32), (10000, 1))
        for items in groups.values():
            if len(items) > 1:
                indices[1:, items] = rng.permuted(indices[1:, items], axis=1)
        for j, k in pairs:
            scores += s[indices[:, j], indices[:, k]]
        total += scores
        assert np.isclose((s * a).sum(), scores[0])
        summary[volume] = dict(
            count=len(rows),
            eligible=len(pairs),
            observed=float(scores[0]),
            expected=float((s * b).sum()),
        )
    aggregate = {
        k: sum(v[k] for v in summary.values())
        for k in ["count", "eligible", "observed", "expected"]
    }
    return dict(volumes=summary, total=aggregate, test=metric(total)), total


def vocabulary(D, trace):
    inputs = subpanel(D, trace, "full", False)
    if len(inputs) < 2:
        return []
    pos, rows = zip(*inputs)
    pairs, groups, a, b = design(rows, pos, False, False)
    if not pairs:
        return []
    members = {k: group for group in groups.values() for k in group}
    words = [
        {
            x
            for w in D[r["pin"]].paragraphs.values()
            for x, left, right in w
            if not mark(x)
        }
        for r in rows
    ]
    df = Counter(x for w in words for x in w)
    weights = {w: log((1 + len(rows)) / (1 + c)) ** 2 for w, c in df.items()}
    norms = [sqrt(fsum(weights[z] for z in sorted(w))) for w in words]

    @lru_cache(maxsize=None)
    def cos(i, j):
        denom = norms[i] * norms[j]
        return (
            fsum(weights[z] for z in sorted(words[i] & words[j])) / denom
            if denom
            else 0
        )

    P = incidence(rows)
    h, d = dice(P, None)
    score = 2 * h / d
    result = []
    for i, j in pairs:
        actual = cos(i, j)
        alternatives = [
            (abs(cos(i, t) - actual), t)
            for t in members[j]
            if abs(pos[t] - pos[i]) > 1 and norms[t] > 0
        ]
        if (
            not alternatives
            or min(alternatives)[0] > 0.03
            or not (norms[i] and norms[j])
        ):
            continue
        dist = min(alternatives)[0]
        ix = [t for u, t in alternatives if abs(u - dist) < 1e-12]
        result.append(
            [
                rows[i]["pin"],
                rows[j]["pin"],
                [rows[t]["pin"] for t in ix],
                actual,
                float(np.mean([cos(i, t) for t in ix])),
                float(score[i, j]),
                float(np.mean(score[i, ix])),
            ]
        )
    return result


def main(src, folder, xhtml):
    D = documents(src, folder)
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    panels["archive"] = pages(load("archive-records.json.gz"), 4)
    results = {}
    trials = {}
    ledger = {}
    for panel, books in panels.items():
        for kind in ["full", "mid", "alone", "run"]:
            for local in [False, True]:
                name = panel + "/" + kind + ("/local" if local else "/all")
                res, t = shuffles(D, books, kind, local)
                results[name] = res
                trials[name] = np.round(t, 10).tolist()
                s = res["total"]
                if kind == "full" and not local:
                    ref = (
                        load("volume-scores.json")["main/" + panel]
                        if panel != "archive"
                        else load("archive.json")["scores"]["four"]
                    )
                    assert (
                        ref["eligible"] == s["eligible"]
                        and abs(ref["spelling"] - s["observed"]) < 1e-9
                    )
                    assert abs(ref["expected_spelling"] - s["expected"]) < 1e-9
                print(
                    name,
                    s["eligible"],
                    round((s["observed"] - s["expected"]) / max(s["eligible"], 1), 5),
                    res["test"]["p"],
                    flush=True,
                )
        checks = {v: vocabulary(D, trace) for v, trace in books.items()}
        ledger[panel] = checks
        z = sum(checks.values(), [])
        v = dict(
            n=len(z),
            lexical=float(np.mean([x[3] for x in z])),
            alternative_lexical=float(np.mean([x[4] for x in z])),
            match=float(np.mean([x[5] for x in z])),
            alternative_match=float(np.mean([x[6] for x in z])),
            wins=sum(x[5] > x[6] + 1e-12 for x in z),
            losses=sum(x[5] < x[6] - 1e-12 for x in z),
        )
        print(panel, "ordinary vocabulary", v, flush=True)
        results[panel + "/content"] = v
    save("context.json", results)
    save("context-trials.json.gz", trials)
    save("context-text.json.gz", ledger)


if __name__ == "__main__":
    main(*sys.argv[1:])
