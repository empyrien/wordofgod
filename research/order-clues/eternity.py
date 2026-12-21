"""Check the specific two invocations before generalizing from their echo.
Starting positions in outputs are 1-based. Half-open spans internal only.
"""

from collections import Counter, defaultdict
import re
import sys
from number_lookup import write
from epistle_openings import letters, ORDER
from epistle_reflection import axis, ALL
from nine_frame import books
from stage import read

STRICT = {"ازل": "الازلالايزول", "ابد": "الابدالايزول"}
# No arbitrary substitutions. An article (or none) before either part,
# isolated extra hamza on initial alif or instead of it, and alternate tails.
REX = re.compile(
    r"و?(?:ال)?(?:اء|ء|ا)(زل|بد)(?:الايزول|اللايزول|اللميزل|لايزول|ايزول|لميزل|يزول)"
)


def incipit(docs, i):
    return docs[i]["words"][2:]


def runs(names):
    return "".join(names)


def cuts(parts):
    return [
        dict(start=a + 1, stop=b, t=runs(parts[a:b]))
        for a in range(len(parts))
        for b in range(a + 1, len(parts) + 1)
        if len(runs(parts[a:b])) == 12
    ]


def spellings(w):
    # Rely on the word sequence, not raw substring hits inside other words.
    for i, t in enumerate(w):
        if t[:1] not in ("ا", "ء", "و"):
            continue
        text = ""
        for j in range(i, min(i + 16, len(w))):
            text += w[j]
            if len(text) > 16:
                break
            if len(text) < 7:
                continue
            m = REX.fullmatch(text)
            if m:
                kind = "ا" + m[1]
                level = 0 if text == STRICT[kind] else 1 if text == "و" + STRICT[kind] else 2
                yield i, j + 1, kind, level


def hit(docs):
    ans = []
    for j in docs:
        t = incipit(docs, j)
        sub = cuts(t)
        strings = {runs(t), runs(t[:2]), runs(t[-2:])} | {s["t"] for s in sub}
        for i, d in docs.items():
            w = d["body"]
            for start in range(len(w)):
                text = ""
                for end in range(start, min(start + len(runs(t)) + 1, len(w))):
                    text += w[end]
                    if len(text) > len(runs(t)) + 1:
                        break
                    for prefix in ("", "و"):
                        x = text[len(prefix) :]
                        if text.startswith(prefix) and x in strings:
                            ans.append(
                                dict(
                                    source=j,
                                    body=i,
                                    at=start + 1,
                                    end=end + 1,
                                    words=w[start : end + 1],
                                    prefix=prefix,
                                    entire=x == runs(t),
                                    first=x == runs(t[:2]),
                                    last=x == runs(t[-2:]),
                                    twelve=len(x) == 12,
                                    delta171=start + 1 - 171,
                                )
                            )
    by = {}
    for waw in (False, True):
        for field in ("entire", "first", "last", "twelve"):
            pairset = {
                (u["source"], u["body"]) for u in ans if u[field] and (waw or not u["prefix"])
            }
            by[field + (".waw" if waw else "")] = dict(
                all19={
                    a: sum((x, y) in pairset for i, j in axis(a) for x, y in ((i, j), (j, i)))
                    for a in ALL
                },
                remove_2_18={
                    a: sum(
                        (x, y) in pairset
                        for i, j in axis(a)
                        if i not in (2, 18) and j not in (2, 18)
                        for x, y in ((i, j), (j, i))
                    )
                    for a in ALL
                },
            )
    return dict(rows=ans, axes=by)


def transfers(k, w, at, items, same):
    groups = defaultdict(list)
    for r in items:
        groups[at(r[0])[0] if same else 0].append(r)
    result = []
    for group in groups.values():
        i, j, form, lvl = group[0]
        loc = at(i)
        if (loc[1] if same else i + 1) > 80:
            continue
        opposite = next((t for t in group[1:] if t[2] != form), None)
        row = dict(
            id=k,
            loc=loc,
            kind=form,
            words=w[i:j],
            next=group[1][2] if len(group) > 1 else None,
            opposite=at(opposite[0]) if opposite else None,
        )
        # A body starts with the next paragraph after a standalone invocation,
        # permitting an initial huwa in its own title, as in the 20th letter.
        begin = i - loc[1] + 1
        if (
            w[begin:i] in (["بسم", "الله"], ["هو", "بسم", "الله"])
            and j < len(w)
            and at(j)[0] != loc[0]
        ):
            row["after_invocation"] = [
                dict(
                    at=at(p),
                    word=p - j + 1,
                    letter=len(runs(w[j:p])) + 1,
                    kind=r,
                    within_w=abs(p - j + 1 - 171) <= 5,
                    within_l=abs(len(runs(w[j:p])) + 1 - 171) <= 5,
                )
                for p, q, r, m in items
                if p >= j
            ]
        result.append(row)
    return result


def survey(paths):
    hist = defaultdict(Counter)
    precise = []
    other = defaultdict(Counter)
    transfer = defaultdict(list)
    for k, w, at in books(paths):
        g = k[:2]
        hist[g]["records"] += 1
        for i, t in enumerate(w):
            if t in ("الثاء", "والثاء") and i + 1 < len(w):
                other[g][w[i + 1]] += 1
        joined = runs(w)
        if "يزول" not in joined and "يزل" not in joined:
            continue
        items = list(spellings(w))
        if not items:
            continue
        for i, j, form, lvl in items:
            hist[g][form + "." + str(lvl)] += 1
            precise.append(
                dict(
                    id=k,
                    loc=at(i),
                    words=w[i:j],
                    form=form,
                    level=lvl,
                    position=i + 1,
                    after=w[i - 1] if i else None,
                    before=w[j] if j < len(w) else None,
                    after_tha=bool(i and w[i - 1] in ("الثاء", "والثاء")),
                    cross=at(j - 1)[0] != at(i)[0],
                )
            )
        if k not in ORDER:
            for name, h in [("strict", 0), ("attached", 1), ("broad", 2)]:
                for same in (False, True):
                    transfer[g + "." + name + (".paragraph" if same else ".work")].extend(
                        transfers(k, w, at, [r for r in items if r[3] <= h], same)
                    )
    return dict(
        counts=hist,
        matches=precise,
        tests=transfer,
        after_tha={
            g: dict(n=sum(t.values()), azal=t["الازل"], abad=t["الابد"], top=t.most_common(12))
            for g, t in other.items()
        },
    )


def selftest():
    for q, v in STRICT.items():
        for i in range(1, len(v)):
            assert [(s, e, t, l) for s, e, t, l in spellings([v[:i], v[i:]]) if l == 0] == [
                (0, 2, q, 0)
            ]
        assert (0, len(v), q, 0) in list(spellings(list(v)))
        assert list(spellings(["و" + v])) == [(0, 1, q, 1)]
        assert not list(spellings(["ل" + v, v + "ه"]))


def main(paths):
    selftest()
    docs = letters(paths)
    plain = [q for k, n, t in read(paths[0]) if k == ORDER[17] and n > 3 for q in t.split()]
    w = docs[18]["body"]
    assert w.index("الازل") + 1 == 171
    return dict(
        series=hit(docs),
        position18=dict(
            joined=w.index("الازل") + 1,
            raw=plain.index("الازل") + 1,
            letter=len(runs(w[:170])) + 1,
            window={j: w[j - 1] for j in range(166, 177)},
        ),
        survey=survey(paths),
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
