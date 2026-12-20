"""Paired clauses, identical refrain. Retain short, unmatched and ambiguous words."""

from collections import Counter
from fractions import Fraction
from itertools import groupby, takewhile
from math import comb
from corpus import corpora, position, write, save, HERE
from measure import number, signature
from hearing import arguments, verify
from score import sign_tail
from parallel import insertion

REF = ("انه", "لا", "اله", "الا")
EARLY = {"القمر", "الشمس", "النجم", "السماء"}
FOCUS = "BH08342"


def category(g, k):
    if k == FOCUS:
        return "source"
    return {"unlisted": "base", "recorded": "base"}.get(g, g)


def pair(w, end):
    if end < 4:
        return None
    if end >= 5 and w[end - 3] == "و":
        return end - 5, "space"
    if len(w[end - 2]) >= 2 and w[end - 2].startswith("و"):
        return end - 4, "join"
    return None


def detach(word):
    return word[1:] if word.startswith("و") and len(word) > 1 else word


def read_pair(w, h):
    p = pair(w, h)
    if not p:
        return None
    i, form = p
    a = w[i]
    b = w[h - 2]
    noun = w[i + 1]
    other = w[h - 1]
    x = detach(a)
    y = b if form == "space" else b[1:]
    return i, form, a, b, noun, other, x, y


def change(a, b):
    if not a or not b:
        return "missing"
    if b == a + "ت":
        return "+"
    if a == b + "ت":
        return "-"
    if a == b:
        return "="
    return "other"


def extension(x, d):
    if not x:
        return ""
    if d == "+":
        return x + "ت"
    return x[:-1] if d == "-" and x.endswith("ت") else ""


def examine(g, k, ps):
    prev = {}
    ofs = 0
    segment = 0
    prevpos = 0
    for n, w in ps.items():
        for h in range(len(w) + 1):
            i = pair(w, h)
            tagged = tuple(w[h : h + 4]) == REF
            if not tagged and not i:
                continue
            p = read_pair(w, h)
            if p:
                loc, fmt, a, b, noun, other, x, y = p
            else:
                loc, fmt, a, b, noun, other, x, y = h, "absent", "", "", "", "", "", ""
            eligible = bool(p and noun.startswith("ال") and other.startswith("ال"))
            for kind, active in (("refrain", tagged), ("article", eligible)):
                if not active:
                    continue
                index = ofs + h
                near = kind in prev and 0 < index - prev[kind][0] <= 40
                before = prev[kind][1] if near else ""
                if kind == "refrain":
                    if not near:
                        segment += 1
                        prevpos = 0
                    prevpos += 1
                pred = (
                    "+"
                    if kind == "refrain" and near
                    else (before if before in ("+", "-") else "")
                )
                site = dict(
                    panel=category(g, k),
                    group=g,
                    id=k,
                    mode=kind,
                    anchor=position(n, h),
                    segment=segment if kind == "refrain" else "",
                    step=prevpos if kind == "refrain" else "",
                    form=fmt,
                    start=position(n, loc) if p else "",
                    target=position(n, h - 2) if p else "",
                    left=a,
                    given=x,
                    noun=noun,
                    noun2=other,
                    early=int(noun in EARLY or other in EARLY),
                    previous=before,
                    forecast=pred,
                    word=extension(x, pred),
                    masked=signature(
                        " ".join(
                            w[max(0, loc - 4) : max(h - 2, 0)]
                            + ["_"]
                            + w[max(h - 1, 0) : h + 4]
                        )
                    )
                    if p
                    else "",
                )
                sign = change(x, y)
                answer = dict(
                    id=k,
                    mode=kind,
                    anchor=site["anchor"],
                    actual=b,
                    second=y,
                    comparison=sign,
                    keep=change(a, y),
                    written=number(a, b),
                    delta=number(x, y),
                    one_t=int(insertion(x, y) or insertion(y, x)),
                )
                yield site, answer
                prev[kind] = (index, sign)
        ofs += len(w)


def first(rows):
    d = {}
    for r in rows:
        d.setdefault(r["id"], r)
    return list(d.values())


def summary(rows):
    actual = Counter(r["comparison"] for r in rows)
    plus = sum(r["delta"] == 400 for r in rows)
    minus = sum(r["delta"] == -400 for r in rows)
    return dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        actual=actual,
        plus=plus,
        minus=minus,
        other_plus=plus - actual["+"],
        other_minus=minus - actual["-"],
        space=sum(r["form"] == "space" for r in rows),
        join=sum(r["form"] == "join" for r in rows),
        literal_plus=sum(r["written"] == 400 for r in rows),
        literal_minus=sum(r["written"] == -400 for r in rows),
    )


