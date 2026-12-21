"""Q 112.3 as equal letter bags. See balanced-verse-plan.md.
Each word boundary tested once. Optional waw boundaries only add locations.
"""

from collections import Counter, defaultdict
from itertools import accumulate
from hashlib import sha256
import sys
from kawthar import load
from positions import val
from partners import ab
from end361 import panels
from number_lookup import write

TARGET = "لميلدولميولد"
MID = "لميلدو"
BAG = sorted(MID)
assert val(MID) == 120 and sorted(TARGET[6:]) == BAG


def bag(a):
    return "".join(sorted(a))


def moves(x, y):
    # A moved character from position i can be re-inserted at j precisely
    # when those equal characters can be removed leaving equal strings.
    return [
        [i + 1, j + 1, c]
        for i, c in enumerate(x)
        for j, d in enumerate(y)
        if i != j and c == d and (x[:i] + x[i + 1 :]) == (y[:j] + y[j + 1 :])
    ]


def facts(t):
    if len(t) % 2:
        return []
    m = len(t) // 2
    a, b = t[:m], t[m:]
    result = ["even"]
    if a == b:
        return result + ["identical"]
    result.append("different")
    eq = val(a) == val(b) > 0
    if eq:
        result.append("sum")
    elif val(a) > 0 and val(b) > 0 and abs(val(a) - val(b)) <= 5:
        result.append("sum_near5")
    if a[:3] == b[:3]:
        result.append("prefix")
    if sorted(a) != sorted(b):
        return result
    result.append("bag")
    mv = moves(a, b)
    if mv:
        result.append("move")
    if a[:3] == b[:3]:
        result.append("bag_prefix")
        if mv:
            result.append("move_prefix")
        if any(c == "و" for _, _, c in mv):
            result.append("waw_prefix")
    return result


def compare(items):
    hist = defaultdict(Counter)
    hits = defaultdict(list)
    for loc, w in items:
        t = "".join(w)
        labels = facts(t)
        for key in (
            "all",
            "length12" if len(t) == 12 else None,
            "length_at_least12" if len(t) >= 12 else None,
        ):
            if key is None:
                continue
            hist[key].update(["eligible"] + labels)
        for flag in ("bag", "identical", "sum"):
            if flag in labels:
                hits[flag].append([loc, len(t)])
    return dict(counts=hist, hits=hits)


def verse_windows(q):
    # Whole words within each verse, including optional breaks immediately after
    # initial waw. Keep only coordinates and values. Each start is counted once.
    tests = defaultdict(Counter)
    examples = defaultdict(list)
    for ref, words in q.items():
        s = "".join(words)
        base = set(accumulate(map(len, words), initial=0))
        inc = base | {i + 1 for i in base if i < len(s) and s[i] == "و"}
        for mode, b in (("word", base), ("waw", inc), ("letter", range(len(s) + 1))):
            for i in sorted(b):
                if i + 6 not in b:
                    continue
                a = s[i : i + 6]
                counts = tests[mode]
                counts["six"] += 1
                if val(a) == 120:
                    counts["sum"] += 1
                if sorted(a) == BAG:
                    counts["same"] += 1
                    examples[mode].append([ref, i + 1])
    return dict(counts=tests, locations=examples)


def inside():
    return {
        n: [
            [i + 1, TARGET[i : i + n], val(TARGET[i : i + n])] for i in range(len(TARGET) + 1 - n)
        ]
        for n in range(1, len(TARGET) + 1)
    }


def chapter(q):
    assert "".join(q["112.3"]) == TARGET
    keys = list(q)
    adj = [(k, v, q[k] + q[v]) for k, v in zip(keys, keys[1:])]
    return {
        "individual": compare(q.items()),
        "pairs_within": compare(
            ([k, v], w) for k, v, w in adj if k.split(".")[0] == v.split(".")[0]
        ),
        "pairs_across": compare(
            ([k, v], w) for k, v, w in adj if k.split(".")[0] != v.split(".")[0]
        ),
        "six": verse_windows(q),
        "halves": {
            j: dict(
                same=bag(TARGET[:j]) == bag(TARGET[j:]),
                left=val(TARGET[:j]),
                right=val(TARGET[j:]),
            )
            for j in range(1, len(TARGET))
        },
        "moves": moves(TARGET[:6], TARGET[6:]),
    }


def line():
    return {
        "counts": Counter(),
        "cases": defaultdict(list),
        "types": defaultdict(Counter),
        "flags": Counter(),
    }


