"""A five-call sequence. Separate register of withheld words and of descriptive windows."""

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise

from corpus import HERE, SEA, corpora, position, read, save, write
from hearing import arguments, mode, verify
from measure import A, T, signature

AH = "اهل"
CAL = "يا"
ADDRESS = {A: T, T: A}
DISCOVERY = {
    "BH08352",
    "BH01847",
    "BH04053",
    "BH00884",
    "BH05577",
    "BH02532",
    "BH00948",
    "BH09507",
}
ULI = "اولي"
MALA = "ملا"
HEADS = [ULI, MALA, AH, MALA, ULI]
OPEN = [ULI, "الابصار"]
SECOND = [MALA, "الاحباب"]
FOURTH = [MALA, "الاصحاب"]
CLOSE = [ULI, "الالباب"]
LOOK = "انظروا"
HEAR = "استمعوا"
HOUSES = {"ملكوت", "عالم"}


def studied():
    used = defaultdict(set)
    for file in ("predictions.csv", "parallel-guesses.csv"):
        for r in read(HERE / file):
            if r["test"] not in {
                "noun",
                "noun_restricted",
                "pair",
                "pair_plus_after",
                "station",
                "title",
                "title_single",
                "unmarked_single",
                "other_frame",
                "coordination",
            }:
                continue
            used[r["id"]].update(r["start"].split())
    for r in read(SEA / "echo-pairs.csv"):
        if r["id"].startswith("BH"):
            for i in (int(r["start"]), int(r["start"]) + int(r["distance"])):
                used[r["id"]].add(r["paragraph"] + "." + str(i))
    return used


def where(words, t):
    return [i for i, x in enumerate(words) if x == t]


def following(locations, i, limit=40):
    pos = bisect_right(locations, i)
    if pos < len(locations) and locations[pos] - i <= limit:
        return locations[pos]
    return None


def flat(ps):
    coords = []
    w = []
    for n, words in ps.items():
        coords.extend(position(n, j) for j, t in enumerate(words))
        w.extend(words)
    return w, coords


def token(w, j):
    return w[j] if 0 <= j < len(w) else "∅"


def known(k, w):
    return k in DISCOVERY or "ملكوت التبيان يا اهل البهاء" in " ".join(w[:40])


def fit(w, prob):
    ya = where(w, CAL)
    for name, items in {
        "head": ya,
        "ahl": [i + 1 for i in ya if token(w, i + 1) == AH],
        "any": where(w, AH),
    }.items():
        prob[name].update(sorted({w[j + 1] for j in items if j + 1 < len(w)}))


def shape(heads):
    letters = {}
    return "".join(letters.setdefault(t, chr(65 + len(letters))) for t in heads)


def compact(lst):
    return all(b - a <= 40 for a, b in pairwise(lst))


