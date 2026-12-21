"""Forecast written words after an Arabic address using just the preceding ending."""

from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from math import comb
from pathlib import Path
from hashlib import sha256
import json, sys

from stage import read

PRIOR = set(
    "BH01093 BH00102 BH00703 BH11375 BH03102 BH02851 BH08015 BH09960 BH03589 BH01826 BH02581".split()
)
NAMES = {"ام": "العلام", "ان": "المنان"}
LEAD = ["المقتدر", "العزيز"]


def all_slots(cache):
    for k, n, t in read(cache):
        if k in PRIOR or "انك انت " not in t:
            continue
        w = t.split()
        for j in range(1, len(w) - 4):
            if w[j] not in ("انك", "وانك") or w[j + 1] != "انت":
                continue
            q = j - 1
            if w[q] == "و":
                q -= 1
            if q < 0:
                continue
            yield (k, n, j + 3), w[q], w[j], w[j + 2 : j + 5]


def qualify(a):
    return len(a) > 2 and a.startswith("ال")


def choose(cue, lead):
    if not all(map(qualify, lead)):
        return None, None
    return "A" if lead == LEAD else "B", NAMES.get(cue[-2:])


def training(cache):
    seen = defaultdict(set)
    source = defaultdict(lambda: defaultdict(Counter))
    for (k, n, j), cue, _, words in all_slots(cache):
        if k.startswith("BH") and int(k[-1]) > 4:
            continue
        s = k[:2]
        seen[s].add(cue)
        for r in range(3):
            if len(cue) >= r:
                source[s][cue[-r:] if r else ""][" ".join(words)] += 1
    models = {
        s: {f: min(c, key=lambda v: (-c[v], v)) for f, c in d.items()} for s, d in source.items()
    }
    freq = {s: sum(d[""].values()) for s, d in source.items()}
    return models, seen, freq


def prefix(cue, r, m):
    return m.get(cue[-r:], m[""]) if len(cue) >= r else m[""]


def calls(cache):
    models, seen, freq = training(cache)
    out = {
        "training": freq,
        "forecasts": [],
        "fixed": [],
        "eligible": Counter(),
        "excluded": sorted(PRIOR),
    }
    for (k, n, j), cue, addr, words in all_slots(cache):
        a = k[:2]
        out["eligible"][a + "-all"] += 1
        lead = words[:2]
        group, pred = choose(cue, lead)
        if group:
            out["eligible"][a + group] += 1
        if pred:
            out["fixed"].append([k, n, j + 2, cue, addr, *lead, group, pred])
        if a != "BH" or k[-1] in "01234":
            continue
        # The whole triple and everything following it are excluded from these features.
        out["forecasts"].append(
            [
                k,
                n,
                j,
                cue,
                addr,
                cue in seen["BH"],
                cue in seen["BB"],
                models["BH"][""],
                prefix(cue, 1, models["BH"]),
                prefix(cue, 2, models["BH"]),
                prefix(cue, 2, models["BB"]),
            ]
        )
    return out


def raw(obj):
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode()


def seal(out):
    keys = ["frequency", "one", "two", "bab"]
    return dict(
        training=out["training"],
        eligible=out["eligible"],
        excluded=out["excluded"],
        complete_sha256=sha256(raw(out)).hexdigest(),
        forecast_count=len(out["forecasts"]),
        fixed=out["fixed"],
        triples={k: Counter(t[j + 7] for t in out["forecasts"]) for j, k in enumerate(keys)},
    )


# Exact randomization. Among outcomes of type A, B, or other, assign
# 'a' labels of type A and the rest B. An outcome outside A/B never scores.
@lru_cache(None)
def distribution(A, B, other, a):
    table = Counter()
    for i in range(max(a - B - other, 0), min(A, a) + 1):
        for j in range(max(a - i - other, 0), min(B, a - i) + 1):
            table[i + B - j] += comb(A, i) * comb(B, j) * comb(other, a - i - j)
    assert sum(table.values()) == comb(A + B + other, a)
    return table


def exact(groups, observed):
    z = {0: 1}
    for g in groups:
        labels = Counter(u[-2] for u in g)
        outcomes = Counter(u[-1] for u in g)
        a, b = [outcomes[v] for v in NAMES.values()]
        sub = distribution(a, b, len(g) - a - b, labels[NAMES["ام"]])
        copy = Counter()
        for m, c in z.items():
            for n, d in sub.items():
                copy[m + n] += c * d
        z = copy
    tail = sum(c for n, c in z.items() if n >= observed)
    return Fraction(tail, sum(z.values()))


