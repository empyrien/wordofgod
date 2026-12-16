"""Does literal repetition count the links to earlier or later appearances?
Orders are the written orders. All displayed addresses are 1-based.
"""

import sys, re
from collections import Counter, defaultdict
from functools import lru_cache
from nine_frame import books, ORDER
from number_lookup import write

GO = ("من", "يظهر", "من")
END = ("من", "يظهره", "الله")
BEFORE = ("اوتوا", "كتاب", "من", "ظهر", "من", "قبلك")
BACK = ("من", "ظهر", "من", "قبل", "قبلك")
WORDS = ("بعد", "قبل")
KNOWN = ("BB00654", "BB00005")
ORDS = {
    2: ("الثاني", "الثانية", "الثانيه"),
    3: ("الثالث", "الثالثة", "الثالثه"),
    4: ("الرابع", "الرابعة", "الرابعه"),
    5: ("الخامس", "الخامسة", "الخامسه"),
    6: ("السادس", "السادسة"),
    7: ("السابع", "السابعة"),
    8: ("الثامن", "الثامنة"),
    9: ("التاسع", "التاسعة"),
    10: ("العاشر", "العاشرة"),
}
UNITS = "الحادي الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع".split()
for h, t in enumerate(UNITS, 11):
    ORDS[h] = (t + " عشر", t + "عشر", t + " العشر")
RANK = {s: n for n, items in ORDS.items() for s in items}
GLOSS = re.compile("ظه[رو]|يظهر|مظهر|كتاب|الكتب|اظهر|نزل|بعث|رسل|منزل")
SUFFIX = r"(?:ه|ها|هما|ك|كما|كم|كن|هم|هن|نا|ي|ان|ين|ا)?"
ENDS = {base: re.compile(base + SUFFIX + "$") for base in WORDS}


@lru_cache(4096)
def leading(t):
    return t[1:] if t[:1] in ("و", "ف") else t


def positions(w, s):
    return [i for i, x in enumerate(w) if x == s[0] and tuple(w[i : i + len(s)]) == s]


def seq(w, i, base):
    j = i
    while j < len(w) and w[j] == base:
        j += 1
    return j


def runs(w, flex):
    i = 0
    while i < len(w) - 1:
        s = w[i]
        base = leading(s) if flex else s
        if base not in WORDS:
            i += 1
            continue
        j = seq(w, i + 1, base)
        if flex and j < len(w) and w[j] != base and ENDS[base].fullmatch(w[j]):
            j += 1
        if j - i > 1:
            yield i, j, base
        i = j


def ordinal(w):
    for i, t in enumerate(w[:-1]):
        if leading(t) not in ("ظهور", "الظهور", "بظهور", "بالظهور", "لظهور", "للظهور"):
            continue
        for n in (2, 1):
            code = " ".join(w[i + 1 : i + 1 + n])
            if code in RANK:
                yield i, RANK[code]
                break


def forward(w):
    for i, t in enumerate(w):
        if t != "بعد" or (i and w[i - 1] == "بعد"):
            continue
        j = seq(w, i, "بعد")
        before = tuple(w[max(0, i - 3) : i])
        after = tuple(w[j : j + 3])
        if before == GO or after == END:
            yield i, j, before == GO, after == END


def tag(k):
    return k if k in KNOWN else k[:2]


