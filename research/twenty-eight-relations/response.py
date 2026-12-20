"""Does the action of the recipient disambiguate the image independently of order?"""

from collections import Counter, defaultdict
from itertools import pairwise
import csv
import gzip
import sys
from names import panel, inputs, write, dump, HERE
from diadem import PREFIX
from light import FORM, tag

POL = {
    p + s: v
    for p in ("", "و", "ف")
    for v, terms in (
        ("+", "اقبل استقبل امن اهتدي اطاع عرف انقطع اتبع"),
        ("-", "اعرض انكر ادبر كفر استكبر عصي احتجب جحد انصرف"),
    )
    for s in terms.split()
}
VALID = {
    p + s + end: typ for p in PREFIX for end in ("", "ا") for typ, s in (("F", "نار"), ("L", "نور"))
}


def read(x, seen, rows):
    w = x.w
    ids = [i for i, t in enumerate(w) if t in FORM]
    for a, (i, j) in enumerate(pairwise(ids)):
        if (
            w[i] not in VALID
            or w[j] not in VALID
            or VALID[w[i]] == VALID[w[j]]
            or j - i > 40
            or x.at[i][0] != x.at[j][0]
        ):
            continue

        def role(k, stop):
            end = min(k + 9, stop, len(w))
            scope = [u for u in range(k + 1, end) if x.at[u][0] == x.at[k][0]]
            b = next((u for u in scope if u <= k + 2 and w[u] == "لمن"), None)
            if b is None:
                return -1, "?", "", k
            hits = [u for u in scope if b < u <= b + 6 and w[u] in POL]
            s = "".join(sorted({POL[w[u]] for u in hits}))
            return b - k, s or "?", " ".join(w[u] for u in hits), min(b + 6, scope[-1])

        c1, p1, v1, _ = role(i, j)
        c2, p2, v2, end = role(j, ids[a + 2] if a + 2 < len(ids) else len(w))
        if c1 == c2 == -1:
            continue
        cls = "one" if min(c1, c2) == -1 else "exact" if max(c1, c2) == 1 else "extra"
        state = VALID[w[i]] + VALID[w[j]]
        res = (
            "both"
            if len(p1 + p2) > 2
            else "partial"
            if "?" in (p1, p2)
            else "same"
            if p1 == p2
            else "hit"
            if (p1 + p2 == "-+") == (state == "FL")
            else "miss"
        )
        cues = " ".join(
            t
            for t in w[max(0, j - 40) : i + 41]
            if set(tag(t)) & {"5", "6", "ه", "و", "ا", "count", "200", "50"}
        )
        rows.append(
            (
                panel(x),
                x.key,
                x.loc(i),
                x.loc(j),
                int(x.key in seen),
                cls,
                state,
                c1,
                c2,
                p1,
                p2,
                v1,
                v2,
                res,
                cues,
                " ".join(w[i : end + 1]),
            )
        )


def main(*args):
    with gzip.open(HERE / "fire-near.csv.gz", "rt") as f:
        seen = {
            r["work"]
            for r in csv.DictReader(f)
            if r["panel"] == "BH"
            and set(r["cues"].split()) & {"toward", "away"}
            and ("اقبل" in r["context"] or "اعرض" in r["context"])
        }
    assert len(seen) == 23
    rows = []
    for x in inputs(args):
        read(x, seen, rows)
    write(
        "fire-people.csv",
        "panel work start end earlier strict order gap1 gap2 p1 p2 cue1 cue2 result arithmetic text",
        rows,
    )
    stats = defaultdict(Counter)
    for a, k, i, j, old, mode, state, _, _, p, q, u, v, r, _, t in rows:
        stats[a + " " + mode + " " + str(old)][state + " " + r] += 1
    dump("fire-people.json", dict(exposed=sorted(seen), scores=stats))


if __name__ == "__main__":
    main(*sys.argv[1:])
