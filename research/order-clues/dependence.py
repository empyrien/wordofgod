"""After scoring, check reuse across tested passages, ignoring paragraph breaks."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json, sys
from difflib import SequenceMatcher
from stage import read
from other_endings import summary, first
from cadence import PRIOR

PAIR = ["BH03456", "BH04148"]


def sets(words, k=5):
    return {tuple(words[j : j + k]) for j in range(len(words) - k + 1)}


def direct(a, b):
    p = SequenceMatcher(None, a, b, autojunk=False)
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return dict(
        words=[len(a), len(b)],
        common_prefix=n,
        aligned=sum(m.size for m in p.get_matching_blocks()),
        longest=p.find_longest_match().size,
        similarity=p.ratio(),
    )


def pairs(texts):
    shingles = {k: sets(v) for k, v in texts.items()}
    out = []
    for a, b in combinations(sorted(shingles), 2):
        n = min(len(shingles[a]), len(shingles[b]))
        if not n:
            continue
        m = len(shingles[a] & shingles[b])
        if 5 * m >= 3 * n:
            out.append(
                dict(
                    ids=[a, b], distinct_shared=m, shorter_unique=n, **direct(texts[a], texts[b])
                )
            )
    return out


def assign(texts, overlap, threshold):
    d = {k: k for k in texts}
    for e in overlap:
        if 100 * e["distinct_shared"] < threshold * e["shorter_unique"]:
            continue
        a, b = e["ids"]
        higher, lower = max(d[a], d[b]), min(d[a], d[b])
        d = {k: (lower if v == higher else v) for k, v in d.items()}
    return d


def get(cache, forecasts):
    allrows = [r for r in forecasts["actual"] if r[0].startswith("BH") and r[5].endswith("-172")]
    selected = set(PAIR) | PRIOR | {r[0] for r in allrows}
    t = defaultdict(list)
    # A one-token number marks the blank. Exclude any five-gram touching it.
    masked = defaultdict(list)
    skip = defaultdict(set)
    for k, n, j, *_ in allrows:
        skip[k, n].add(j)
    for k, n, s in read(cache):
        if k not in selected:
            continue
        w = s.split()
        t[k].extend(w)
        for j in skip[k, n]:
            w[j - 1] = k + "#" + str(n) + "#" + str(j)
        masked[k].extend(w)
    assert set(t) == selected
    # Distinct placeholders do not contribute to cross-work intersection.
    overlap = pairs(t)
    blank = pairs(masked)
    out = dict(
        known_pair=direct(*(t[k] for k in PAIR)),
        works=len(t),
        both_forms=sorted(
            set.intersection(
                *[{r[0] for r in allrows if r[5] == test} for test in ["2-172", "3-172"]]
            )
        ),
        overlap=overlap,
        masked=blank,
        results={},
    )
    for test in ["2-172", "3-172"]:
        rows = first([r for r in allrows if r[5] == test], lambda r: r[0])
        results = {"other_cues": summary([r for r in rows if r[3] not in ("البيان", "الاوهام")])}
        for label, edges in [("full", overlap), ("masked", blank)]:
            for threshold in [60, 80]:
                keys = assign(t, edges, threshold)
                prior = {keys[k] for k in PRIOR}
                rem = [r for r in rows if keys[r[0]] not in prior]
                rr = first(rem, lambda r: keys[r[0]])
                results[label + str(threshold)] = summary(rr)
        out["results"][test] = results
    return out


if __name__ == "__main__":
    cache, forecasts, dest = sys.argv[1:]
    data = get(cache, json.loads(Path(forecasts).read_bytes()))
    Path(dest).write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    for test, by in data["results"].items():
        print(test, [(k, v["n"], v["correct"], v["strongest"]) for k, v in by.items()])
    print(data["both_forms"], len(data["overlap"]), len(data["masked"]))