def examine(k, g, ps, prior, choices):
    w, xy = flat(ps)
    subject = "BB" if g == "BB" else ("example" if known(k, w) else "BH")
    base = dict(panel=subject, group=g, id=k)
    calls = where(w, CAL)
    ahl = where(w, AH)
    nouns = [i for i, t in enumerate(w) if t in ADDRESS]
    steps = where(w, "قد")
    end = where(w, "كذلك")
    events = []
    counts = Counter()
    obs = []

    def loc(j):
        return xy[j] if 0 <= j < len(w) else "end" + str(j - len(w) + 1)

    def word(j):
        return token(w, j)

    def guess(kind, j, gap, expected, baseline, source, other="", detail=""):
        probe = " ".join(word(v) for v in range(j, j + gap))
        masked = " ".join(w[max(0, j - 6) : j] + ["_"] * gap + w[j + gap : j + gap + 6])
        test = dict(
            **base,
            test=kind,
            source=loc(source),
            start=loc(j),
            gap=gap,
            forecast=expected,
            baseline=baseline,
            bab=other,
            detail=detail,
            prior=int(any(loc(v) in prior for v in range(j, j + gap))),
            masked=signature(masked),
        )
        events.append(
            (
                j,
                test,
                dict(
                    id=k,
                    test=kind,
                    start=loc(j),
                    actual=probe,
                    right=int(probe == expected),
                    base=int(probe == baseline),
                ),
            )
        )

    def record(kind, i, j, cue="", result="", gap="", tag="", flags="", heads=""):
        obs.append(
            dict(
                **base,
                kind=kind,
                start=loc(i),
                end=loc(j),
                cue=cue,
                result=result,
                gap=gap,
                tag=tag,
                flags=flags,
                heads=heads,
            )
        )

    def triple(j):
        return [word(j + 1), word(j + 2)]

    for p, i in enumerate(nouns):
        t = w[i]
        if p:
            h = nouns[p - 1]
            if i - h <= 120:
                record(
                    "distance",
                    h,
                    i,
                    w[h],
                    t,
                    i - h,
                    "same" if w[h] == t else ("+" if t == T else "-"),
                )
        if t == T:
            record(
                "tibyan",
                i - 1 if i else i,
                i,
                word(i - 1),
                t,
                "",
                "call"
                if w[max(i - 2, 0) : i] == [CAL, AH]
                else ("people" if word(i - 1) == AH else ""),
                " ".join(w[max(0, i - 3) : i]),
            )
        if word(i - 1) in HOUSES:
            counts["world"] += 1
            for seq, task in ((calls, "world_call"), (ahl, "world_people")):
                q = following(seq, i)
                if q is None or (seq is calls and word(q + 1) != AH):
                    counts[task + "_no_slot"] += 1
                    continue
                j = q + 2 if seq is calls else q + 1
                guess(
                    task,
                    j,
                    1,
                    ADDRESS[t],
                    t,
                    i,
                    choices["ahl" if seq is calls else "any"],
                    word(i - 1),
                )
    for p, i in enumerate(calls):
        j = following(calls, i)
        for cmd, nextcmd, test in ((LOOK, HEAR, "look"), (HEAR, LOOK, "listen")):
            if word(i - 1) == cmd:
                if j is not None:
                    guess(test, j - 1, 1, nextcmd, cmd, i)
                else:
                    counts[test + "_no_next"] += 1
        if word(i + 2) == T:
            for rule, trigger in (
                ("after_tibyan", True),
                ("look_people", word(i - 1) == LOOK and word(i + 1) == AH),
            ):
                if trigger:
                    if j is not None and j - 1 > i + 2:
                        guess(rule, j - 1, 1, HEAR, LOOK, i)
                    else:
                        counts[rule + "_no_next"] += 1
        for half, stop, skip, task in [
            (OPEN, CLOSE, 4, "outside"),
            (SECOND, FOURTH, 2, "inside"),
        ]:
            if triple(i) == half:
                rows = calls[p : p + skip + 1]
                if len(rows) == skip + 1 and compact(rows) and rows[-1] > i + 2:
                    guess(
                        task,
                        rows[-1],
                        3,
                        " ".join([CAL] + stop),
                        " ".join([CAL] + half),
                        i,
                    )
                else:
                    counts[task + "_no_target"] += 1
        rows = calls[p : p + 5]
        if len(rows) != 5:
            continue
        heads = [word(j + 1) for j in rows]
        near = compact(rows)
        definite = all(word(j + 2).startswith("ال") for j in rows)
        tags = []
        if near:
            tags.append("near")
        if definite:
            tags.append("article")
        if len(calls) == 5:
            tags.append("whole")
        if heads == HEADS:
            tags.append("exact")
        record(
            "window",
            i,
            rows[-1],
            " ".join(map(str, [b - a for a, b in pairwise(rows)])),
            shape(heads),
            rows[-1] - i,
            len(calls),
            " ".join(tags),
            " ".join(heads),
        )
        if not near:
            continue
        a, b, c, d, e = heads
        if len({a, b, c}) == 3 and b == d:
            guess(
                "close", rows[-1] + 1, 1, a, b, i, choices["head"], " ".join(heads[:4])
            )
        if c == AH and a == e and b == d and len({a, b, c}) == 3:
            idx = rows[2] + 2
            sources = [h for h in nouns if 0 < idx - h <= 40]
            if sources and idx < rows[3]:
                src = sources[-1]
                guess(
                    "middle",
                    idx,
                    1,
                    ADDRESS[w[src]],
                    w[src],
                    src,
                    choices["ahl"],
                    " ".join(heads),
                )
            else:
                counts["middle_no_source"] += 1
        if (
            [triple(j) for j in rows[:2]] == [OPEN, SECOND]
            and c == AH
            and triple(rows[3]) == FOURTH
        ):
            guess(
                "finish",
                rows[-1],
                3,
                " ".join([CAL] + CLOSE),
                " ".join([CAL] + OPEN),
                i,
            )
    for p, i in enumerate(steps):
        group = steps[p : p + 6]
        if len(group) != 6:
            continue
        counts["six_possible"] += 1
        q = following(end, group[-1])
        if q is None or (p + 6 < len(steps) and steps[p + 6] < q) or not compact(group):
            continue
        bounds = list(pairwise(group + [q]))
        lengths = [b - a for a, b in bounds]
        lines = [[h for h in calls if a <= h < b] for a, b in bounds]
        heads = [word(h + 1) for line in lines for h in line]
        record(
            "six",
            i,
            q,
            " ".join(map(str, lengths)),
            shape(heads),
            q - i,
            "first" if p == 0 else "later",
            " ".join(map(str, map(len, lines))),
            " ".join(heads),
        )
    marked = set()
    out = []
    for j, row, ans in sorted(events, key=lambda e: (e[1]["test"], e[0])):
        row["first"] = int(row["test"] not in marked)
        marked.add(row["test"])
        out.append((row, ans))
    return out, obs, counts, subject


def data(source):
    used = studied()
    freq = defaultdict(Counter)
    counters = defaultdict(Counter)
    guesses = []
    notes = []
    bab = []
    choices = {}

    def process(g, k, ps):
        tests, records, counts, sub = examine(k, g, ps, used[k], choices)
        guesses.extend(tests)
        notes.extend(records)
        counters[sub].update(counts)
        counters[sub]["works"] += 1

    for g, k, ps, lang in source:
        if g == "BB":
            fit(flat(ps)[0], freq)
            bab.append((g, k, ps))
        else:
            if not choices:
                choices = {t: mode(v) for t, v in freq.items()}
                for item in bab:
                    process(*item)
                bab.clear()
            process(g, k, ps)
    guesses.sort(key=lambda t: (t[0]["test"], t[0]["id"]))
    notes.sort(key=lambda t: (t["kind"], t["id"]))
    return (
        [r for r, a in guesses],
        [a for r, a in guesses],
        notes,
        dict(modes=choices, coverage=dict(counters)),
    )


def main(a):
    pred, ans, notes, counts = data(corpora(a.base, a.update))
    if a.reveal:
        verify(pred, HERE / "five-guesses.csv")
        write(a.out / "five-answers.csv", ans)
        write(a.out / "five-structure.csv", notes)
        save(a.out / "five-scope.json", counts)
        print("Matched", len(pred), "guesses.")
    else:
        write(a.out / "five-guesses.csv", pred)
        print("Saved", len(pred), "calls.")
        print(Counter(r["test"] for r in pred if r["panel"] == "BH" and r["first"]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main(arguments())