def metric(rows):
    t = summary(rows)
    good = [r["comparison"] == r["forecast"] for r in rows]
    numeric = [r["delta"] == (400 if r["forecast"] == "+" else -400) for r in rows]
    t.update(
        right=sum(good),
        number=sum(numeric),
        contexts=len({r["masked"] for r, h in zip(rows, good) if h}),
        directions=Counter(r["forecast"] for r, h in zip(rows, good) if h),
    )
    for k in ("+", "-", "="):
        v = [r["comparison"] == k for r in rows]
        win = sum(a > b for a, b in zip(good, v))
        loss = sum(a < b for a, b in zip(good, v))
        t[k] = dict(win=win, loss=loss, tail=sign_tail(win, loss))
    return t


def runs(d, mode):
    summary_rows = []
    for k, sub in groupby(d, key=lambda r: r["id"]):
        items = list(sub)
        if mode == "refrain":
            lines = [list(v) for _, v in groupby(items, key=lambda r: r["segment"])]
        else:
            lines = []
            for r in items:
                if not r["previous"]:
                    lines.append([])
                lines[-1].append(r)
        for line in lines:
            signs = [r["comparison"] for r in line]
            count = Counter(signs)
            n = len(line)
            if n < 2:
                continue
            initial = signs[0]
            h = (
                len(list(takewhile(lambda x: x == initial, signs)))
                if initial in ("+", "-")
                else 0
            )
            fixed = (
                Fraction(sum(comb(count[v], h) for v in ("+", "-")), comb(n, h))
                if h
                else Fraction(1)
            )
            summary_rows.append(
                dict(
                    panel=line[0]["panel"],
                    id=k,
                    mode=mode,
                    start=line[0]["anchor"],
                    n=n,
                    plus=count["+"],
                    minus=count["-"],
                    opening_run=h,
                    peak=max(
                        (len(list(z)) for v, z in groupby(signs) if v in ("+", "-")),
                        default=0,
                    ),
                    p=str(fixed),
                    sequence="".join(
                        {"+": "+", "-": "-", "=": "=", "missing": "?", "other": "."}[x]
                        for x in signs
                    ),
                )
            )
    return summary_rows


def summarize(rows):
    counts = {}
    seq = []
    for panel in ("source", "base", "added", "exposed", "BB", "other_BH"):
        subset = [
            r
            for r in rows
            if (
                r["panel"] in ("base", "added", "exposed")
                if panel == "other_BH"
                else r["panel"] == panel
            )
        ]
        for cat in ("refrain", "article"):
            d = [r for r in subset if r["mode"] == cat]
            result = summary(d)
            stats = runs(d, cat)
            if panel != "other_BH":
                seq.extend(stats)
            result.update(
                segments=len(stats),
                multi=sum(t["plus"] + t["minus"] >= 2 for t in stats),
                highest=max((t["peak"] for t in stats), default=0),
                opening=Counter(t["opening_run"] for t in stats),
                three=sum(t["peak"] >= 3 for t in stats),
                prior_early=summary([r for r in d if r["early"]]),
            )
            tests = [r for r in d if r["forecast"]]
            for condition, group in [
                ("direction", tests),
                ("after_plus", [r for r in tests if r["previous"] == "+"]),
                ("new_nouns", [r for r in tests if not r["early"]]),
                ("from_minus", [r for r in tests if r["previous"] == "-"]),
            ]:
                result[condition] = dict(all=metric(group), first=metric(first(group)))
            counts[panel + "." + cat] = result
    return counts, seq


def main(a):
    guesses = []
    answers = []
    for g, k, ps, lang in corpora(a.base, a.update):
        for q, y in examine(g, k, ps):
            guesses.append(q)
            if a.reveal:
                answers.append(y)
    if not a.reveal:
        write(a.out / "witness-guesses.csv", guesses)
        print("Sealed", len(guesses), "positions")
        return
    verify(guesses, HERE / "witness-guesses.csv")
    joined = [p | t for p, t in zip(guesses, answers, strict=True)]
    scores, streaks = summarize(joined)
    write(a.out / "witness-answers.csv", answers)
    write(a.out / "witness-runs.csv", streaks)
    save(a.out / "witness.json", scores)
    print("Scored", len(guesses), "positions")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required.")
    main(arguments())
