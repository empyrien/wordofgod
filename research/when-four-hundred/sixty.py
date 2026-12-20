"""Can the order of two celestial words supply later terms? See sixty-plan.md."""

from collections import Counter, defaultdict
from itertools import pairwise
from bisect import bisect_right

from corpus import HERE, corpora, write, save, position
from hearing import arguments, verify
from measure import number
from score import sign_tail
from four_places import grouped
from lights import SUN, MOON
from witness import category, FOCUS, REF

BE = ("كان", "يكون")
SAY = ("قال", "يقول")
FLIP = {BE: SAY, SAY: BE}
ORDER = {MOON: BE, SUN: SAY}
NS = {p + n: n for n in ORDER for p in ("", "ال")}


def formulas(w, offset, n):
    for i, x in enumerate(w):
        if x != "ما" or i + 3 >= len(w):
            continue
        if w[i + 2] == "وما":
            a = i + 3
        elif w[i + 2 : i + 4] == ["و", "ما"] and i + 4 < len(w):
            a = i + 4
        else:
            continue
        for kind in ["broad", "full"] if i and w[i - 1] == "علي" else ["broad"]:
            yield (
                kind,
                dict(
                    start=offset + i - int(kind == "full"),
                    end=offset + a,
                    source=position(n, i - int(kind == "full")),
                    at=(w[i + 1], w[a]),
                    joined=int(a == i + 3),
                ),
            )


def frames(ps):
    offset = 0
    pairs = []
    results = defaultdict(list)
    for n, w in ps.items():
        for key, form in formulas(w, offset, n):
            results[key].append(form)
        for art in ("article", "either"):
            names = [
                i
                for i, t in enumerate(w)
                if t in NS and (art == "either" or t.startswith("ال"))
            ]
            for i, j in pairwise(names):
                if NS[w[i]] == NS[w[j]] or j - i > 40:
                    continue
                pairs.append(
                    (art, position(n, i), position(n, j), j + offset, w[i], w[j])
                )
        offset += len(w)
    return pairs, results


def read_rows(g, k, ps):
    group = category(g, k)
    pairs, records = frames(ps)
    info = dict(panel=group, group=g, id=k)
    for f in ("full", "broad"):
        seq = records[f]
        starts = [row["start"] for row in seq]
        source = {x["at"] for x in seq}
        for i, r in enumerate(seq):
            a, b = r["at"]
            follow = (
                seq[i + 1]
                if i + 1 < len(seq) and seq[i + 1]["start"] - r["start"] <= 120
                else None
            )
            x, y = follow["at"] if follow else ("", "")
            form = dict(
                **info,
                frame=f,
                source=r["source"],
                a=a,
                b=b,
                d=number(a, b),
                join=r["joined"],
                known=int((a, b) in FLIP),
                following=follow["source"] if follow else "",
                x=x,
                y=y,
                next_d=number(x, y),
                diff1=number(a, x),
                diff2=number(b, y),
            )
            yield "phrase", form, {}
            if r["at"] in FLIP:
                z = FLIP[r["at"]]
                q = dict(
                    **info,
                    frame=f,
                    test="phrase",
                    source=r["source"],
                    end="",
                    nouns="",
                    sign="+" if r["at"] == BE else "-",
                    forecast=" ".join(z),
                    baseline=" ".join(r["at"]),
                    available=int(bool(follow)),
                )
                answer = dict(
                    actual=" ".join((x, y)) if follow else "",
                    hits=int((x, y) == z),
                    delta=int(
                        number(a, x) == number(b, y) == (60 if r["at"] == BE else -60)
                    ),
                    offset="",
                    pair_in_work=int(set(FLIP) <= source),
                )
                yield "forecast", q, answer
        for manner, i, j, end, a, b in pairs:
            expected = ORDER[NS[a]] + ORDER[NS[b]]
            z = bisect_right(starts, end)
            cand = [t for t in seq[z : z + 2] if t["end"] <= end + 120]
            words = tuple(t for row in cand for t in row["at"])
            q = dict(
                **info,
                frame=f,
                test=manner,
                source=i,
                end=j,
                nouns=a + " " + b,
                sign="+" if NS[a] == MOON else "-",
                forecast=" ".join(expected),
                baseline=" ".join(ORDER[NS[a]] * 2),
                available=len(cand),
            )
            d = 60 if q["sign"] == "+" else -60
            ok = (
                len(words) == 4
                and number(words[0], words[2]) == number(words[1], words[3]) == d
            )
            offsets = len(words) == 4 and all(
                number(t, words[2 * p]) == -300 and number(t, words[2 * p + 1]) == -285
                for p, t in enumerate((a, b))
            )
            ans = dict(
                actual=" ".join(words),
                hits=int(words == expected),
                delta=int(ok),
                offset=int(offsets),
                pair_in_work=int(set(FLIP) <= source),
            )
            yield "forecast", q, ans


def spacing(ps):
    segments = list(ps.values())
    return dict(
        plain=list(map(len, segments)),
        attached=[len(list(grouped(w))) for w in segments],
        split=[
            len(w) + sum(t.startswith("و") and len(t) > 1 for t in w) for w in segments
        ],
        letters=[sum(map(len, w)) for w in segments],
        refrains=[
            sum(tuple(w[i : i + 4]) == REF for i in range(len(w))) for w in segments
        ],
    )