def first(rows, key):
    d = {}
    for r in rows:
        d.setdefault(key(r), r)
    return list(d.values())


def diagnostic(rows, formula=False):
    correct = sum(t[-1] == t[-2] for t in rows)
    actual = Counter(t[-1] for t in rows)
    out = dict(
        n=len(rows),
        works=len({t[0] for t in rows}),
        cue_types=len({t[3] for t in rows}),
        lead_types=len({tuple(t[5:7]) for t in rows}),
        forecast=Counter(t[-2] for t in rows),
        correct=correct,
        best_constant=max(actual.values(), default=0),
        names={t: actual[t] for t in NAMES.values()},
        confusion={v: Counter(r[-1] for r in rows if r[-2] == v) for v in NAMES.values()},
    )
    if formula:
        by_lead = defaultdict(list)
        for t in rows:
            by_lead[tuple(t[5:7])].append(t)
        p = exact([rows], correct)
        q = exact(by_lead.values(), correct)
        out.update(tail=float(p), conditional=float(q), ratio=str(p), conditional_ratio=str(q))
    return out


def fixed(records):
    results = {}
    for author in ("BH", "BB"):
        trials = {}
        for g in ["A", "B", "AB"]:
            rr = sorted([r for r in records if r[0][:2] == author and r[-3] in g])
            wk = first(rr, lambda r: r[0])
            distinct = first(wk, lambda r: tuple(r[3:7]))  # cue, address (+ انت), both lead words
            trials[g] = dict(
                all=diagnostic(rr),
                first=diagnostic(wk, True),
                distinct_inputs=diagnostic(distinct, True),
                choice_only=diagnostic([t for t in wk if t[-1] in NAMES.values()], True),
            )
        results[author] = trials
    current = 0
    for i, g in enumerate(sorted("AB", key=lambda g: results["BH"][g]["first"]["tail"])):
        v = results["BH"][g]["first"]
        current = max(current, min(1, (2 - i) * v["tail"]))
        v["holm"] = current
    return results


def benchmark(records):
    z = {}
    for label, s in (
        ("all", records),
        ("novel_cue", [x for x in records if not x[5]]),
        ("new_to_bab", [x for x in records if not x[6]]),
    ):
        summary = {}
        for unit, values in (("every", s), ("per_work", first(s, lambda t: t[0]))):
            scores = {}
            for j, name in enumerate(["frequency", "one", "two", "bab"]):
                hits = Counter()
                by = Counter()
                for row in values:
                    ans = row[-1].split()
                    call = row[7 + j].split()
                    ok = ans == call
                    when = row[3]
                    base = row[7].split()
                    hits["complete"] += int(ok)
                    hits["first_two"] += int(ans[:2] == call[:2])
                    hits["last"] += int(ans[-1] == call[-1])
                    hits["miss_but_same_last_two_letters_as_prediction"] += int(
                        not ok and ans[-1][-2:] == call[-1][-2:]
                    )
                    hits["miss_but_echo_cue"] += int(
                        not ok and len(when) >= 2 and ans[-1][-2:] == when[-2:]
                    )
                    hits["gain"] += int(ok and ans != base)
                    hits["loss"] += int(not ok and ans == base)
                    by[" ".join(call)] += int(ok)
                scores[name] = dict(hits=hits, by_triple={t: i for t, i in by.items() if i})
            summary[unit] = dict(n=len(values), works=len({t[0] for t in values}), methods=scores)
        z[label] = summary
    return z


def score(cache, pred):
    assert raw(pred) == raw(calls(cache))
    answers = {pos: " ".join(w) for pos, _, _, w in all_slots(cache)}
    detail = [r + [answers[(r[0], r[1], r[2] - 2)].split()[-1]] for r in pred["fixed"]]
    allrows = [r + [answers[tuple(r[:3])]] for r in pred["forecasts"]]
    allrows.sort()
    return dict(forced=fixed(detail), locations=detail, unconstrained=benchmark(allrows))


if __name__ == "__main__":
    task, cache, secret, dest = sys.argv[1:5]
    if task == "call":
        p = calls(cache)
        Path(secret).write_bytes(raw(p))
        data = seal(p)
        print(data["eligible"], data["forecast_count"], len(data["fixed"]))
    elif task == "score":
        f = json.loads(Path(secret).read_bytes())
        data = score(cache, f)
        for a, z in data["forced"].items():
            for k, v in z.items():
                d = v["first"]
                print(a, k, d["n"], d["correct"], d["best_constant"], d["tail"])
    else:
        raise ValueError(task)
    Path(dest).write_text(
        json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf8"
    )