def sample(rec, type_, loc, a, b=None):
    s = a + (b or "")
    key = sha256(s.encode()).hexdigest()[:15]
    if not rec["types"][type_][key] and len(rec["cases"][type_]) < 200:
        rec["cases"][type_].append([*loc, key])
    rec["types"][type_][key] += 1


def window(w, k, p, stats):
    t = "".join(w)
    if len(t) < 6:
        return
    base = set(accumulate(map(len, w), initial=0))
    inc = base | {i + 1 for i in base if i < len(t) and t[i] == "و"}
    seq = list(accumulate((ab.get(c, -100000) for c in t), initial=0))
    for i in sorted(inc):
        one = i in base
        for n in (6, 5, 7):
            mid = i + n
            if n == 6 and mid in inc:
                rec = stats[6][int(not (one and mid in base))]
                ct = rec["counts"]
                ct["half"] += 1
                if seq[mid] - seq[i] == 120:
                    ct["half120"] += 1
                    a = t[i:mid]
                    if sorted(a) == BAG:
                        ct["halfbag"] += 1
                        sample(rec, "halfbag", (k, p, i + 1), a)
            last = mid + n
            if last not in inc:
                continue
            rec = stats[n][int(not (one and last in base))]
            ct = rec["counts"]
            ct["windows"] += 1
            x = seq[mid] - seq[i]
            y = seq[last] - seq[mid]
            if x <= 0 or y <= 0:
                ct["unvalued"] += 1
                continue
            if x != y:
                if abs(x - y) <= 5:
                    ct["near5"] += 1
                if max(abs(x - 120), abs(y - 120)) <= 5:
                    ct["near120"] += 1
                continue
            a, b = t[i:mid], t[mid:last]
            ct["sum_including_identity"] += 1
            if x == 120:
                ct["both120"] += 1
            if a == b:
                ct["identical"] += 1
                continue
            ct["sum"] += 1
            if x == 120:
                sample(rec, "twice120", (k, p, i + 1), a, b)
            if sorted(a) != sorted(b):
                continue
            ct["different_bag"] += 1
            if x == 120:
                ct["different_bag120"] += 1
            if a[:3] != b[:3]:
                continue
            ct["bag_prefix"] += 1
            mv = moves(a, b)
            if not mv:
                continue
            ct["move_prefix"] += 1
            sample(rec, "move_prefix", (k, p, i + 1), a, b)
            if a + b == TARGET:
                ct["verbatim"] += 1
            elif sorted(a) == BAG:
                sample(rec, "other_same_bag", (k, p, i + 1), a, b)
            if not any(c == "و" for _, _, c in mv):
                continue
            ct["waw_prefix"] += 1
            if a + b == TARGET:
                continue
            sample(rec, "waw_other", (k, p, i + 1), a, b)
            rec["flags"]["boundary_after_first"] += int(mid in base)
            rec["flags"]["waw_is_last"] += int(a.endswith("و"))
            rec["flags"]["reverse_quote"] += int(a + b == (TARGET[6:] + TARGET[:6]))
            rec["flags"]["other"] += 1


def windows(rows):
    grouped = defaultdict(lambda: {n: [line(), line()] for n in (5, 6, 7)})
    for k, p, w in rows:
        window(w, k, p, grouped[k[:2]])
    for item in grouped.values():
        for n, arr in item.items():
            for data in arr:
                counts = data.pop("types")
                data["type_counts"] = {
                    key: [sum(v.values()), len(v), max(v.values())] for key, v in counts.items()
                }
    return grouped


def run(s, u, f, *paths):
    assert moves(TARGET[:6], TARGET[6:]) == [[6, 4, "و"]]
    assert "bag" in facts("اببباب") and "bag" not in facts("اببابا")
    assert "move_prefix" in facts(TARGET)
    assert "bag" not in facts(MID * 2)
    out = {
        "note": "Different halves only except where marked. Bag is identical letters in any order. Prefix requires same three initial letters. Window controls by half length 5, 6 and 7. First bin uses whole words. Second bin adds only the extra outer endpoints available by splitting after first waw. Paragraph bounded, no boundary constraint at midpoint. Each example has work, paragraph, first normalized letter (1 based), hash. Only first representatives of up to 200 distinct strings per label. Type counts are positions, distinct strings, maximum frequency. A waw may belong to the spelling of a word.",
        "inside": inside(),
    }
    for k, x, y in (("simple", s, f), ("uthmani", u, u)):
        q, _ = load(x, y, k)
        out[k] = chapter(q)
        out[k]["windows"] = windows((k[:2] + tag, 1, w) for tag, w in q.items())[k[:2]]
    if paths:
        out["inventory"] = windows(panels(*paths))
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:-1]), sys.argv[-1])
