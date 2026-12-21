"""Check the second-half forecast with exact cues and controls for neighbouring positions."""

from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys
from average_calls import run, ident, dump
from nine_frame import books, ORDER
from verify_100 import VERSE
from three_inserts import OMIT
from positions import val

LOCK = "f7e64e2db8ad7889e2b9cdc53d03d31881008636942cf17d8b064805665b7362"


def trials(w, cue, tail):
    # Both halves are two whole words. Limit the length, not the number of words.
    a = defaultdict(list)
    for j in range(len(w) - 1):
        p = (w[j], w[j + 1])
        if p in tail:
            a[p].append(j)
    for i in range(len(w) - 4):
        p = (w[i], w[i + 1])
        if p not in cue:
            continue
        for end in cue[p]:
            q = a.get(end)
            if not q:
                continue
            start = bisect_left(q, i + 3)
            for h in range(start, len(q)):
                j = q[h]
                if j - i > 178:
                    break
                yield i, j, p + end


def classify(w, i, j, off):
    m = off[j] - off[i + 2]
    if m > 176:
        return
    marks = ["all"]
    if m % 2 == 1 and m <= 171:
        marks.append("odd")
    z = w[i + 2 : j]
    if (
        w[i : i + 4] != w[i : i + 2] + w[j : j + 2]
        and w[j - 2 : j + 2] != w[i : i + 2] + w[j : j + 2]
    ):
        marks.append("no_copy")
    near = min(range(1, 20, 2), key=lambda c: abs(m - 9 * c))
    if abs(m - 9 * near) <= 5:
        marks.append("within5")
    if m % 2 == 1 and m <= 171 and "no_copy" in marks:
        marks.append("odd_no_copy")
    if m == 9 * near:
        marks.append("nine")
        cuts = set(off[i + 2 : j + 1])
        if all(off[i + 2] + 9 * h in cuts for h in range(near)):
            marks.append("nine_lines")
        if (
            len(z) == 2 * near
            and len(set(z[::2])) == 1
            and len(z[0]) == 5
            and all(len(t) == 4 and t.startswith("ن") for t in z[1::2])
        ):
            marks.append("exact")
    for width in (8, 10):
        if m % width == 0 and 1 <= m // width <= 19 and (m // width) % 2:
            marks.append("eight" if width == 8 else "ten")
    n = len(z) // 2
    if (
        len(z) == 2 * n
        and n % 2
        and n <= 19
        and all(len(t) == 4 and t.startswith("ن") for t in z[1::2])
    ):
        if all(len(t) == 5 or len(t) == 4 for t in z[::2]):
            stems = {t[1:] if len(t) == 5 and t.startswith("و") else t for t in z[::2]}
            if len(stems) == 1:
                marks.append("coordinated")
    return m, marks


