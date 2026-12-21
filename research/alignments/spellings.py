"""Count the two written forms, withholding the passages that motivated the question."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys
from sentences import FILES, get, tag, normalize, save
from materials import family, tokens, load, stable
from number_words import all_original

SHORT = "شئ"
LONG = "شيء"
KEYS = (SHORT, LONG)
VARIANTS = (*KEYS, "شي", "شيئ", "شء", "شئء")
HEADS = {"كل", "وكل", "فكل", "بكل", "لكل"}
PREFIXES = ("", "و", "ف", "ب", "ل")
ATTACHED = {p + v: (p, v) for p in HEADS for v in VARIANTS}
NOUN = {p + v: v for p in PREFIXES for v in VARIANTS}


def find(ws):
    for i, w in enumerate(ws):
        if "ش" not in w:
            continue
        if w in ATTACHED:
            p, v = ATTACHED[w]
            yield i, i + 1, p, v
        elif i and ws[i - 1] in HEADS and w in VARIANTS:
            yield i - 1, i + 1, ws[i - 1], w
        elif w in NOUN:
            yield i, i + 1, None, NOUN[w]


def check():
    for p in sorted(HEADS):
        for v in VARIANTS:
            assert list(find([p, v])) == [(0, 2, p, v)]
            assert list(find([p + v])) == [(0, 1, p, v)]
    assert list(find(["شيء", "كلشئ", "كل", "شي"])) == [
        (0, 1, None, LONG),
        (1, 2, "كل", SHORT),
        (2, 4, "كل", "شي"),
    ]
    assert list(find(["اكله", "كلشئه", "كله", "كشيء"])) == []
    assert normalize("كلّ شىء کُلّ شئ كلّ شيء") == "كل شيء كل شئ كل شيء"


def counters():
    return {k: Counter() for k in ("noun", "kull", "separate", "joined")}


def increment(data, p, v, w):
    data["noun"][v] += 1
    if p:
        data["kull"][v] += 1
        data["separate" if w == 2 else "joined"][v] += 1


def majority(c):
    a, b = (c[v] for v in KEYS)
    return None if a == b else SHORT if a > b else LONG


def derive(data):
    small = {k: [data[k][v] for v in KEYS] for k in ("kull", "noun")}
    return {
        **small,
        "primary": majority(data["kull"]),
        "backoff": majority(data["kull"]) or majority(data["noun"]),
    }


def targets(out):
    focused = {}
    for r in load(out / "variant-gaps.json")["near"]:
        if not r["same_folded"]:
            continue
        for k, n, ws in zip(r["ids"], r["paragraphs"], r["words"]):
            for _, _, p, v in find(ws):
                if p and v in KEYS:
                    focused[k, n, v] = True
    return sorted(focused)


def read_inventory(folder, marked):
    groups = defaultdict(counters)
    units = defaultdict(counters)
    outside = defaultdict(counters)
    bypar = defaultdict(counters)
    rows = []
    for k, n, raw in all_original(folder):
        t = normalize(raw)
        if "ش" not in t:
            continue
        ws = tokens(t)
        for u, v, head, form in find(ws):
            for item in [
                groups[k[:2]],
                units[k],
                bypar[k, n],
                groups[k[:2] + ("_marked" if (k, n) in marked else "_elsewhere")],
            ]:
                increment(item, head, form, v - u)
            if (k, n) not in marked:
                increment(outside[k], head, form, v - u)
            if head and form in KEYS and k[:2] != "AB":
                rows.append(
                    (k, n, u + 1, form, head, ws[max(0, u - 5) : u], ws[v : v + 5])
                )
    return groups, units, outside, bypar, rows


def subtract(record, k, pars, table):
    return {
        j: h - sum((table[k, n][j] for n in pars), Counter()) for j, h in record.items()
    }


def context_runs(rows, d, marked, seen_records, units, pars):
    groups = defaultdict(list)
    for k, n, i, v, p, b, a in rows:
        if min(len(b), len(a)) >= d:
            groups[(b[-d:], p, a[:d])].append((k, n, i, v))
    metadata = Counter()
    events = []
    counts = defaultdict(Counter)
    for key, g in groups.items():
        papers = sorted(set(k for k, _, _, _ in g))
        if len(papers) < 2:
            continue
        per = defaultdict(set)
        for k, n, i, v in g:
            per[k].add(n)
        hints = {k: derive(subtract(units[k], k, per[k], pars)) for k in papers}
        states = defaultdict(set)
        for (a, n, _, x), (b, m, _, y) in combinations(sorted(g), 2):
            if a == b:
                continue
            kind = a[:2] + "-" + b[:2]
            kin = family(a) == family(b)
            rel = "same" if x == y else ("short_long" if x == SHORT else "long_short")
            selections = ["all"]
            if (a, n) not in marked and (b, m) not in marked:
                selections.append("outside_paragraphs")
            if a not in seen_records and b not in seen_records:
                selections.append("outside_records")
            for keep in selections:
                states[kind + "/" + keep + "/any"].add(rel)
                if not kin:
                    states[kind + "/" + keep + "/other"].add(rel)
        for panel, modes in states.items():
            counts[panel][",".join(sorted(modes))] += 1
        relevant = any(q.startswith("BB-BH/") for q in states)
        metadata["with_two_records"] += 1
        metadata["both_authors"] += int(relevant)
        if relevant:
            events.append(
                dict(
                    context=stable(" ".join((*key[0], key[1], *key[2]))),
                    instances=g,
                    forecasts=hints,
                    states={k: sorted(x) for k, x in states.items()},
                )
            )
    samples = defaultdict(dict)
    for case in events:
        for k, n, i, actual in case["instances"]:
            status = "marked" if (k, n) in marked else "outside"
            for mode in ["primary", "backoff"]:
                answer = case["forecasts"][k][mode]
                vote = (
                    "abstained"
                    if answer is None
                    else ("right" if answer == actual else "wrong")
                )
                samples[mode + "_" + status][k, n, i] = vote
    return dict(
        distinct=len(groups),
        summary=metadata,
        counts=counts,
        forecasts={k: Counter(x.values()) for k, x in samples.items()},
        cross=events,
    )


def editions(folder):
    results = {}
    for edition in FILES:
        counts = counters()
        for para in get(folder, edition).iter():
            if tag(para) != "p":
                continue
            for i, j, p, v in find(tokens(normalize("".join(para.itertext())))):
                increment(counts, p, v, j - i)
        results[edition] = counts
    return results


def main(collection, books, out):
    check()
    warnings = {
        (k, int(i))
        for k, i, _ in (
            r.split("\t") for r in (out / "overlap.tsv").read_text().splitlines()[1:]
        )
    }
    examples = targets(out)
    seen = {k for k, n, _ in examples}
    groups, units, outside, pars, rows = read_inventory(collection, warnings)
    calls = []
    for k in sorted(seen):
        obs = [(n, v) for h, n, v in examples if h == k]
        assert all(pars[k, n]["kull"][v] > 0 for n, v in obs)
        calls.append(
            dict(
                record=k, target=obs, total=derive(units[k]), outside=derive(outside[k])
            )
        )
    result = dict(
        counts=groups,
        targets=calls,
        books=editions(books),
        windows={d: context_runs(rows, d, warnings, seen, units, pars) for d in (5, 3)},
    )
    save(out / "spellings.json", result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
