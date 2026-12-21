"""Follow-up noun and value forecasts without conditioning on a change."""

from collections import Counter, defaultdict
from corpus import HERE, corpora, read, save, write, position
from hearing import arguments, mode, mask, verify
from measure import A, T, MARK, last, number

TITLES = set("اهل ملا اصحاب كتاب دين قوم امة امه امم".split())
NOUNS = {A, T}


def title(w, i):
    return i > 0 and (
        w[i - 1] in TITLES
        or (i >= 2 and w[i - 2 : i] in (["نزل", "في"], ["انزل", "في"]))
    )


def exclusions():
    cut = {"BH01847", "BH04053", "BH00884", "BH05577", "BH02532"}
    seen = set()
    for row in read(HERE / "predictions.csv"):
        if (
            row["test"] in ("noun", "noun_restricted", "pair", "pair_plus_after")
            and row["group"] != "exposed"
        ):
            cut.add(row["id"])
        if row["test"] == "paired_stem":
            seen.add(row["id"])
    return cut, seen


def native_frame(w, i):
    return tuple(w[i - 2 : i])


def sites(ps):
    """Track consecutive occurrences, including equal endings and those at paragraph ends."""
    prev = None
    frames = {}
    offset = 0
    for n, w in ps.items():
        for i in range(len(w) + 1):
            if i < len(w) and w[i] in NOUNS:
                marked = title(w, i)
                yield (
                    "title_single" if marked else "unmarked_single",
                    [(n, i)],
                    "",
                    A if marked else "",
                    "افق" if i and w[i - 1] == "افق" else "",
                    "",
                )
                if prev:
                    index, m, j, left = prev
                    if offset + i - index <= 120 and left != marked:
                        h = ps[m][j - 1 : j] if marked else w[i - 1 : i]
                        yield (
                            "title",
                            [(m, j), (n, i)],
                            "+" if left else "-",
                            " ".join((A, T) if left else (T, A)),
                            "افق" if h == ["افق"] else "",
                            "",
                        )
                prev = (offset + i, n, i, marked)
            if i < 2:
                continue
            f = native_frame(w, i)
            if max(map(len, f)) < 3:
                continue
            previous = frames.get(f)
            frames[f] = (n, i, offset + i)
            if not previous:
                continue
            m, j, h = previous
            if j == len(ps[m]) or offset + i - h < 3:
                continue
            x = ps[m][j]
            origin = position(m, j)
            if x in NOUNS:
                test = "coordination" if f[1] == "و" else "other_frame"
                yield (
                    test,
                    [(n, i)],
                    "+" if x == A else "-",
                    T if x == A else A,
                    " ".join(f),
                    origin,
                )
            if i == len(w):
                continue
            left_cue, s = last(ps[m], j, MARK, 8)
            r, t = last(w, i, MARK, 8)
            if s and t and s != t and (n != m or j != r):
                yield (
                    "number",
                    [(m, j), (n, i)],
                    t,
                    "400" if t == "+" else "-400",
                    " ".join(f),
                    position(m, left_cue) + " " + position(n, r),
                )
        offset += len(w)


def insertion(x, y):
    if len(x) + 1 != len(y):
        return False
    return any(c == "ت" and y[:i] + y[i + 1 :] == x for i, c in enumerate(y))


def order(trial):
    t, loc, sign, pr, label, origin = trial
    return (t, loc)


def native(ps, pending):
    hits = set()
    for w in ps.values():
        for i in range(2, len(w)):
            f = native_frame(w, i)
            if w[i - 1] == "و" and len(w[i - 2]) >= 3:
                hits.add((" ".join(f), w[i]))
    for f, x in sorted(hits):
        pending[f][x] += 1


def details(item, ps, common):
    test, loc, sign, guess, frame, cue = item
    source = ""
    x = ""
    baseline = A
    if test in ("coordination", "other_frame"):
        source = A if sign == "+" else T
        baseline = source
    if test == "title":
        baseline = A + " " + A
    if test == "number":
        source = ps[loc[0][0]][loc[0][1]]
        baseline = "0"
    if test == "coordination":
        x = common.get(frame, "—")
    pred = dict(
        test=test,
        start=" ".join(position(n, i) for n, i in loc),
        cue=cue,
        frame=frame,
        sign=sign,
        given=source,
        forecast=guess,
        baseline=baseline,
        bab=x,
        masked=mask(ps, [(n, i, 1) for n, i in loc]),
    )
    actual = [ps[n][i] if i < len(ps[n]) else "∅" for n, i in loc]
    words = " ".join(actual)
    a = actual[0] if len(actual) > 1 else source
    b = actual[-1]
    diff = number(a, b)
    numeric = test == "number"
    outcome = str(diff) if numeric else words
    ans = dict(
        test=test,
        start=pred["start"],
        actual=words,
        delta=diff,
        inserted=int(insertion(a, b) or insertion(b, a)),
        right=int(bool(guess) and outcome == guess),
        base=int(outcome == baseline),
    )
    return pred, ans


def data(source):
    cut, seen = exclusions()
    pending = defaultdict(Counter)
    count = Counter()
    items = []
    used = {}
    common = None
    for g, k, ps, lang in source:
        if g == "BB":
            native(ps, pending)
            continue
        if common is None:
            common = {f: mode(d) for f, d in pending.items()}
        if k in cut:
            count["excluded." + g] += 1
            continue
        count[g] += 1
        first = set()
        for item in sorted(sites(ps), key=order):
            test = item[0]
            pred, ans = details(item, ps, common)
            if pred["bab"]:
                used[pred["frame"]] = pred["bab"]
            items.append(
                (
                    dict(
                        id=k,
                        group=g,
                        paired=int(k in seen),
                        first=int(test not in first),
                        **pred,
                    ),
                    dict(id=k, **ans),
                )
            )
            first.add(test)
    items.sort(key=lambda v: (v[0]["test"], v[0]["id"]))
    return (
        [p for p, a in items],
        [a for p, a in items],
        dict(sources=dict(count), bab_for_used_frames=used),
    )


def main(a):
    pred, ans, scope = data(corpora(a.base, a.update))
    if a.reveal:
        verify(pred, HERE / "parallel-guesses.csv")
        write(a.out / "parallel-answers.csv", ans)
        print("Guesses matched", len(ans))
    else:
        write(a.out / "parallel-guesses.csv", pred)
        save(a.out / "parallel-scope.json", scope)
        print("Forecasts and unmarked sites", len(pred))
        for g in ("added", "unlisted", "recorded", "exposed"):
            print(g, Counter(r["test"] for r in pred if r["group"] == g and r["first"]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main(arguments())
