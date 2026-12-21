"""Specified follow-up of the four-word overlap and longer readings."""

from materials import documents, family, load, save, val, holm, cache, tokens
from by_name import grouped, literal, locate, ranks, measure, frame_hash
from language import fit, packet, nearby, compare
from refrain_factor import keys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import permutations
import numpy as np
import sys


def signature(d):
    return any(
        "".join(w[0] for w in d.paragraphs[p][:6]).startswith(("خادم", "الخادم"))
        for p in sorted(d.paragraphs)[-2:]
    )


def contiguous(src, w):
    # Complete PI paragraph boundaries only. Do not move between independent records.
    query = [tuple(w[i : i + s]) for s in [2, 3, 4] for i in range(5 - s)]
    index = defaultdict(list)
    for q in query:
        index[q[0]].append(q)
    counts = {q: Counter() for q in query}
    refs = {q: [] for q in query}
    for k, p, t in cache(src):
        if k[:2] not in ("BB", "BH"):
            continue
        words = tokens(t)
        for j, z in enumerate(words):
            for q in index.get(z, ()):
                if words[j : j + len(q)] == q:
                    counts[q][k[:2]] += 1
                    refs[q].append([k, p, j + 1])
    return {
        " ".join(q): dict(
            total=sum(counts[q].values()),
            tokens=counts[q],
            first=refs[q][:6],
            representatives=len({family(k) for k, _, _ in refs[q]}),
        )
        for q in query
    }


def pool(D, specs, case):
    all_groups = grouped(D)
    out = {}
    for k, f in specs.items():
        items = all_groups.get(tuple(f), [])
        nums = [sum(map(val, D[a].runs[j].titles)) for a, j in items]
        keep = literal(items, nums)
        q = locate(D, items, keep, f[1])
        out[k] = dict(size=len(q), loci=[x[:-1] for x in q[:6]])
        if k == case:
            out[k].update(
                first_six=[[nums[i], *x] for x, i in zip(q, keep)][:6],
                all_four_in_order=any(
                    [x[0] for x in q[j : j + 4]]
                    == ["BH03701", "BH10491", "BH02399", "BH01829"]
                    for j in range(len(q) - 3)
                ),
            )
    return dict(n=len(D), rows=out)


def audit(src, D, select, models, orig):
    first = load("names-readings.json")["items"]["7D9EB2"]
    target = first["case"]
    w = first["text"].split()[:4]
    assert w == "يعطي من تمسك ويعرض".split()
    count = contiguous(src, w)
    smaller = compare(models, w)
    order = list(permutations(w))
    assert len(set(order)) == 24
    pools = {}
    for label, test in [
        ("split", lambda d: d.part in {"explore", "reserve"}),
        ("training_added", lambda d: d.part != "outside"),
        ("all_main", lambda d: family(d.k) == d.k and not d.marked),
    ]:
        chosen = {k: d for k, d in D.items() if test(d)}
        for mode in ("all", "filtered"):
            now = (
                chosen
                if mode == "all"
                else {k: d for k, d in chosen.items() if not signature(d)}
            )
            score = pool(now, select, target)
            score["retained"] = sum(
                a["loci"] == orig[k] for k, a in score["rows"].items()
            )
            pools[label + "/" + mode] = score
            print(
                label,
                mode,
                score["retained"],
                score["rows"][target]["first_six"],
                flush=True,
            )
    part = {k: d for k, d in D.items() if d.part == "reserve"}
    f = select[target]
    items = grouped(part)[tuple(f)]
    nums = [sum(map(val, part[k].runs[j].titles)) for k, j in items]
    rows = []
    for i in sorted(range(len(items)), key=lambda i: nums[i]):
        k, j = items[i]
        if nums[i] in (541, 546, 579, 599, 655, 671, 792):
            rows.append(
                dict(
                    titles=part[k].runs[j].titles,
                    rank=nums[i],
                    locus=part[k].at(j, f[1]),
                    signature=signature(part[k]),
                )
            )
    assert sum(r["rank"] == 655 for r in rows) == 6
    print(
        "655",
        [(r["locus"][0], r["locus"][-1]) for r in rows if r["rank"] == 655],
        count,
        smaller,
        flush=True,
    )
    return dict(
        target=target, diagnosis=smaller, occurrences=count, records=rows, pools=pools
    )


