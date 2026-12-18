"""Interchangeable epithets within Persian headings and ordinary contexts."""

from materials import documents, family, cache, save, val, tokens, holm, stable
from language import packet, nearby
from read_streams import lang
from refrain_exact import vector
from refrain_factor import keys
from volume_test import metric
from collections import Counter, defaultdict
from itertools import combinations
import sys
import numpy as np

F = "خداوند يكتا دوست دانا محبوب مقصود مهربان بيمانند داناي توانا گوينده پاينده بينا يگانه بيهمتا بخشنده قادر مالك بيننده مبين داننده احد بيناي يكتاي گوياي شنوا عليم".split()
Q = ("توانا", "بيهمتا")
assert len(F) == 27 and [val(t) for t in Q] == [458, 458]


def form(x, roster):
    w = x.replace("هٴ", "ه")
    if w in roster:
        return w
    if w.startswith("و") and w[1:] in roster:
        return w[1:]


def heading(p, w):
    return (
        p <= 4 and 2 <= len(w) <= 7 and (w[:1] == ("بنام",) or w[:2] == ("به", "نام"))
    )


def enumerate_all(src, D, spacing):
    raw = Counter()
    chosen = {}
    for k, p, s in cache(src):
        if not k.startswith("BH") or p > 4:
            continue
        if spacing:
            s = rejoin(s)
        w = tokens(s)
        if not heading(p, w):
            continue
        raw[" ".join(w)] += 1
        if k in D and k not in chosen:
            chosen[k] = (p, w)
    return raw, chosen


def rejoin(s):
    return (" " + s + " ").replace(" بي همتا ", " بيهمتا ").strip()


def tables(D, heads):
    top = defaultdict(lambda: defaultdict(list))
    inside = defaultdict(lambda: defaultdict(list))
    for k, (p, w) in heads.items():
        for j, x in enumerate(w):
            f = form(x, F)
            if f:
                group = " ".join(w[:j] + ("…",) + w[j + 1 :])
                top[group][f].append((k, p, j + 1))
    for k, d in D.items():
        for p, words in d.paragraphs.items():
            w = tuple(x[0] for x in words)
            if len(w) < 12 or lang(w) != "fa":
                continue
            for j in range(1, len(w) - 1):
                f = form(w[j], F)
                if f:
                    inside[w[j - 1] + " … " + w[j + 1]][f].append((k, p, j + 1))
    return top, inside


def evaluate(table, key):
    groups = defaultdict(list)
    for frame, terms in table.items():
        for i, j in combinations(range(len(F)), 2):
            v, w = F[i], F[j]
            if v not in terms or w not in terms or sorted(v) == sorted(w):
                continue
            x = {family(k) for k, _, _ in terms[v]}
            y = {family(k) for k, _, _ in terms[w]}
            n = len(x) * len(y) - len(x & y)
            if n > 0:
                groups[i, j].append((frame, n))
    res = []
    scores = np.zeros((3, len(key)), dtype=int)
    for (i, j), rows in sorted(groups.items()):
        keep = key[:, i] == key[:, j]
        scores[0] += keep * len(rows)
        scores[1] += keep * sum(n for frame, n in rows)
        scores[2] = np.maximum(scores[2], keep * len(rows))
        res.append(dict(pair=[F[i], F[j]], equal=bool(keep[0]), frames=sorted(rows)))
    return dict(
        contexts=len(table),
        comparisons=res,
        metrics={
            lab: metric(x) for lab, x in zip(["frames", "pairs", "maximum"], scores)
        },
    ), scores.tolist()


def series(D, top, work):
    results = []
    for frame, bins in top.items():
        counts = Counter()
        rows = {}
        for w, hits in bins.items():
            for k, p, j in hits:
                a = val(w)
                counts[a] += 1
                par = next((n for n in D[k].paragraphs if n > p), None)
                rows[a] = [
                    w,
                    k,
                    p,
                    j,
                    D[k].word(par, 0) if par else None,
                    D[k].word(par, 1) if par else None,
                ]
        keep = [[a, *rows[a]] for a in sorted(counts) if counts[a] == 1]
        ids = [x[2] for x in keep]
        ok = len(keep) >= 6 and len(set(ids)) == len(keep) and all(t[-2] for t in keep)
        results.append(dict(frame=frame, distinct=len(rows), unique=keep, eligible=ok))
    eligible = sorted(
        [r for r in results if r["eligible"]],
        key=lambda r: (-len(r["unique"]), stable("/".join(x[2] for x in r["unique"]))),
    )
    blind = []
    from interior import scramble

    for r in eligible[:3]:
        z = [v[-2] for v in r["unique"]][:12]
        sides = [v[-1] for v in r["unique"]][:12]
        assert len(z) >= 6
        for role, t in [
            ("ordered", z),
            ("shuffled", scramble(z)),
            (
                "neighbor" if all(sides) else "reversed",
                sides if all(sides) else z[::-1],
            ),
            ("prose", nearby(D, z, len(z))),
        ]:
            blind.append((r["frame"], role, t))
    return dict(
        total=len(results),
        eligible=len(eligible),
        longest=max(len(x["unique"]) for x in results),
        blind=packet(work, "persian-titles", blind, 458132),
    ), results


def main(src, folder, work):
    D = documents(src, folder, {"explore", "reserve", "train"})
    key = keys(9999, 458133, True) @ np.array([vector(w) for w in F]).T
    assert key[0].tolist() == [val(w) for w in F]
    data = dict(numbers=dict(zip(F, key[0].tolist())))
    traces = {}
    trials = {}
    p = {}
    for mode in ["original", "rejoined"]:
        raw, heads = enumerate_all(src, D, mode == "rejoined")
        top, body = tables(D, heads)
        data[mode] = dict(
            count=sum(raw.values()),
            types=len(raw),
            eligible=len(heads),
            formulas={q: n for q, n in raw.items() if any(x in q.split() for x in Q)},
        )
        traces[mode] = dict(heading=top, all=raw)
        print(mode, data[mode], flush=True)
        for tag, t in [("head", top), ("body", body)]:
            if tag == "body" and mode == "rejoined":
                continue
            result, scores = evaluate(t, key)
            data[mode][tag] = result
            trials[mode + "/" + tag] = scores
            same = [r for r in result["comparisons"] if r["equal"]]
            print(
                tag,
                result["metrics"],
                [(a["pair"], len(a["frames"])) for a in same],
                flush=True,
            )
            if mode == "original":
                p.update({tag + "/" + k: d["p"] for k, d in result["metrics"].items()})
                if tag == "head":
                    data["series"], traces["series"] = series(D, top, work)
                else:
                    traces["inside"] = body
    data["holm"] = holm(p)
    print(data["series"]["longest"], data["series"]["eligible"], data["holm"])
    save("frames.json", data)
    save("frames-trials.json.gz", trials)
    save("frames-records.json.gz", traces)


if __name__ == "__main__":
    main(*sys.argv[1:])
