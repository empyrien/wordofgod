"""Paired edition audit and conditional comparison of the same unordered lists."""

from collections import Counter, defaultdict
import sys
import numpy as np
from materials import documents, load, save
from segmentation import official
from context import subpanel
from editions import words
from published import substitutions
from tablet_openings import classify
from archive import pages
from volumes import mark
from volume_test import design, metric


def names(d):
    return tuple(t for w in words(d)[:10] if (t := mark(w)))


def ordered_match(a, b):
    return bool(a and a == b)


def nearby(rows):
    return [
        (r["pin"], s["pin"]) for (p, r), (q, s) in zip(rows, rows[1:]) if q == p + 1
    ]


def conditional(books, lists, rng):
    trials = np.zeros(10000, dtype=np.int32)
    info = Counter()
    record = []
    for book, rows in books.items():
        by = defaultdict(list)
        for _, r in rows:
            k = r["pin"]
            if lists[k]:
                by[tuple(sorted(lists[k]))].append(k)
        adjacent = nearby(rows)
        for bag, ks in sorted(by.items()):
            pairs = [
                (ks.index(k), ks.index(h)) for k, h in adjacent if k in ks and h in ks
            ]
            if not pairs:
                continue
            terms = sorted(set(lists[k] for k in ks))
            codes = np.array([terms.index(lists[k]) for k in ks])
            perm = np.tile(codes, (10000, 1))
            if len(terms) > 1:
                perm[1:] = rng.permuted(perm[1:], axis=1)
            changeable = len(terms) > 1 and len(terms) < len(ks)
            count = np.zeros(10000, dtype=np.int32)
            for a, b in pairs:
                count += perm[:, a] == perm[:, b]
            trials += count
            info.update(
                bags=1,
                pairs=len(pairs),
                multi=len(pairs) if len(bag) > 1 else 0,
                variable=len(pairs) if changeable else 0,
                variable_same=int(count[0]) if changeable else 0,
            )
            record.append([book, bag, ks, pairs, changeable, int(count[0])])
    return dict(info=info, comparison=metric(trials)), record, trials.tolist()


def paired(books, original, new, keep):
    ids = {r["pin"] for seq in books.values() for _, r in seq}
    covered = ids & keep.keys()
    p = Counter()
    trace = []
    for k in sorted(covered):
        a, b = original[k], new[k]
        p.update(
            covered=1,
            empty=int(not a and not b),
            agree=int(a == b),
            present=int(bool(a)),
            same_nonempty=int(ordered_match(a, b)),
            reordered=int(a != b and sorted(a) == sorted(b)),
        )
        trace.append([k, keep[k].refs.split(",")[0], a, b])
    t = {"both": Counter(), "either": Counter()}
    events = []
    for book, rows in books.items():
        for i, j in nearby(rows):
            n = int(i in covered) + int(j in covered)
            if not n:
                continue
            b = ordered_match(original[i], original[j])
            a = ordered_match(new[i], new[j])
            label = (
                "retained" if a and b else "lost" if b else "gained" if a else "neither"
            )
            if a or b:
                events.append([book, i, j, n, label])
            for g in ["either", "both"] if n == 2 else ["either"]:
                t[g].update([label, "total"])
    return dict(records=len(ids), comparison=p, pairs=t), dict(
        lists=trace, events=events
    )


def observed(books, lists, initial, strict):
    rng = np.random.default_rng(231077)
    total = np.zeros(10000, dtype=np.int32)
    longest = np.zeros_like(total)
    n = 0
    for book, inputs in books.items():
        if not inputs:
            continue
        pos, rows = zip(*inputs)
        seq = [lists[r["pin"]] for r in rows]
        if strict:
            rows = [
                dict(r, code=r["code"] + "/" + initial[r["pin"]] + "/" + str(len(z)))
                for r, z in zip(rows, seq)
            ]
        pairs, groups, *_ = design(rows, pos, False, False)
        codes = {z: j + 1 for j, z in enumerate(sorted(set(seq))) if z}
        arr = np.tile(
            np.array([codes.get(z, 0) for z in seq], dtype=np.int32), (10000, 1)
        )
        for g in groups.values():
            if len(g) > 1:
                arr[1:, g] = rng.permuted(arr[1:, g], axis=1)
        hits = (arr[:, :-1] == arr[:, 1:]) & (arr[:, 1:] > 0)
        if pairs:
            total += hits[:, [i for i, _ in pairs]].sum(axis=1, dtype=np.int32)
        n += len(pairs)
        run = np.zeros_like(longest)
        for i in range(len(pos) - 1):
            run = np.where(hits[:, i] & (pos[i] + 1 == pos[i + 1]), run + 1, 0)
            longest = np.maximum(longest, run)
    return dict(
        pairs=n, match=metric(total), longest=metric(np.where(longest, longest + 1, 0))
    ), total.tolist()


def main(src, folder, xhtml):
    D = documents(src, folder)
    _, keep, _ = substitutions(D, folder, xhtml)
    assert len(keep) == 596
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    panels["archive"] = pages(load("archive-records.json.gz"), 4)
    prior = load("openings-trials.json.gz")["trials"]
    result = {}
    logs = {}
    for panel, coll in panels.items():
        books = {book: subpanel(D, tr, "full", True) for book, tr in coll.items()}
        ids = {r["pin"] for rows in books.values() for _, r in rows}
        original = {k: names(D[k]) for k in sorted(ids)}
        initial = {k: classify(words(D[k])[0]) for k in sorted(ids)}
        out = {}
        trace = {}
        result[panel] = out
        logs[panel] = trace
        out["order"], trace["groups"], trace["trials"] = conditional(
            books, original, np.random.default_rng(241248)
        )
        if panel == "official":
            continue
        current = {k: names(keep.get(k, D[k])) for k in sorted(ids)}
        out["paired"], trace["paired"] = paired(books, original, current, keep)
        ways = {
            "original": (original, initial),
            "available": (
                current,
                {k: classify(words(keep.get(k, D[k]))[0]) for k in sorted(ids)},
            ),
        }
        if panel == "aqa":
            names8 = [
                r["pin"] for p, r in panels["aqa"]["AQA6"] if 241 <= int(p) <= 248
            ]
            assert len(names8) == 8 and names8[-1] == "BH06575"
            four = tuple("الاقدس الاعظم العلي الابهي".split())
            assert all(original[k] == four for k in names8[:-1])
            assert original[names8[-1]] == four[1::-1] + four[2:] + ("العالم",)
            alternate = dict(original, BH06575=four + original["BH06575"][4:])
            ways["print248"] = alternate, initial
            out["inspection"] = [
                dict(
                    pin=k,
                    inventory=original[k],
                    printed_invocation=four,
                    printed_ten=alternate[k],
                    combined_pdf=n,
                    official=current[k] if k in keep else None,
                )
                for k, n in zip(names8, [452, 453, 463, 499, 503, 523, 524, 537])
            ]
        for label, (lists, first) in ways.items():
            for kind in ["base", "tight"]:
                key = label + "/" + kind
                out[key], trace[key] = observed(books, lists, first, kind == "tight")
                if label == "original":
                    assert trace[key] == [v[1] for v in prior[panel + "/" + kind]]
        print(panel, out["order"], out["paired"])
    save("opening-audit.json", result)
    save("opening-audit-details.json.gz", logs)


if __name__ == "__main__":
    main(*sys.argv[1:])
