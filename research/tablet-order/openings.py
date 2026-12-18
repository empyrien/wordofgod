"""Compare full repetition of an opening list with partial title overlap."""

from collections import defaultdict
import sys
import numpy as np
from materials import load, save, documents, holm
from context import subpanel
from segmentation import official
from archive import pages
from volumes import BAGS, TO, W, mark, incidence
from volume_test import metric, design
from placement import position
from refrain_factor import keys
from editions import words

COLUMNS = [
    "any",
    "same",
    "partial",
    "dice_same",
    "dice_partial",
    "same_paragraph",
    "without",
    "remaining",
]


def classify(w):
    return (
        "huwa"
        if w == "هو"
        else "bism"
        if w.startswith("بسم")
        else "banam"
        if w.startswith("بنام")
        else "name"
        if mark(w)
        else "other"
    )


def trail(rows, pos, m):
    chosen = []
    run = []
    for i, r in enumerate(rows):
        k = r["pin"]
        if run and (pos[i] != pos[i - 1] + 1 or not m[i - 1, i]):
            if len(run) > 1:
                chosen.append(run)
            run = []
        run.append(k)
    if len(run) > 1:
        chosen.append(run)
    return sorted(chosen, key=lambda x: -len(x))


def book(D, tr, rng, strict, keys0):
    inputs = subpanel(D, tr, "full", True)
    if not inputs:
        return
    pos, rows = zip(*inputs)
    pins = [r["pin"] for r in rows]
    doc = [D[k] for k in pins]
    front = [words(d)[:10] for d in doc]
    para = [tuple(z[0] for z in d.paragraphs[min(d.paragraphs)]) for d in doc]
    seq = [tuple(TO[t] for w in row if (t := mark(w))) for row in front]
    if strict:
        rows = [
            dict(r, code=r["code"] + "/" + classify(w[0]) + "/" + str(len(z)))
            for r, w, z in zip(rows, front, seq)
        ]
    n = len(rows)
    pairs, groups, _, _ = design(rows, pos, False, False)
    pool = set(pairs)
    base = incidence(rows).sum(axis=1)
    p = np.stack([position(d)[:, 0] for d in doc])
    score = (p @ p.T) * 2 / (base[None, :] + base[:, None])
    matched = np.zeros((n, len(W)), dtype=np.int16)
    for i, z in enumerate(seq):
        matched[i, list(z)] = 1
    same = np.zeros((n, n), dtype=bool)
    same_p = np.zeros_like(same)
    by = defaultdict(list)
    headers = defaultdict(list)
    for i, z in enumerate(seq):
        if z:
            by[z].append(i)
            if len(para[i]) <= 12:
                headers[z, para[i]].append(i)
    for coll, m in [(by, same), (headers, same_p)]:
        for h in coll.values():
            m[np.ix_(h, h)] = True
    each = (matched @ matched.T) > 0
    keep = matched[:, TO["الاقدس"]] == 0
    omit = keep[:, None] & keep[None, :]
    stats = np.stack(
        [
            each,
            same,
            each & ~same,
            score * same,
            score * ~same,
            same_p,
            same & omit,
            omit,
        ],
        axis=-1,
    )
    trial = np.zeros((10000, len(COLUMNS)))
    ids = np.tile(np.arange(n, dtype=np.int32), (10000, 1))
    if n >= 2:
        for items in groups.values():
            if len(items) > 1:
                ids[1:, items] = rng.permuted(ids[1:, items], axis=1)
    for j, k in pairs:
        trial += stats[ids[:, j], ids[:, k]]
    longest = np.zeros(10000, dtype=int)
    cur = np.zeros_like(longest)
    raw = np.zeros(10000, dtype=int)
    happened = []
    repeats = []
    numeric = np.zeros((n, n), dtype=bool)
    for i in range(n):
        j = i + 1
        cont = j < n and pos[j] == pos[i] + 1
        if not cont:
            cur.fill(0)
            continue
        retain = same[ids[:, i], ids[:, j]]
        cur = np.where(retain, cur + 1, 0)
        longest = np.maximum(cur, longest)
        if same[i, j]:
            repeats.append([pins[i], pins[j], (i, j) in pool, bool(same_p[i, j])])
            continue
        if not seq[i] or len(seq[i]) != len(seq[j]):
            continue
        assert seq[i] != seq[j] and len(seq[i]) > 0
        cmp = np.all(keys0[:, seq[i]] == keys0[:, seq[j]], axis=1)
        raw += cmp
        if cmp[0]:
            happened.append([pins[i], pins[j]])
            numeric[i, j] = True
    runs = trail(rows, pos, same)
    assert (len(runs[0]) if runs else 0) == (int(longest[0]) + 1 if longest[0] else 0)
    d = dict(
        eligible=len(pairs),
        runs=runs,
        number_runs=trail(rows, pos, numeric),
        events=happened,
        repeats=repeats,
        headers={k: [W[t] for t in v] for k, v in zip(pins, seq)},
    )
    return trial, np.where(longest > 0, longest + 1, 0), raw, d


def main(src, folder, xhtml):
    D = documents(src, folder)
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    panels["archive"] = pages(load("archive-records.json.gz"), 4)
    keys0 = keys(9999, 190097, True) @ BAGS.T
    prev = load("placement-trials.json.gz")
    out = {}
    traces = {}
    trials = {}
    select = {}
    for group, books in panels.items():
        for tag in ["base", "tight"]:
            rng = np.random.default_rng(231077)
            name = group + "/" + tag
            chart = {
                k: r
                for k, tr in books.items()
                if (r := book(D, tr, rng, tag == "tight", keys0))
            }
            xs = sum(t[0] for t in chart.values())
            n = sum(t[-1]["eligible"] for t in chart.values())
            data = {q: metric(z) for q, z in zip(COLUMNS, xs.T)}
            trials[name] = np.round(xs, 10).tolist()
            if tag == "base":
                assert (
                    np.max(
                        abs(
                            xs[:, 3]
                            + xs[:, 4]
                            - np.array(prev[group]["spelling"])[:, 0]
                        )
                    )
                    < 1e-8
                )
                runs = np.max([t[1] for t in chart.values()], axis=0)
                extra = sum(t[2] for t in chart.values())
                data["longest"] = metric(runs.astype(float))
                data["changed_number"] = metric(extra.astype(float))
                trials[name + "/additional"] = [runs.tolist(), extra.tolist()]
            out[name] = dict(eligible=n, test=data)
            traces[name] = {k: x[-1] for k, x in chart.items()}
            if group in ("aqa", "archive"):
                for key in (
                    ["dice_same", "dice_partial"]
                    if tag == "base"
                    else ["same", "dice_partial"]
                ):
                    select[name + "/" + key] = data[key]["p"]
            print(
                name,
                n,
                [
                    (k, round(x["observed"], 2), round(x["null"], 2), x["p"])
                    for k, x in data.items()
                    if k != "remaining"
                ],
                flush=True,
            )
    out["holm"] = holm(select)
    print(out["holm"])
    save("openings.json", out)
    save("openings-trials.json.gz", dict(columns=COLUMNS, trials=trials))
    save("openings-records.json.gz", traces)


if __name__ == "__main__":
    main(*sys.argv[1:])
