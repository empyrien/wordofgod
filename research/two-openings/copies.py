"""Local collation of the two gate openings. Never substitute a different global inventory."""

import sys
import unicodedata
from bisect import bisect_left
from collections import Counter
from pathlib import Path

from across import panels, records, source_map, tag, write
from repeated import assemble, points, switches
from strips import places


def norm(f):
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", f).translate(str.maketrans("یىکة", "ييكه"))
        if unicodedata.category(c).startswith("L") and c != "ـ"
    )


def stream(w, which):
    # 1-based PI coordinates. A word-count projection, not a diplomatic edition.
    # Stop the longer readings before the doubtful verb. No splice to the tail.
    seq = []
    for pos in range(216080, 216338):
        if which.startswith("long"):
            if pos == 216297:
                seq.extend(
                    (f"warning{i}", term)
                    for i, term in enumerate(
                        "من اول الذي لا اول له الي اخر الذي لا اخر له".split(), 1
                    )
                )
                break
            if pos == 216084:
                seq.extend(
                    (f"formula{i}", word)
                    for i, word in enumerate("الله لا اله الا هو الارهب الارهب".split(), 1)
                )
            if pos == 216150:
                seq.extend([("earth1", "من"), ("earth2", "فى")])
        if which != "raw" and pos == 216139:
            continue
        if which != "raw" and pos == 216138:
            seq.append(("216138+216139", "ساجدون"))
        elif which == "longK" and pos == 216236:
            seq.append(("216236+216237", "كلشيء"))
        elif which == "longK" and pos == 216237:
            continue
        else:
            seq.append((str(pos), w[pos - 1]))
    return seq


def attach(s):
    out = []
    for ref, t in s:
        if out and out[-1][1] == "و":
            p, _ = out.pop()
            out.append((p + "+" + ref, "و" + t))
        else:
            out.append((ref, t))
    return out


def rows_for_names(raw, src, data, priv):
    stops, _, w = src["BB00003"]
    assert w[216144] == "له" and w[216149] == "الأرض" and w[216295] == "عملتم"
    assert w[216137:216139] == ["سا", "جدون"]
    labels = []
    allout = []
    full = []
    for which in ("raw", "short", "long", "longK"):
        base = stream(w, which)
        for how in ("split", "bound"):
            seq = base if how == "split" else attach(base)
            same = next(i for i, t in enumerate(seq) if t[0] == "216145")
            for mode, start in [("phrase", same), ("count", 65), ("gate", 0)]:
                idx = places(start, 0)
                if idx[-1] >= len(seq):
                    labels.append(
                        [which, how, mode, start + 1, "outside_window", "", "", "", "", ""]
                    )
                    continue
                val = [seq[i][1] for i in idx]
                key = tag(" ".join(val))
                labels.append(
                    [
                        which,
                        how,
                        mode,
                        start + 1,
                        "ok",
                        " ".join(seq[i][0] for i in idx),
                        val[19],
                        val[20],
                        int(val[19] == val[20] == "و"),
                        key,
                    ]
                )
                allout.append(
                    [
                        which,
                        how,
                        mode,
                        " | ".join(" ".join(val[j : j + 5]) for j in range(0, len(val), 5)),
                    ]
                )
                if mode == "phrase" and how == "split" and which == "raw":
                    assert val == [w[i] for i in places(216144, 0)]
                if how == "split" and mode == "phrase" and which in ("long", "longK"):
                    full.append([which, val])
                if how == "split" and mode == "count" and which == "long":
                    full.append(["count", val])
    write(
        data,
        "local",
        "witness conjunction start index status source_positions before after doubled sha256",
        labels,
    )
    write(priv, "local-readings", "witness conjunction mode text", allout)
    # Comparison of consecutive and cut versions at all 15 original phases.
    counts = []
    for a in (150797, 216145, 239307):
        for shift in range(15):
            start = a - 1 + shift
            for kind, ids in [
                ("cut", places(start, 0)),
                ("intact", list(range(start, start + 40))),
            ]:
                seq = [norm(w[i]) for i in ids]
                counts.append(
                    [
                        a,
                        shift,
                        kind,
                        int(seq[19] == seq[20] == "و"),
                        sum(seq[i] == seq[i + 1] == "و" for i in range(39)),
                        sum(
                            seq[i : i + 3] == seq[j : j + 3]
                            for i in range(38)
                            for j in range(i + 3, 38)
                        ),
                        tag(" ".join(seq)),
                    ]
                )
    write(
        data,
        "literal",
        "anchor offset kind middle_and consecutive_and repeated_triple_pairs normalized_sha256",
        counts,
    )
    # Balance the local retest against continuous, earlier, and contrasting openings.
    start = 216144
    full.append(["prose", list(w[start : start + 40])])
    full.append(["raw", [w[i] for i in places(start, 0)]])
    full.append(["rival", [w[i] for i in places(start, 7)]])
    write(priv, "local-compare", "variant text", [[k, " ".join(v)] for k, v in full])
    print("distinct versions in local comparison", len(set(tuple(q) for k, q in full)))
    # Same opening in separate packets. Mask a second similarly worded source
    # in each packet and add a known original passage of the same length.
    assert len(set(tuple(q) for k, q in full)) == len(full)
    cards = [("local", k, "BB00003", [], q) for k, q in full]
    other = 150797 - 1
    for i in range(len(full)):
        mask = places(other, i) if i % 2 == 0 else list(range(other + i, other + i + 40))
        cards.append(("alternate", str(i), "BB00003", mask, [w[j] for j in mask]))
        start = 239307 - 1 + 11 + i * 43
        positions = list(range(start, start + 40))
        cards.append(("continuous", str(i), "BB00003", positions, [w[j] for j in positions]))
    panels(cards, "variant", len(full), priv, data)


