"""Every compact sequence in the three selected families, beyond explicit lists."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import chain
import sys
from directions import UP, DOWN, ALIASES
from crossed import INVERT
from sources import save, table
from voice import all_works
from school import samples
from forecast import brl
from nine import author


def forms(names, article=False):
    return {
        c + p + ("ل" if p == "ل" and a else a) + word: str(n)
        for n, word in enumerate(names.split(), 1)
        for c in ("", "و", "ف")
        for p in ("", "ب", "ك", "ل")
        for a in (("ال",) if article else ("", "ال"))
    }


TERMS = {
    "names": forms("جامع لطيف قوي مذل", True),
    "realms": forms("هاهوت لاهوت جبروت ملكوت ناسوت"),
    "conflict": forms("فساد جدال نزاع"),
    "mediators": forms("مميت محيي حي قابض", True),
    "elements": ALIASES["elements"],
    "beings": forms("انسان جان ملائكة حيوانات نبات"),
}
TERMS["beings"].update({k.replace("ة", "ه"): v for k, v in TERMS["beings"].items() if "ة" in k})
TERMS["mediators"].update(forms("مميت محي حي قابض", True))
MAP = defaultdict(list)
for g, words in TERMS.items():
    for word, s in words.items():
        MAP[word].append((g, s))


def flags(t):
    return (
        ("U" if UP.search(t) else "")
        + ("D" if DOWN.search(t) else "")
        + ("R" if INVERT.fullmatch(t) else "")
    )


def cues(w, a, b, margin=40):
    for start, stop in ((max(0, a - margin), a), (a, b + 1), (b + 1, min(len(w), b + 1 + margin))):
        yield " ".join(flags(w[p]) + ":" + w[p] for p in range(start, stop) if flags(w[p]))


def runs(x, g, ev, rows, stats):
    # Match every start, no jumping over other members, collapse only adjacent repetitions.
    target = 3 if g in ("realms", "conflict", "names", "mediators", "beings") else 4
    if len(ev) < target:
        return
    w = x.w
    s = stats[author(x) + "/" + g]
    prior = defaultdict(list)
    seen = set()
    for i, (start, t) in enumerate(ev):
        seq = t
        ps = [start]
        for j in range(i + 1, len(ev)):
            end, u = ev[j]
            if end - start >= (1000 if g == "realms" else 250):
                break
            if seq[-1] == u:
                continue
            if u in seq:
                break
            seq += u
            ps.append(end)
            if len(seq) < target:
                continue
            key = "".join(sorted(seq))
            if g == "realms" and key not in ("234", "1234", "2345", "12345"):
                continue
            if end - start >= 250 and key != "12345":
                continue
            s["sets" + key] += 1
            if key not in seen:
                s["records" + key] += 1
            seen.add(key)
            before = next((z for z in reversed(prior[key]) if z[1] < start), None)
            old = opposite = ""
            if before and before[1] < start and start - before[1] <= 250:
                old = before[2]
                opposite = str(int(seq == old[::-1]))
                s["repeat" + key] += 1
                s["reverse" + key] += int(opposite)
            prior[key].append((start, end, seq))
            if g == "elements" and x.author not in ("BB", "BH") and x.key != "SA002":
                continue
            rows["groups"].append(
                [
                    x.key,
                    g,
                    key,
                    seq,
                    end + 1 - start,
                    x.refs(ps),
                    " ".join(w[z] for z in ps),
                    old,
                    opposite,
                    *cues(w, start, end),
                ]
            )
    if g == "realms":
        pos = [i for i, a in ev if a in "15"]
        for i, (a, t) in enumerate(ev[:-2]):
            window = ev[i : i + 3]
            if set(v for p, v in window) != set("234") or window[-1][0] - a >= 80:
                continue
            b = window[-1][0]
            p = bisect_left(pos, a)
            prior = pos[p - 1] if p else None
            after = pos[p] if p < len(pos) else None
            rows["flanks"].append(
                [
                    x.key,
                    x.loc(a),
                    "".join(v for p, v in window),
                    x.loc(b),
                    w[prior] if prior is not None else "",
                    a - prior if prior is not None else "",
                    w[after] if after is not None else "",
                    after - b if after is not None else "",
                    *cues(w, a, b),
                ]
            )


def assignments(x, g, ev, kind, other, rows, stats):
    if not ev or not other:
        return
    ps = [p for p, v in other]
    w = x.w
    pairs = []
    for i, t in ev:
        for j, z in other[bisect_left(ps, i - 10) : bisect_right(ps, i + 10)]:
            if i == j:
                continue
            # g1 = fire, g2 air, ... for the original forecast, and
            # g1 = earth, g2 water, ... for the subsequent mediators.
            proposed = t if g == "names" or kind == "beings" else str(5 - int(t))
            pairs.append([i, t, j, z, z == proposed])
    if not pairs:
        return
    s = stats[author(x) + "/" + g + "-" + kind]
    s["documents"] += 1
    s["contacts"] += len(pairs)
    best = 0
    for i, t, j, z, right in pairs:
        within = [p for p in pairs if abs(p[0] - i) < 80 and p[4]]
        size = len({p[1] for p in within})
        best = max(best, size)
        rows["contacts"].append(
            [x.key, g, kind, x.loc(i), w[i], t, x.loc(j), w[j], z, j - i, int(right), size]
        )
    s["distinct_" + str(best)] += 1


def main(path, extra, simple, early, schoolpath, volumes):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        events = defaultdict(list)
        for i, t in enumerate(x.w):
            for g, k in MAP.get(t, ()):
                events[g].append((i, k))
        for g, ev in events.items():
            runs(x, g, ev, rows, stats)
        for g, kind in (("names", "elements"), ("mediators", "elements"), ("names", "beings")):
            assignments(x, g, events[g], kind, events[kind], rows, stats)
    for name, header in {
        "groups": "source set letters order span positions words prior reverse before between after",
        "flanks": "source start order end previous distance1 next distance2 before between after",
        "contacts": "source set domain at word rank near partner value difference agrees different",
    }.items():
        table("direct-" + name + ".csv", header, rows[name])
    save("direct.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
