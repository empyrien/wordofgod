"""Test whether the two ends of a parallel construction answer each other's verbs."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from bisect import bisect_right
from xml.etree import ElementTree as ET
from hashlib import sha256
import sys
from read_streams import family
from read_screen import load
from intact_spans import library, save
from whole_order import after
from leave_alone import values, decision, flat
from distance_model import training
from official_openings import joined
from number_lookup import write

HERE = Path(__file__).resolve().parent
END = ("تك", "ته", "ناك", "تني", "تم", "نا")
PREFIX = ("الم", "م", "والم", "وم")


def letter(x):
    return len(x) == 3 and x.isalpha()


@lru_cache(maxsize=200000)
def verb(x):
    if len(x) in (5, 6) and x[3:] in END and letter(x[:3]):
        return x[3:]
    return None


@lru_cache(maxsize=200000)
def passive(w):
    for p in PREFIX:
        if len(w) == len(p) + 4 and w.startswith(p) and w[-2] == "و":
            root = w[-4:-2] + w[-1]
            if letter(root):
                return root, p
    return "", ""


def expect(w):
    assert verb(w)
    return "الم" + w[:2] + "و" + w[2]


def close(a, b):
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) < len(b):
        a, b = b, a
    return len(a) == len(b) + 1 and any(a[:i] + a[i + 1 :] == b for i in range(len(a)))


def pair_type(g, h, a, b):
    if not g or not h:
        return "outside"
    if g == b and h == a:
        return "cross"
    if g == a and h == b:
        return "same"
    return "other"


def inspect(w):
    close_hits = []
    pairs = []
    trials = []
    hits = []
    n = len(w)
    vv = {j: s for j, x in enumerate(w) if (s := verb(x))}
    if not vv:
        return [], [], [], []
    ends = {j: v for j, x in enumerate(w) if (v := passive(x))[0]}
    for i, suffix in vv.items():
        x = w[i]
        a = x[:3]
        for d in range(3, min(21, n - i - 1)):
            j = i + d
            if vv.get(j) != suffix or w[j][:3] == a:
                continue
            y = w[j]
            b = y[:3]
            maxs = min(d - 1, n - j)
            # The greatest offset with second word in bounds via -1 is n-j.
            assert maxs >= 1
            k = next((h for h in range(1, maxs) if w[i + h] == w[j + h]), 0)
            pairs.append([i + 1, d, suffix, k, maxs])
            for t in range(1, maxs + 1):
                f, g = i + t, j + t
                r, u = ends.get(f, ("", ""))
                equal = 0 < k < t
                for q in (0, -1, 1):
                    bidx = g + q
                    if bidx <= j or bidx >= n:
                        continue
                    h, v = ends.get(bidx, ("", ""))
                    exact = suffix == "تك"
                    ra = r if u == "الم" else ""
                    hb = h if v == "الم" else ""
                    code = pair_type(r, h, a, b)
                    strict = pair_type(ra, hb, a, b) if exact else "outside"
                    primary = exact and d == 10 and t == 8 and q == 0
                    if primary or code != "outside" or exact and (ra in (a, b) or hb in (a, b)):
                        trials.append(
                            [
                                i + 1,
                                d,
                                t,
                                q,
                                int(equal),
                                suffix,
                                code,
                                strict,
                                int(ra in (a, b)) + int(hb in (a, b)),
                            ]
                        )
                    if code in ("cross", "same"):
                        hits.append(
                            dict(
                                i=i + 1,
                                d=d,
                                offset=t,
                                shift=q,
                                kind=code,
                                strict=strict == code,
                                equal=equal,
                                suffix=suffix,
                                positions=[i + 1, f + 1, j + 1, bidx + 1],
                                words=[x, w[f], y, w[bidx]],
                            )
                        )
                    if q == 0 and exact and equal:
                        if (
                            ra == b
                            and close(w[bidx], expect(x))
                            or hb == a
                            and close(w[f], expect(y))
                        ):
                            close_hits.append(
                                dict(
                                    i=i + 1,
                                    d=d,
                                    offset=t,
                                    positions=[i + 1, f + 1, j + 1, bidx + 1],
                                    words=[x, w[f], y, w[bidx]],
                                    expected=[expect(y), expect(x)],
                                )
                            )
    return pairs, trials, hits, close_hits


def total(wlen, pair, tallies):
    i, d, s, k, maxs = pair
    suffixes = ("extended", "strict") if s == "تك" else ("extended",)
    for q in (0, -1, 1):
        lo = 1 + (q == -1)
        hi = min(d - 1, wlen + 1 - (i + d) - 1 - q)
        # i is one-based and the second answer is i+d+t+q.
        assert hi <= maxs
        num = max(hi - lo + 1, 0)
        eq = max(0, hi - max(lo, k + 1) + 1) if k else 0
        for label in suffixes:
            row = tallies[label + str(q)]
            row["all"] += num
            row["aligned"] += eq


def census(paths):
    book_data = []
    tallies = {}
    picks = []
    near = []
    for record, w, starts, nums in library(paths):
        pairs, trials, hits, close_hits = inspect(w)
        label = record[:2]
        main = tallies.setdefault(label, defaultdict(Counter))
        for pair in pairs:
            total(len(w), pair, main)
        if pairs:
            book_data.append(
                dict(pin=record, n=len(w), family=family(record), pairs=pairs, details=trials)
            )
        for i, d, t, q, e, s, code, strict, matching in trials:
            if s == "تك" and (d, t, q) == (10, 8, 0):
                top = main["fixed"]
                top["all"] += 1
                top["matching_" + str(matching)] += 1
                top[strict] += 1
                if e:
                    top["aligned"] += 1
            for tag, z in (("extended", code), ("strict", strict)):
                if z == "outside":
                    continue
                tab = main[tag + str(q)]
                tab[z] += 1
                tab[z + "_aligned"] += e
        for out, group in ((hits, picks), (close_hits, near)):
            for item in out:
                locations = []
                for j in item["positions"]:
                    idx = bisect_right(starts, j - 1) - 1
                    locations.append([nums[idx], j - starts[idx]])
                group.append(dict(pin=record, family=family(record), local=locations, **item))

    def stats(rows):
        return dict(
            hits=len(rows),
            records=len({t["pin"] for t in rows}),
            families=len({t["family"] for t in rows}),
        )

    def groups(entries):
        result = {}
        for label in sorted(tallies):
            g = [r for r in entries if r["pin"][:2] == label]
            result[label] = stats(g)
        return result

    n = {}
    for definition in ("strict", "extended"):
        a = [u for u in picks if definition == "extended" or u["strict"]]
        for q in (0, -1, 1):
            for k in ("same", "cross"):
                b = [t for t in a if t["shift"] == q and t["kind"] == k]
                n[f"{definition}_{k}_{q}"] = dict(
                    all=groups(b), aligned=groups([t for t in b if t["equal"]])
                )
    fixed = [
        z for z in picks if z["strict"] and z["shift"] == 0 and (z["d"], z["offset"]) == (10, 8)
    ]
    return dict(
        tallies=tallies,
        fixed={k: groups([z for z in fixed if z["kind"] == k]) for k in ("same", "cross")},
        families=n,
        near_summary=groups(near),
        hits=picks,
        near=near,
    ), book_data


def source(paths, path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == load(HERE / "temple-sources.json")[-1]["sha256"]
    (p,) = [
        z
        for z in ET.fromstring(data).iter()
        if any(x.get("id") == "808165786" and x.tag.endswith("a") for x in z)
    ]
    official = joined("".join(p.itertext()))
    _, w, ps, nums = next(library(paths, {"BB00426"}))
    j = nums.index(9)
    pi = w[ps[j] : ps[j + 1]]
    base = load(HERE / "keep-packets.json")
    prior = load(HERE / "whole-order.json")["bounds"]["ar3"]
    model, meta = training(paths[:2])
    check = load(HERE / "distance-model.json")
    assert all(check[k] == v for k, v in meta.items())
    out = {}
    for label, seq in (("inventory", pi), ("published", official)):
        positions = [i for i, t in enumerate(seq) if t in ("وبك", "وبيك")]
        assert len(positions) == 6 and positions[0] == 0
        parts = [seq[i:j] for i, j in zip(positions, positions[1:] + [len(seq)])]
        detail = [
            dict(start=i + 1, n=len(b), pronouns=b.count("انت"), first=b[:2], ending=b[5:])
            for i, b in zip(positions, parts)
        ]
        _, _, z, u = inspect(seq)
        bits = [seq[i : i + 3] for i in range(1, 22, 3)]
        a = bits.copy()
        a[1], a[2] = a[2], a[1]
        lost = a[:1] + a[2:]
        if label == "inventory":
            for kind, case in zip(("source", "swapped", "lost"), (bits, a, lost)):
                (b,) = [r for r in base["rows"] if r["case"] == "BB00426" and r["kind"] == kind]
                assert b["sha256"] == sha256(" ".join(flat(case)).encode()).hexdigest()
                assert b["missing_original"] == 3
        ordinary, exchange = values(model, [bits, a])
        pos, _ = decision(exchange["gain"], prior["gain"])
        score = after(exchange)
        out[label] = dict(
            n=len(seq),
            segments=detail,
            hits=z,
            near=u,
            control=dict(
                ordinary=ordinary,
                exchanged=exchange,
                gain_call=pos,
                joint_call=pos if score > prior["sum"] else 0,
                repaired_score=score,
                fixed_option_2=exchange["before"] + exchange["gain"][0],
            ),
        )
    return out


def tests():
    assert close("الموصوف", "اموصوف") and close("الموصوف", "المووصف") == False
    assert expect("عرفتك") == "المعروف" and expect("وصفتك") == "الموصوف"
    q = "عرفتك في اول الموصوف شئ وصفتك في اخر المعروف".split()
    a, b, c, d = inspect(q)
    assert len(c) == 1 and c[0]["kind"] == "cross" and c[0]["equal"] and c[0]["strict"]
    q[3] = "اموصوف"
    assert len(inspect(q)[3]) == 1
    q[3] = "والموصوف"
    assert not inspect(q)[2][0]["strict"]
    for n in range(7, 32):
        for i in range(1, n - 4):
            for d in range(3, min(n - i, 21)):
                u = min(d - 1, n - i - d + 1)
                for k in range(u):
                    tab = defaultdict(Counter)
                    total(n, (i, d, "تك", k, u), tab)
                    for h in (-1, 0, 1):
                        options = [t for t in range(1, d) if 1 <= t + h and i + d + t + h <= n]
                        v = tab["strict" + str(h)]
                        assert len(options) == v["all"]
                        assert sum(0 < k < t for t in options) == v["aligned"]


if __name__ == "__main__":
    tests()
    paths = sys.argv[1:4]
    result = source(paths, sys.argv[4])
    print([(k, v["n"], len(v["hits"]), len(v["near"])) for k, v in result.items()], flush=True)
    summary, details = census(paths)
    summary["source"] = result
    save(details, sys.argv[5])
    write(summary, sys.argv[6])