def summary(k, at, i, j, w, off, mean, bb, bh, src, strict):
    span = classify(w, i, j, off)
    if not span:
        return
    m, marks = span
    whole = "".join(w[i : j + 2])
    assert len(whole) == 19 + m
    halfway = len(whole) // 2
    observed = whole[halfway : halfway + 3]
    endword = next(h for h in range(i, j + 2) if off[h + 1] > off[i] + halfway)
    part = w[endword]
    full = (
        off[endword] + 1 == off[i] + halfway and part == "ن" + observed and i + 2 <= endword < j
    )
    hits = [d for d in range(-4, 5) if mean and val(whole[halfway + d : halfway + d + 3]) == mean]
    adjacent = val(observed) - mean if mean else None
    z = w[i + 2 : j]
    # For an odd number of address/verb pairs the central VERB is the
    # second of the two central tokens. Keep unpaired strings separate.
    actual = z[len(z) // 2] if len(z) % 4 == 2 else None
    lone = z[len(z) // 2] if len(z) % 2 else None
    duplicate = (
        w[i : i + 4] == w[i : i + 2] + w[j : j + 2]
        and w[j - 2 : j + 2] == w[i : i + 2] + w[j : j + 2]
    )
    loc = [k, *at(i), *at(j + 1)]
    counters = Counter(n=1)
    if strict:
        counters["no_source_waw_cut"] += 1
    if duplicate:
        counters["double_quote"] += 1
    if at(i)[0] == at(j + 1)[0]:
        counters["one_paragraph"] += 1
    if full:
        counters["middle_suffix"] += 1
    if mean:
        counters["whole_mean"] += 1
        if full:
            counters["at_suffix"] += 1
        for offx in hits:
            counters[f"numeric_shift_{offx}"] += 1
        if adjacent in (-1, 1):
            counters[f"mean_shift_{adjacent}"] += 1
        if adjacent == 0 and full:
            counters["numeric_full"] += 1
        for label, words in [("BB", bb), ("BH", bh), ("union", sorted(set(bb + bh)))]:
            if len(words) != 1:
                continue
            counters[label + "_calls"] += 1
            if full and part == words[0]:
                counters[label + "_word"] += 1
            if actual == words[0]:
                counters[label + "_central_verb"] += 1
            if lone == words[0]:
                counters[label + "_central_token"] += 1
            if adjacent == 0 and words[0][1:] == observed:
                counters[label + "_string"] += 1
    report = None
    if (
        "nine_lines" in marks
        or "coordinated" in marks
        or (mean and abs(adjacent) <= 5)
        or hits
        or counters["BB_central_verb"]
        or counters["BH_central_verb"]
        or counters["BB_central_token"]
        or counters["BH_central_token"]
    ):
        report = dict(
            loc=loc,
            sources=src,
            marks=marks,
            inserted=m,
            mid_word=part,
            shifts=[[d, whole[halfway + d : halfway + d + 3]] for d in hits],
            near_middle=[
                v
                for a, v in enumerate(w[i : j + 2], i)
                if off[a] - off[i] <= halfway + 7 and off[a + 1] - off[i] > halfway - 6
            ],
            mid=observed,
            full=full,
            mean=mean,
            number=val(observed),
            central_action=actual,
            central_single_token=lone,
            seen=(part if full else None),
            strict=strict,
            bb=bb,
            bh=bh,
            copy=duplicate,
        )
    return counters, marks, report


def score(paths, simple, prior, forecasts):
    data, calls = run(paths[0], simple, prior)
    b = Path(forecasts).read_bytes()
    assert sha256(b).hexdigest() == LOCK
    import json

    assert calls["calls"] == [v[:5] + [[tuple(x) for x in v[-1]]] for v in json.loads(b)["calls"]]
    index = {a: v for a, *v in calls["calls"]}
    cue = defaultdict(list)
    tail = set()
    for w in sorted(data):
        cue[w[:2]].append(w[2:])
        tail.add(w[2:])
    report = {s: defaultdict(Counter) for s in (*ORDER, "known")}
    cases = []
    used = defaultdict(set)
    for k, w, at in books(paths):
        off = [0, *accumulate(map(len, w))]
        for i, j, orig in trials(w, cue, tail):
            wt, mean, bb, bh, src = index[ident(orig)]
            strict = any(not s[-1] for s in src)
            row = summary(k, at, i, j, w, off, mean, bb, bh, src, strict)
            if not row:
                continue
            counts, marks, r = row
            c = "known" if k in OMIT or " ".join(orig) == VERSE else k[:2]
            if r:
                cases.append(r)
            tags = ["total", *sorted({q[0] for q in src})]
            for tag in tags:
                for name in marks:
                    label = f"{tag}.{name}"
                    for typ in [label] + ([label + ".strict"] if strict else []):
                        report[c][typ].update(counts)
                        used[c, typ].add(orig)
    for (c, label), s in used.items():
        report[c][label]["sources"] = len(s)
    for c, runs in report.items():
        print(
            c,
            {
                x: [y["n"], y["BB_calls"], y["numeric_shift_0"], y["BB_word"]]
                for x, y in runs.items()
                if x
                in (
                    "total.odd",
                    "total.nine",
                    "total.exact",
                    "total.coordinated",
                    "total.nine_lines",
                    "verse.all",
                    "total.all",
                )
            },
        )
    assert report["known"]["total.exact"]["BB_word"] == 2
    return dict(scores=report, locations=cases)


if __name__ == "__main__":
    dump(score(sys.argv[1:4], *sys.argv[4:7]), sys.argv[7])
