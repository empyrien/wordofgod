"""One forecast from two lists and one source lookup. See seven-people-plan.md and mine-plan.md."""

import sys
from collections import Counter, defaultdict
from names import dump, inputs, panel, write
from offices import names as before

# H is Hasan, S is Husayn, U is Musa. 'Ali and the preposition can coincide.
FIRST = "MAFHSJU"
TWELVE = "AHSAMJUAMAHM"
# The prophet and Fatima are absent from the twelve, insert ahead of the first Hasan.
FOURTEEN = "MAF" + TWELVE[1:]
assert "".join(dict.fromkeys(FOURTEEN)) == FIRST
LATER = "".join(t for i, t in enumerate(FOURTEEN) if t in FOURTEEN[:i])
assert LATER == "AMAMAHM"
SPLIT = FIRST + LATER
WORDS = {
    p + b + a: c
    for c, s in zip(
        FIRST,
        ("محمد", "علي", "فاطمة فاطمه", "حسن الحسن", "حسين الحسين", "جعفر", "موسي موسا"),
        strict=True,
    )
    for b in s.split()
    for p in ("", "و", "ف")
    for a in ("", "ا")
}
MINES = {p + b for p in ("", "و", "ف", "ب", "ال", "وال", "ل", "بال") for b in ("معدن",)}
TAGS = {
    p + v
    for p in ("", "و", "ال", "وال", "ب", "بال")
    for v in ("قدوس", "مازندران", "مازندرانى", "بارفروش", "بارفروشي", "طبرسي")
}


def edit(a, b):
    """All valid deletions from a giving b. Positions one-based."""
    return [i + 1 for i in range(len(a)) if a[:i] + a[i + 1 :] == b]


PATTERNS = {}
for label, seq in (
    ("twelve", TWELVE),
    ("split", SPLIT),
    ("repeat", LATER),
    ("chronological", FOURTEEN),
):
    PATTERNS[label] = {seq: ("exact", "")}
    for t in set(seq[:j] + seq[j + 1 :] for j in range(len(seq))):
        PATTERNS[label][t] = ("missing", " ".join(str(i) + seq[i - 1] for i in edit(seq, t)))
    for t in set(seq[:j] + z + seq[j:] for j in range(len(seq) + 1) for z in FIRST):
        PATTERNS[label][t] = ("extra", " ".join(str(i) + t[i - 1] for i in edit(t, seq)))


def extract(w):
    for i, t in enumerate(w):
        if t in WORDS:
            yield i, i, WORDS[t]
        if t in ("م", "وم", "فم") and w[i + 1 : i + 4] == ["ح", "م", "د"]:
            yield i, i + 3, "M"


def search(x, rows, distinct):
    p = panel(x)
    w = x.w
    hits = list(extract(w))
    s = "".join(z for a, b, z in hits)
    for i, (a, b, z) in enumerate(hits):
        if i + 6 > len(s) or hits[i + 5][1] - a > 150:
            continue
        used = {}
        if s[i] in FIRST:
            for j in range(i, len(hits)):
                if hits[j][1] - a > 150:
                    break
                used.setdefault(s[j], hits[j][0])
                if len(used) == 7:
                    t = "".join(used)
                    distinct.append(
                        (
                            p,
                            x.key,
                            x.loc(a),
                            x.loc(hits[j][1]),
                            t,
                            int(t == FIRST),
                            int(t == FIRST[::-1]),
                            hits[j][1] - a,
                            x.refs(used.values()),
                            s[i : j + 1],
                            s[j + 1 : j + 8],
                        )
                    )
                    break
        for lab, ls in (
            ("twelve", (11, 12, 13)),
            ("split", (13, 14, 15)),
            ("repeat", (6, 7, 8)),
            ("chronological", (13, 14, 15)),
        ):
            for n in ls:
                if i + n > len(hits):
                    continue
                end = hits[i + n - 1][1]
                if end - a > 150:
                    break
                sub = s[i : i + n]
                m = PATTERNS[lab].get(sub)
                if not m:
                    continue
                inds = [v for v, b, z in hits[i : i + n]]
                marks = [
                    j
                    for j in range(max(a - 40, 0), min(end + 41, len(w)))
                    if w[j]
                    in (
                        "سبعة",
                        "سبع",
                        "السبعة",
                        "السبع",
                        "هفت",
                        "اربعة",
                        "اربع",
                        "چهارده",
                        "عشر",
                        "عشرة",
                        "اثني",
                        "اثنا",
                    )
                ]
                rows.append(
                    (
                        p,
                        x.key,
                        lab,
                        *m,
                        sub,
                        end - a,
                        x.refs(inds),
                        " ".join(w[k] for k in inds),
                        int(any(u != v for u, v, z in hits[i : i + n])),
                        x.refs(marks),
                    )
                )


def source(x, pairs, mines):
    p = panel(x)
    w = x.w
    places = [i for i, t in enumerate(w) if t in MINES]

    def kind(i):
        if w[i + 1 : i + 3] == ["امر", "الله"] or w[i + 1 : i + 2] == ["امرالله"]:
            return "full"
        if w[i + 1 : i + 2] in (["الامر"], ["امره"]):
            return "short"
        return "noun"

    tags = [i for i, t in enumerate(w) if t in TAGS]
    ns = [n for n in before(w) if n[3] == "before"]
    for i in places:
        if kind(i) != "noun":
            mines.append(
                (
                    p,
                    x.key,
                    x.loc(i),
                    w[i],
                    kind(i),
                    len(w) - 1 - i,
                    x.refs([a for a, b, z, r in ns if abs(i - a) <= 40]),
                )
            )
    for a, b, z, rel in ns:
        local = [i for i in places if a - 40 <= i <= b + 40]
        clues = [i for i in tags if a - 150 <= i <= b + 150]
        pairs.append(
            (
                p,
                x.key,
                x.loc(a),
                z,
                " ".join(w[a : b + 1]),
                len(w) - 1 - a,
                x.refs(local),
                " ".join(kind(i) for i in local),
                x.refs(clues),
                " ".join(w[i] for i in clues),
            )
        )


def run(it):
    found, distinct, pairs, mines = [], [], [], []
    count = defaultdict(Counter)
    for x in it:
        p = panel(x)
        count[p]["works"] += 1
        search(x, found, distinct)
        source(x, pairs, mines)
    for p, key, lab, m, where, s, span, *r in found:
        count[p][lab + "_" + m] += 1
        if span <= 40:
            count[p][lab + "_" + m + "_40"] += 1
    for p, key, start, end, t, y, r, span, *_ in distinct:
        count[p]["distinct"] += 1
        count[p]["distinct_order"] += y
        count[p]["distinct_reverse"] += r
        if span <= 40:
            count[p]["distinct_40"] += 1
            count[p]["distinct_order_40"] += y
    for p, key, at, z, text, n, near, k, locs, clue in pairs:
        count[p]["before_" + z] += 1
        if "full" in k:
            count[p]["near_full_" + z] += 1
    write(
        "seven-hits.csv",
        "panel id target kind edit order span positions tokens separated counts_near",
        found,
    )
    write(
        "seven-distinct.csv",
        "panel id first last order same reverse span positions all following",
        distinct,
    )
    write("before-names.csv", "panel id at order names remaining near forms clues_at clues", pairs)
    write("mines.csv", "panel id at token kind remaining names_at", mines)
    dump(
        "people.json",
        dict(targets=dict(first=FIRST, twelve=TWELVE, later=LATER, split=SPLIT), counts=count),
    )


if __name__ == "__main__":
    run(inputs(sys.argv[1:]))