def longer(D, models, alphabet, original, extra, part):
    high = np.full(len(alphabet), -(10**10), np.int64)
    selected = {}
    for f, items in grouped(D).items():
        key = frame_hash(f)
        if len(items) < 12 and key != extra:
            continue
        a = ranks(D, items, alphabet)
        if a is None:
            continue
        order, n = a
        if max(n) >= 12:
            score, _ = measure(D, items, f[1], order, n, models, 12)
            hit = n >= 12
            high[hit] = np.maximum(high[hit], score[hit])
        if n[0] < 12 and key != extra:
            continue
        selected[key] = (
            int(score[0]) if n[0] >= 12 else None,
            f,
            items,
            order[0, : min(12, n[0])].tolist(),
        )
    highest = min(k for k, v in selected.items() if v[0] == high[0])
    assert np.all(high > -(10**10)) and int(high[0]) == selected[highest][0]
    cases = {}
    examples = []
    for k, (score, f, items, idx) in sorted(selected.items()):
        if k not in original and k != highest:
            continue
        q = locate(D, items, idx, f[1])
        c = compare(models, [x[-1] for x in q])
        if len(q) == 12:
            assert c["raw"] == score
        else:
            assert k == extra and len(q) == 11
        if k in original:
            assert [x[:-1] for x in q[:6]] == original[k]
        shuffled = [
            q[j + i - 1] for j in [0, 6] for i in (3, 1, 5, 2, 6, 4) if j + i <= len(q)
        ]
        adj = [
            D[a].at(j, 2 * f[1]) or D[a].at(j, -f[1])
            for a, j in (items[i] for i in idx)
        ]
        if not all(adj):
            adj = q[::-1]
            role = "reversed"
        else:
            role = "neighbor"
        for r, loc in [
            ("ordered", q),
            ("shuffled", shuffled),
            (role, adj),
            ("prose", nearby(D, q, len(q))),
        ]:
            examples.append((part + "/" + k, r, loc))
        cases[k] = dict(earlier=k in original, same=c, comparison=role, frame=f)
    res = dict(
        highest=highest,
        value=int(high[0]),
        tail=float(np.mean(high >= high[0])),
        count=sum(s[0] is not None for s in selected.values()),
        cases=cases,
    )
    save("continuation-" + part + "-trials.json.gz", high.tolist())
    print(part, res["value"], res["tail"], res["count"], len(cases), flush=True)
    return res, examples


def main(src, abpath, folder, work):
    D = documents(src, folder)
    models, _ = fit(src, abpath, folder)
    study = load("names.json")
    selected, orig = {}, {}
    for part in ["explore", "reserve"]:
        selected[part] = {}
        orig[part] = {}
        for r in load("names-" + part + "-locations.json.gz"):
            if r["id"] in study[part]["cases"]:
                selected[part][r["id"]] = r["frame"]
                orig[part][r["id"]] = r["locations"][:6]
    # The same frame could be selected independently in both splits.
    assert not set(orig["explore"]).intersection(orig["reserve"])
    check = audit(
        src,
        D,
        {**selected["explore"], **selected["reserve"]},
        models,
        {**orig["explore"], **orig["reserve"]},
    )
    save("survival.json", check)
    alph = keys(9999, 181216, True)
    answers = {}
    rows = []
    p = {}
    for part in ["explore", "reserve"]:
        result, q = longer(
            {k: d for k, d in D.items() if d.part == part},
            models,
            alph,
            orig[part],
            check["target"] if part == "reserve" else None,
            part,
        )
        rows += q
        answers[part] = result
        p[part] = result["tail"]
    answers["holm"] = holm(p)
    answers["blind"] = packet(Path(work), "long", rows, 302189)
    save("continuation.json", answers)


if __name__ == "__main__":
    main(*sys.argv[1:])