def check(paths):
    counts = defaultdict(Counter)
    records = defaultdict(list)

    def keep(g, kind, entry):
        records[g + "." + kind].append(entry)

    for k, w, at in books(paths):
        g = tag(k)
        c = counts[g]
        c["works"] += 1
        c["tokens"] += len(w)

        def loc(i):
            return [k, *at(i)]

        def quote(i, j, pre=4, post=4):
            return " ".join(w[max(i - pre, 0) : j + post])

        for flex in (False, True):
            mode = "flex" if flex else "exact"
            for i, j, b in runs(w, flex):
                context = quote(i, j, 12, 12)
                mark = "subject" if GLOSS.search(context) else "other"
                c[f"{mode}.{b}.{mark}.{j - i}"] += 1
                row = dict(
                    loc=loc(i),
                    n=j - i,
                    base=b,
                    category=mark,
                    end=loc(j - 1),
                    crosses=at(i)[0] != at(j - 1)[0],
                    text=quote(i, j),
                )
                keep(g, mode, row)
        for t in WORDS:
            c["single_or_more." + t] += w.count(t)
        f = list(forward(w))
        for i, j, l, r in f:
            if l:
                c["open_forward"] += 1
            if r:
                c["end_forward"] += 1
            if l and r:
                c[f"both_forward.{j - i}"] += 1
            row = dict(
                loc=loc(i),
                n=j - i,
                both=l and r,
                start=l,
                anchor=r,
                crosses=at(i - 3 if l else i)[0] != at(j + 2 if r else j - 1)[0],
                text=quote(i, j),
            )
            keep(g, "forward", row)
        o = list(ordinal(w))
        for h, (a, n) in enumerate(o):
            c["ordinals"] += 1
            stop = min(len(w), a + 61, o[h + 1][0] if h + 1 < len(o) else len(w))
            seen = [(i, j) for i, j, l, r in f if l and r and a < i - 3 and j + 3 <= stop]
            match = seen[0][1] - seen[0][0] if seen else None
            c["ordinal_opportunity"] += int(bool(seen))
            c["ordinal_right"] += int(match == n - 1)
            keep(
                g,
                "ordinal",
                dict(
                    loc=loc(a),
                    rank=n,
                    expected=n - 1,
                    observed=match,
                    adjacent=quote(a, a + 2, 2, 3),
                    instances=[[loc(i), j - i] for i, j in seen],
                ),
            )
        backwards = positions(w, BEFORE)
        loc_back = positions(w, BACK)
        for i in backwards:
            c["back_start"] += 1
            j = i + len(BEFORE)
            matches = [x for x in loc_back if j <= x and x + len(BACK) <= j + 25]
            c["back_right"] += int(bool(matches))
            keep(
                g,
                "back",
                dict(
                    loc=loc(i),
                    found=[loc(x) for x in matches],
                    context=quote(i, j, 1, min(17, len(w) - j)),
                ),
            )
        c["back_end"] += len(loc_back)
        for i in loc_back:
            keep(g, "other_back", dict(loc=loc(i), context=quote(i, i + len(BACK))))
        for i in positions(w, GO + ("بعد",) + GO + ("بعد",)):
            c["nested"] += 1
            keep(g, "nested", dict(loc=loc(i), text=quote(i, i + 8, 2, 4)))

        # Count ALL adjacent pairs of maximal runs for identical local cues.
        # Singletons can be the start of a staircase. Do not pair over a
        # change of work or count a run's overlapping suffixes.
        for side in WORDS:
            prev = {}
            for i, t in enumerate(w):
                if t != side or i == 0 or w[i - 1] == side:
                    continue
                j = seq(w, i, side)
                if not 3 <= i < j <= len(w) - 3:
                    continue
                for width in [3, 1]:
                    cue = (width, tuple(w[i - width : i]), tuple(w[j : j + width]))
                    old = prev.get(cue)
                    if old and i - old[0] <= 200:
                        a, b = old
                        delta = (j - i) - (b - a)
                        name = f"stair.{width}.{side}"
                        c[name + ".n"] += 1
                        c[
                            name
                            + (
                                ".up"
                                if delta == 1
                                else ".same"
                                if not delta
                                else ".down"
                                if delta == -1
                                else ".other"
                            )
                        ] += 1
                        if max(b - a, j - i) > 1:
                            keep(
                                g,
                                "stair",
                                dict(
                                    loc=loc(a),
                                    dest=loc(i),
                                    first=b - a,
                                    second=j - i,
                                    width=width,
                                    side=side,
                                    quote=quote(a, b, width, width),
                                ),
                            )
                    prev[cue] = (i, j)
    for g in (*ORDER, *KNOWN):
        print(
            g,
            dict(
                (h, n)
                for h, n in counts[g].items()
                if n and not h.startswith(("stair.", "flex.", "single", "tokens"))
            ),
        )
    assert [r["observed"] for r in records["BB00654.ordinal"] if 3 <= r["rank"] <= 5] == [2, 2, 3]
    assert counts["BB00654"]["back_right"] == 2
    return dict(counts=dict(counts), records=dict(records))


if __name__ == "__main__":
    write(check(sys.argv[1:4]), sys.argv[4])