def path(w):
    q = points(w, 19)
    if 5 not in q:
        return []
    v = switches(5, q, 19)
    if len(v) < 4 or v[-1] + 27 >= len(w):
        return []
    return v


def bh_check(src, data):
    b, w, v = src["BH02252"]
    assert b[:2] == [7, 116]
    assert path(w) == [5, 32, 55, 78]
    ix, n = assemble(path(w), 19)
    assert n == 19 and ix[-1] == 105
    target = tuple(w[j] for j in ix[:n])
    head = [(str(i), t) for i, t in enumerate(v[:116], 1)]
    checks = []
    for name, s in [
        ("raw", head),
        ("bound", attach(head)),
        ("body", head[7:]),
        ("bodyBound", attach(head[7:])),
    ]:
        t = [norm(q) for _, q in s]
        ok = points(t, 19)
        four = [
            a
            for a in sorted(ok)
            if a >= 4 and len(z := switches(a, ok, 19)) == 4 and z[-1] + 27 < len(s)
        ]
        checks.append([name, len(t), len(ok), len(four), " ".join(s[a][0] for a in four)])
    write(data, "letter-boundary", "mode size matches starts at_original", checks)
    # Test every possible location of one inserted unit of length, or one loss.
    # Only equality matters. Substitute each distinct class in context, plus one new.
    results = []
    exceptions = []
    m = 116
    baseline = list(zip(w[:m], range(1, m + 1)))
    for op in ("remove", "insert", "replace"):
        total = Counter()
        for i in range(m + (op == "insert")):
            vals = [-1] if op == "remove" else sorted(set(w[:m]) | {-1})
            for val in vals:
                if op == "replace" and w[i] == val:
                    continue
                mid = [] if op == "remove" else [(val, 0)]
                edit = baseline[:i] + mid + baseline[i + (op != "insert") :]
                total["trials"] += 1
                t, ref = zip(*edit)
                v = path(t)
                if not v:
                    continue
                total["complete"] += 1
                out, k = assemble(v, 19)
                if k != n or tuple(t[j] for j in out[:k]) != target:
                    continue
                total["same"] += 1
                keep = [ref[j] for j in out]
                total["same3"] += int([ref[z] for z in v[:3]] == [6, 33, 56])
                total["name"] += int(58 in keep)
                total["people"] += int(81 in keep or 83 in keep)
                total["both"] += int(58 in keep and (81 in keep or 83 in keep))
                if {58, 81, 83}.intersection(keep):
                    exceptions.append(
                        [
                            op,
                            i + 1,
                            val,
                            " ".join(str(a + 1) for a in range(m) if w[a] == val),
                            " ".join(str(ref[z]) for z in v),
                            " ".join(map(str, keep)),
                        ]
                    )

        fields = "trials complete same same3 name people both"
        results.append([op, *[total[k] for k in fields.split()]])
    write(data, "letter-edit", "change " + fields, results)
    write(
        data,
        "letter-exceptions",
        "op site class matching_source jump_refs retained_refs",
        exceptions,
    )
    print(checks, results)


def quotes(raw, src, data):
    p = "BH02252"
    b, w, d = src[p]
    sig = {}
    for i in range(8, 116 - 5 + 2):
        sig.setdefault(w[i - 1 : i + 4], []).append(i)
    rows = []
    for key, f, l, stops, t in records(raw):
        if key == p:
            continue
        for j, z in enumerate(zip(t, t[1:], t[2:], t[3:], t[4:])):
            if z not in sig:
                continue
            for i in sig[z]:
                if i > 8 and j and t[j - 1] == w[i - 2]:
                    continue
                n = 5
                while i + n <= 116 and j + n < len(t) and t[j + n] == w[i - 1 + n]:
                    n += 1
                rows.append([i, n, key, j + 1, bisect_left(stops, j + 1) + 1])
    write(
        data,
        "passage-links",
        "start length work word paragraph",
        sorted(rows, key=lambda x: (-x[1], x[0], x[2], x[3])),
    )
    print("links", len(rows), Counter(x[1] for x in rows))


def run(raw, data, priv):
    data.mkdir(parents=True, exist_ok=True)
    priv.mkdir(parents=True, exist_ok=True)
    src = source_map(raw, {"BH02252", "BB00003"})
    rows_for_names(raw, src, data, priv)
    bh_check(src, data)
    quotes(raw, src, data)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
