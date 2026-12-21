"""Forecast the order of the four actions from the relative order of two groups of titles."""

from bisect import bisect_right
from collections import defaultdict, Counter

import sys
from names import write, dump, inputs, panel
from mirrors import PLAIN, MORE
from offices import names
from acts import VERB, FORM

STRICT = {
    **PLAIN,
    **{p + t: k for t, k in PLAIN.items() if t.startswith("ال") for p in ("هو", "وهو", "فهو")},
}
AGENTS = {**FORM, **{"هو" + w: v for w, v in FORM.items() if w.startswith("ال")}}
CORE = set(STRICT) | set(MORE) | set(AGENTS) | set(VERB)
TAGS = {
    "قدوس",
    "القدوس",
    "بالقدوس",
    "الطبرسي",
    "مازندران",
    "بارفروش",
    "الحسين",
    "بالحسين",
    "حسين",
    "يحيي",
    "المرايا",
    "سميت",
    "سماني",
    "المراتين",
    "مراتين",
    "الجيم",
    "جيم",
    "الكاف",
}


def blocks(v):
    groups = []
    for i, t in v:
        if not groups or i - groups[-1][-1][0] > 40 or (t in "12") != (groups[-1][-1][1] in "12"):
            groups.append([])
        groups[-1].append((i, t))

    def complete(a):
        return len(set(t for i, t in a)) == 2

    for a, b in zip(groups, groups[1:]):
        if not complete(a) or not complete(b) or (a[0][1] in "12") == (b[0][1] in "12"):
            continue
        if b[0][0] - a[-1][0] > 40:
            continue
        # Remove a single trailing incomplete exchange after a completed ABBA.
        end = len(b)
        if len(b) >= 5 and b[-1][1] != b[-2][1]:
            u = "".join(t for i, t in b[-5:-1])
            if u == u[::-1] and len(set(u)) == 2:
                end -= 1
        if b[end - 1][0] - a[0][0] <= 150:
            yield a + b[:end], "1234" if a[0][1] in "12" else "3412"


def sequences(x, ix, ranks, actions, kind, verb, rows):
    w = x.w
    q = [(i, ranks[w[i]]) for i in ix if w[i] in ranks]
    a = [i for i in ix if w[i] in actions]
    y = "".join(actions[w[i]] for i in a)
    result = []
    for seq, pred in blocks(q):
        loc = [i for i, z in seq]
        stop = loc[-1]
        begin = bisect_right(a, stop)
        for limit in (40, 150, 500):
            branch = bisect_right(a, stop + limit)
            cases = [("first", begin)]
            if limit == 150:
                pick = next(
                    (t for t in range(begin, branch - 3) if len(set(y[t : t + 4])) == 4), branch
                )
                cases.append(("distinct", pick))
            for mode, h in cases:
                index = a[h : min(h + 4, branch)]
                got = y[h : h + len(index)]
                result.append(
                    (
                        (limit, mode, a[h] if index else None),
                        stop,
                        (
                            panel(x),
                            x.key,
                            kind,
                            verb,
                            limit,
                            mode,
                            x.refs(loc),
                            "".join(z for i, z in seq),
                            pred,
                            x.refs(index),
                            got,
                            " ".join(w[i] for i in index),
                            int(len(got) == 4),
                            int(got == pred),
                            int(got == "1234"),
                            int(got[:2] == pred[:2] and len(got) >= 2),
                            index[0] - stop if got else "",
                        ),
                    )
                )
    latest = {}
    for key, stop, row in result:
        latest[key] = stop
    for key, stop, row in result:
        rows.append((*row, int(key[2] is None or latest[key] == stop)))


def quotes(x, out, ends):
    w = x.w
    p = panel(x)
    if p not in ("BB", "BH", "AB", "BRL"):
        return
    ns = [(i, z) for i, j, z, r in names(w) if r == "before"]
    labels = []
    for i, t in enumerate(w):
        if t in ("اسم", "واسم", "باسم", "اناسم", "لاسم", "فاسم") and w[i + 1 : i + 3] == [
            "الله",
            "الاخر",
        ]:
            labels.append((i, "God_last"))
        if t in ("الاسم", "والاسم", "بالاسم", "فالاسم", "للاسم") and w[i + 1 : i + 2] == ["الاخر"]:
            labels.append((i, "name_last"))
        if t in ("الست", "والست", "لست", "افلست") and w[i + 1 : i + 3] == ["ابن", "علي"]:
            labels.append((i, "question"))
        if t in ("سميت", "وسميت", "سميتني", "اسميت", "وسميتني") and w[i + 1 : i + 2] in (
            ["بالحسين"],
            ["بحسين"],
            ["الحسين"],
        ):
            labels.append((i, "named"))
    for i, z in labels:
        local = [j for j in range(max(i - 150, 0), min(i + 151, len(w))) if w[j] in TAGS]
        q = [(k, order) for k, order in ns if abs(k - i) <= 150]
        ends.append(
            (
                p,
                x.key,
                x.loc(i),
                z,
                " ".join(w[i : i + 3]),
                x.refs(local),
                " ".join(w[j] for j in local),
                x.refs(k for k, order in q),
                " ".join(order for k, order in q),
            )
        )
    for k, (a, z) in enumerate(ns):
        for b, t in ns[k + 1 :]:
            if b - a > 150:
                break
            if t == z:
                continue
            near = [i for i in range(max(a - 40, 0), min(b + 41, len(w))) if w[i] in TAGS]
            out.append(
                (p, x.key, x.loc(a), x.loc(b), b - a, z, t, x.refs(near), " ".join(w[i] for i in near))
            )


def run(args):
    rows, out, ends = [], [], []
    for x in inputs(args):
        ix = [i for i, t in enumerate(x.w) if t in CORE]
        if len(ix) >= 4:
            for k, r in (("strict", STRICT), ("broad", MORE)):
                if sum(x.w[i] in r for i in ix) < 4:
                    continue
                for label, d in (("verb", VERB), ("agent", AGENTS)):
                    sequences(x, ix, r, d, k, label, rows)
        quotes(x, out, ends)
    write(
        "last-actions.csv.gz",
        "panel id titles actions limit method at seq predict actions_at actual words full right constant pair gap closest",
        rows,
    )
    write("last-names.csv", "panel id at kind words tags_at tags names_at names", ends)
    write("both-names.csv", "panel id first second gap a b tags_at tags", out)
    stats = defaultdict(Counter)
    for p, key, k, y, span, m, at, seq, z, loc, t, words, full, right, base, pair, gap, keep in rows:
        if not keep:
            continue
        d = stats["_".join((p, k, y, str(span), m))]
        d["starts"] += 1
        d["full"] += full
        d["hit"] += right
        d["base"] += base
        d["nonstandard"] += int(z == "3412" and full)
        d["partial"] += int(len(t) >= 2)
        d["pair"] += pair
    dump(
        "last-actions.json",
        dict(
            counts=stats,
            roles=Counter(t[0] + "_" + t[3] for t in ends),
            both=Counter(t[0] + "_" + t[5] for t in out),
        ),
    )


if __name__ == "__main__":
    run(sys.argv[1:])
