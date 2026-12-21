"""Can literal orders be distinguished? Keep source and output text without inserting words."""

from collections import Counter, defaultdict
from itertools import zip_longest
import csv
import gzip
import json
import sys

from names import HERE, dump, write
from tables import norm, changes, take_ends
from rectangle import ABC
from sources import works
from connector import FAMILY

EXTRA_FAMILY = {"BH00113", "BH00426"}
N0 = 12


def normal(key):
    fam = FAMILY.get(key, key)
    return "Persian-Hidden-Words" if fam in {FAMILY.get(k, k) for k in EXTRA_FAMILY} else fam


def rows(name):
    path = HERE / name
    with (
        gzip.open(path, "rt", encoding="utf-8")
        if name.endswith(".gz")
        else path.open(encoding="utf-8")
    ) as f:
        return list(csv.DictReader(f))


def alternate(seq, n):
    """Separate the given first n items and zip the two parts, keeping all letters."""
    return tuple(c for pair in zip_longest(seq[:n], seq[n:]) for c in pair if c is not None)


def routes(n):
    """Positions describe units in reading order. No zero padding or repeated positions."""
    r = tuple(range(n))
    v = {"plain": r, "reverse": r[::-1]}
    for kind, first in [("last-first", False), ("first-last", True)]:
        idx = tuple(map(ord, take_ends("".join(chr(k) for k in r), first)))
        v[kind] = idx
    # Take two successive letters from the end as a block, then two from the start.
    # The two variants mark whether to preserve the end block's written order.
    for flip in [False, True]:
        left = 0
        right = n
        take = True
        z = []
        while left < right:
            if take:
                ap = r[max(left, right - 2) : right]
                right -= len(ap)
                z.extend(ap[::-1] if flip else ap)
            else:
                ap = r[left : min(left + 2, right)]
                left += len(ap)
                z.extend(ap)
            take = not take
        v["end-pairs" + ("-reflected" if flip else "")] = tuple(z)
    if n % 4 == 0:
        v["quarters"] = tuple(q for j in range(n // 4) for q in r[j :: n // 4])
    v["odd-even"] = r[::2] + r[1::2]
    v["even-odd"] = r[1::2] + r[::2]
    v["alternate"] = alternate(r, (n + 1) // 2)
    v["alternate-short"] = alternate(r, n // 2)
    v["alternate-second"] = alternate(r[(n + 1) // 2 :] + r[: (n + 1) // 2], n // 2)
    for order in v.values():
        assert sorted(order) == list(r)
    assert tuple(v["odd-even"][k] for k in v["alternate"]) == r
    return v


def manuscript(collection):
    keys = {
        "BH00034",
        "BH00060",
        "BH04748",
        "BB00421",
        "BB00506",
        "BH00113",
        "BH00426",
        "BB00381",
        "BB00005",
        "BH00197",
        "BH00831",
        "BH11677",
        "BH00001",
        "BH01964",
        "BB00677",
        "BH00322",
        "BH00267",
        "BH00047",
    }
    data = {}
    for x in works(collection):
        if x.key not in keys:
            continue
        b = defaultdict(list)
        for (p, _), t in zip(x.at, x.w):
            b[p].append(t)
        data[x.key] = b
    assert keys == set(data)
    return data


def formulas(data):
    shared = []

    def add(key, title, source, goal, view="literal"):
        shared.append((key, title, view, source, goal))

    known = json.loads((HERE.parent / "order/anagram.json").read_bytes())["source"]
    q = norm(known["question"])
    a = norm(known["answer"])
    text = "".join(data["BB00506"][11])
    assert q in text and a in text and len(q) == len(a) == 15 and Counter(q) == Counter(a)
    add("BB00506", "11", q, a)
    p = data["BH00060"][32]
    assert (p[24], p[39], p[43]) == ("القايم", "القيوم", "القائم")
    add("BH00060", "32.25", p[24], p[39])
    add("BH00060", "32.40", p[39], p[43])
    p = data["BH04748"][3]
    add("BH04748", "3.46", p[45], p[84])
    assert p[84] == "الكرم"
    add("BH04748", "3.46", p[45], p[84][2:], "drop-article")
    add("BH04748", "3.60", "".join(p[59:61]), "".join(p[63:65]))
    for key, para, i in [("BB00421", 4, 16), ("BH00034", 55, 110)]:
        p = data[key][para]
        assert p[i] == "في"
        s, t = p[i - 1], p[i + 1]
        add(key, f"{para}.{i}", s, t)
        add(key, f"{para}.{i}", s.removeprefix("ب"), t, "same-article")
    for key, para, i, j in [("BH00047", 68, 87, 89), ("BH00267", 12, 43, 45)]:
        p = data[key][para]
        add(key, f"{para}.{i}", p[i - 1], p[j - 1])
    for v in rows("insertions.csv"):
        if v["class"] == "all" and v["author"] == "BH":
            add(v["id"], v["at"], v["a"], v["b"], "insertion")
            add(v["id"], v["at"], v["definite_a"], v["definite_b"], "pair-with-articles")
    anchors = []
    for r in rows("../points-and-direction/any-orders.csv.gz"):
        if r["id"].startswith("BH") and r["rule"] == "maximal" and int(r["gap"]) <= 250:
            add(
                r["id"],
                r["first"],
                r["words"].replace(" ", ""),
                r["result"].replace(" ", ""),
                "repeated-lists",
            )
            before = r["words"].split()
            after = r["result"].split()
            assert Counter(before) == Counter(after)
            exact = [
                tag for tag, pos in routes(len(before)).items() if [before[j] for j in pos] == after
            ]
            anchors.append(
                (
                    r["id"],
                    r["first"],
                    r["second"],
                    r["type"],
                    r["order"],
                    r["words"],
                    r["result"],
                    " ".join(exact),
                )
            )
    assert len(anchors) == 79
    write("word-lists.csv", "id first second construction order words later matches", anchors)
    return shared


def compare(pairs, lut):
    scores = []
    evidence = []
    summary = defaultdict(Counter)
    for no, (key, at, mode, s, t) in enumerate(pairs, 1):
        size = len(s)
        same = size == len(t)
        ok = set(s) <= set(ABC)
        d = summary[
            mode if mode != "literal" else ("literal-BB" if key.startswith("BB") else "literal-BH")
        ]
        d["pairs"] += 1
        d["same_length"] += same
        d["inside_alphabet"] += ok
        variants = defaultdict(list)
        for tag, z in routes(size).items():
            # Unchanged and changed copies before or after a position-only operation agree.
            out = "".join(s[j] for j in z)
            variants[out].append((tag, "none"))
            if ok:
                for name, map_ in lut.items():
                    trial = "".join(map_[c] for c in out)
                    assert all(a != b for a, b in zip(trial, out))
                    variants[trial].append((tag, name))
        successes = []
        direct = False
        sub = False
        for v, labels in variants.items():
            overlap = sum((Counter(s) & Counter(v)).values())
            if ok and size % 2 and any(m != "none" for _, m in labels):
                assert overlap < size
            for tag, name in labels:
                if v == t:
                    successes.append(tag + "/" + name)
                    direct |= name == "none"
                    sub |= name != "none"
                if key == "BB00506":
                    evidence.append(
                        (key, at, tag, name, s, t, v, overlap, int(v == t), size - len(changes(v, t)))
                    )
        d["unsubstituted_match"] += direct
        d["with_partner_match"] += sub
        d["distinct_attempts"] += len(variants)
        scores.append(
            (
                no,
                key,
                at,
                mode,
                s,
                t,
                size,
                len(t),
                int(ok),
                int(same),
                int(Counter(s) == Counter(t)),
                len(variants),
                int(direct),
                int(sub),
                " ".join(successes),
            )
        )
    write(
        "pair-tests.csv",
        "example id at class before after n m supported same_length same_bag choices exact_plain_route exact_with_partner matches",
        scores,
    )
    write("question.csv", "id at route pairs input answer output overlap exact aligned", evidence)
    assert not any(row[-2] for row in evidence)
    return summary


def orbit(s, goal):
    records = []
    for start in (False, True):
        index = "".join(map(chr, range(len(s))))
        now = index
        n = 0
        while n == 0 or now != index:
            out = "".join(s[ord(i)] for i in now)
            records.append(
                (
                    "first-last" if start else "last-first",
                    n,
                    " ".join(str(ord(i) + 1) for i in now),
                    out,
                    len(changes(out, goal)),
                    int(goal == out),
                )
            )
            now = take_ends(now, start)
            n += 1
            assert n <= 10000
    write("alternating.csv", "start times places output mistakes exact", records)
    assert not any(t[-1] for t in records)
    return dict(n=len(records), nearest=min(t[-2] for t in records))


def set_lines(data, question):
    out = []

    def put(key, where, kind, seq):
        assert seq and " " not in seq
        out.append((key, where, kind, seq))

    put("BB00506", "11", "question", question)
    for n in (5, 6, 8, 9, 10):
        words = data["BB00381"][n]
        if n >= 8:
            assert len(words) > 19 and all(len(t) == 1 for t in words[:19])
            assert "".join(words[:19]) == "".join(words[19:])
            words = words[:19]
        put("BB00381", str(n), "ring", "".join(words))
    for k, n in [("BH00113", 40), ("BH00426", 15)]:
        assert data[k][n - 1][:3] == ["در", "سطر", "اول"]
        put(k, str(n), "first-line", "".join(data[k][n]))
    for k, n, i in [("BB00421", 4, 16), ("BH00034", 55, 110)]:
        p = data[k][n]
        for mode, z in [
            ("phrase", p[i - 1 : i + 2]),
            ("left", p[i - 1 : i]),
            ("right", p[i + 1 : i + 2]),
        ]:
            put(k, str(n) + "." + str(i), mode, "".join(z))
            if z[0].startswith("بال"):
                put(k, str(n) + "." + str(i), mode + "-no-pref", "".join(z)[1:])
    q = data["BB00005"][1426]
    assert q[4] == "اب" and q[-1] == "وحيد"
    put("BB00005", "1426.5-31", "as-printed", "".join(q[4:-1]))
    put("BB00005", "1426.5-31", "alphabet-check", ABC)
    assert changes(ABC, out[-2][-1]) == [(4, "د", "و")]
    for s in rows("isolated.csv"):
        if s["panel"] in ("BB", "BH") and s["id"] != "BB00381":
            put(s["id"], s["start"], "literal-run", s["letters"])
    for t in ("احست", "اهطم", "ايقغ", "اجهز", "اسبع"):
        put("SK070", "61", "order-head", t)
    return out


def readings(items, standard):
    out = []
    for i, (key, where, q, s) in enumerate(items, 1):
        n = len(s)
        ok = set(s) <= set(ABC)
        paths = defaultdict(list)
        for mode, idx in routes(n).items():
            changed = "".join(s[j] for j in idx)
            paths[changed].append((mode, idx))
            if ok and mode in ("plain", "last-first"):
                paths["".join(standard[c] for c in changed)].append(("paired-" + mode, idx))
        for form, aliases in paths.items():
            assert len(form) == n
            out.append(
                dict(
                    no=i,
                    id=key,
                    where=where,
                    kind=q,
                    n=n,
                    letters=s,
                    eligible=int(ok),
                    quarters=int(n % 4 == 0),
                    methods=" ".join(m for m, j in aliases),
                    positions=" / ".join(" ".join(str(k + 1) for k in idx) for m, idx in aliases),
                    output=form,
                )
            )
    return out


def echo(collection, outputs):
    """Index target substrings, not source books. Keep every maximal match >=12."""
    from bisect import bisect_right

    d = defaultdict(list)
    for idx, row in enumerate(outputs):
        t = row["output"]
        for j in range(len(t) - N0 + 1):
            d[t[j : j + N0]].append((idx, j))
    hits = []
    all_keys = Counter()
    positive = Counter()
    for x in works(collection):
        if x.author not in ("BB", "BH"):
            continue
        all_keys[x.author] += 1
        self_key = normal(x.key)
        txt = "".join(x.w)
        starts = None
        for i in range(len(txt) - N0 + 1):
            selected = d.get(txt[i : i + N0])
            if not selected:
                continue
            for idx, j in selected:
                r = outputs[idx]
                t = r["output"]
                if self_key == normal(r["id"]):
                    if r["id"] == x.key and i + len(t) <= len(txt) and not j and txt.startswith(t, i):
                        positive[idx] += 1
                    continue
                if j and i and t[j - 1] == txt[i - 1]:
                    continue
                k = N0
                while j + k < len(t) and i + k < len(txt) and t[j + k] == txt[i + k]:
                    k += 1
                if starts is None:
                    offset = 0
                    starts = []
                    for w in x.w:
                        starts.append(offset)
                        offset += len(w)
                    assert offset == len(txt)
                p = bisect_right(starts, i) - 1
                q = bisect_right(starts, i + k - 1) - 1
                hits.append(
                    (
                        r["no"],
                        r["id"],
                        r["methods"],
                        j + 1,
                        k,
                        t[j : j + k],
                        x.key,
                        x.loc(p),
                        i - starts[p] + 1,
                        x.loc(q),
                        i + k - starts[q],
                        int(x.at[p][0] == x.at[q][0]),
                        int(x.author != r["id"][:2]),
                        int(i == starts[p] and i + k == starts[q] + len(x.w[q])),
                    )
                )
    write(
        "letter-echos.csv.gz",
        "no id methods from_output n portion found first from_letter last to_letter same_paragraph other_author complete_words",
        hits,
    )
    totals = []
    for idx, r in enumerate(outputs):
        keep = [v for v in hits if v[0] == r["no"] and v[2] == r["methods"]]
        echos = [k for k in keep if k[-2]]
        totals.append(
            (
                *r.values(),
                positive.get(idx, 0),
                len(keep),
                max((v[4] for v in keep), default=0),
                len(echos),
                max((v[4] for v in echos), default=0),
            )
        )
    write(
        "readings.csv",
        " ".join(outputs[0]) + " self_hits outside longest12 other_author longest_other12",
        totals,
    )
    return dict(
        books=all_keys,
        candidates=len(outputs),
        long_sum=sum(r["n"] >= N0 for r in outputs),
        matches=len(hits),
        outside=sum(r[-4] > 0 for r in totals),
        other=sum(r[-2] > 0 for r in totals),
        out_original=sum(r[-4] > 0 and "plain" in r[8].split() for r in totals),
        recombined_echo=sum(r[-4] > 0 and "plain" not in r[8].split() for r in totals),
        original_recalled=sum(r[-5] > 0 and "plain" in r[8].split() for r in totals),
    )


def main(collection):
    data = manuscript(collection)
    paired = json.loads((HERE / "tables.json").read_bytes())["counterpart_systems"]
    lut = {tags[0]: dict(zip(ABC, k)) for k, tags in paired.items()}
    pairs = formulas(data)
    result = compare(pairs, lut)
    q, t = pairs[0][3:5]
    turns = orbit(q, t)
    lines = set_lines(data, q)
    outputs = readings(lines, lut["SK070.48"])
    status = echo(collection, outputs)
    dump("read.json", dict(pairs=len(pairs), counts=result, by_ends=turns, reading=status))


if __name__ == "__main__":
    main(sys.argv[1])