def lengths(g, k, ps, counts):
    panel = category(g, k)
    out = counts[panel]
    p = list(ps.values())
    total_words = sum(map(len, p))
    out["works"] += 1
    out["104"] += int(total_words == 104)
    starts = [bool(w and w[0] == "قد") for w in p]
    if len(p) >= 2 and starts[1]:
        out["q2"] += 1
        out["q2_104"] += int(total_words == 104)
        if len(p) >= 3 and starts[2]:
            out["q23"] += 1
            out["q23_equal"] += int(len(p[1]) == len(p[2]))
            out["q23_104"] += int(total_words == 104)
            out["q23_104_equal"] += int(total_words == 104 and len(p[1]) == len(p[2]))
    first = True
    for i, (a, b) in enumerate(pairwise(p)):
        if not (starts[i] and starts[i + 1]) or min(len(a), len(b)) < 10:
            continue
        yield dict(
            panel=panel,
            id=k,
            paragraph=i + 1,
            first=int(first),
            total=total_words,
            left=len(a),
            right=len(b),
            equal=int(len(a) == len(b)),
        )
        first = False


def tally(cells):
    first = {}
    for r in cells:
        first.setdefault(r["id"], r)
    return dict(
        n=len(cells),
        works=len(first),
        equal=sum(r["equal"] for r in cells),
        equal_first=sum(r["equal"] for r in first.values()),
        lengths=Counter(r["left"] for r in cells if r["equal"]),
    )


def check(items):
    fixed = {}
    for r in items:
        fixed.setdefault(r["id"], r)

    def summ(rows):
        n = sum(r["hits"] for r in rows)
        seq = 2 if rows and rows[0]["test"] != "phrase" else 1
        required = [r for r in rows if r["available"] == seq]
        res = dict(
            n=len(rows),
            works=len({r["id"] for r in rows}),
            available=len(required),
            hits=n,
            delta=sum(r["delta"] for r in rows),
            offsets=sum(int(r["offset"] or 0) for r in rows),
            anywhere=sum(r["pair_in_work"] for r in rows),
            signs=Counter(r["sign"] for r in rows),
        )
        for comp in ("baseline", "be", "say"):

            def guess(r):
                return (
                    r["baseline"]
                    if comp == "baseline"
                    else " ".join((BE if comp == "be" else SAY) * seq)
                )

            win = sum(r["hits"] and r["actual"] != guess(r) for r in rows)
            loss = sum(not r["hits"] and r["actual"] == guess(r) for r in rows)
            res[comp] = dict(
                correct=sum(r["actual"] == guess(r) for r in rows),
                win=win,
                loss=loss,
                tail=sign_tail(win, loss),
            )
        return res

    return dict(first=summ(list(fixed.values())), all=summ(items))


def summary(phrases, forecasts, lines):
    result = {}
    for panel in ("source", "base", "exposed", "added", "BB", "other_BH"):

        def pick(r):
            return (
                r["panel"] in ("base", "exposed", "added")
                if panel == "other_BH"
                else r["panel"] == panel
            )

        res = dict(lines=tally([r for r in lines if pick(r)]))
        for f in ("full", "broad"):
            g = [r for r in phrases if pick(r) and r["frame"] == f]
            pairs = [r for r in g if r["following"]]
            matched = [r for r in pairs if r["d"] != "" and r["d"] == r["next_d"]]
            a = {r["id"] for r in g if (r["a"], r["b"]) == BE}
            b = {r["id"] for r in g if (r["a"], r["b"]) == SAY}
            results = dict(
                n=len(g),
                works=len({r["id"] for r in g}),
                be=sum((r["a"], r["b"]) == BE for r in g),
                say=sum((r["a"], r["b"]) == SAY for r in g),
                both=len(a & b),
                be_works=len(a),
                say_works=len(b),
                adjacent=len(pairs),
                same_difference=len(matched),
                both15=sum(r["d"] == 15 for r in matched),
                distinct_same=sum(r["diff1"] != 0 for r in matched),
            )
            for test in ("phrase", "article", "either"):
                results[test] = check(
                    [
                        r
                        for r in forecasts
                        if pick(r) and r["frame"] == f and r["test"] == test
                    ]
                )
            res[f] = results
        result[panel] = res
    return result


def main(a):
    counts = defaultdict(Counter)
    guesses = []
    answers = []
    phrases = []
    lines = []
    stats = None
    for g, k, ps, lang in corpora(a.base, a.update):
        if a.reveal:
            lines.extend(lengths(g, k, ps, counts))
            if k == FOCUS:
                stats = spacing(ps)
        for mode, q, y in read_rows(g, k, ps):
            if mode == "phrase":
                if a.reveal:
                    phrases.append(q)
                continue
            guesses.append(q)
            if a.reveal:
                answers.append({s: q[s] for s in ("id", "test", "source", "frame")} | y)
    if not a.reveal:
        write(a.out / "sixty-guesses.csv", guesses)
        print("Frozen", len(guesses), "comparisons")
        return
    verify(guesses, HERE / "sixty-guesses.csv")
    results = summary(
        phrases, [p | y for p, y in zip(guesses, answers, strict=True)], lines
    )
    write(a.out / "sixty-answers.csv", answers)
    write(a.out / "sixty-frames.csv", phrases)
    write(a.out / "sixty-lines.csv", lines)
    save(a.out / "sixty.json", dict(results=results, lengths=counts, source=stats))
    print("Verified", len(guesses), "comparisons")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions on")
    main(arguments())
