"""The dāl row and its controls. See ranks-plan.md for the prespecified comparisons."""

from collections import Counter, defaultdict
from functools import lru_cache
import csv
import io
import gzip

from corpus import HERE, corpora, position, save
from hearing import arguments
from measure import A, T, total, signature
from parallel import insertion
from score import sign_tail

OMIT = set(
    "BH00884 BH05577 BH02532 BH01847 BH04053 BH08352 BH00798 BH01479 BH08518 BH02691 BH00948 BH09507".split()
)
DIGITS = range(3, 10)
PATTERN = (1, 10, 11, 100, 101, 110, 111)
ROWS = {d: tuple(d * x for x in PATTERN) for d in DIGITS}
INDEX = {value: (d, i) for d, row in ROWS.items() for i, value in enumerate(row)}
assert len(INDEX) == 49
value = lru_cache(maxsize=250000)(total)


def grouped(w):
    pending = ""
    for t in w:
        if t == "و":
            pending += t
        else:
            yield pending + t
            pending = ""
    if pending:
        yield pending


def orientation(t, sun):
    x = value(t)
    if x is None:
        return
    if x in INDEX:
        d, j = INDEX[x]
        if j != 3:
            yield "rank" + str(d), ROWS[d][j + 4 if j < 3 else j - 4]
    if x >= 1000 or x // 100 not in (0, 4):
        return
    y = x + 400 if x < 100 else x - 400
    if t in (A, T):
        yield "nouns", y
    else:
        if x not in ROWS[4] and (x % 10 == 4 or x % 100 == 40):
            yield "extension", y
        yield ("sun" if sun else "ordinary"), y


def blocks(b):
    # No requirement on the center for the column score.
    for reverse, z in [(False, b), (True, b[::-1])]:
        matches = Counter(
            d
            for j in range(3)
            for d, x in [INDEX.get(z[j], (None, None))]
            if d and x == j and z[j + 4] == ROWS[d][j + 4]
        )
        for d, count in matches.items():
            if count >= 2:
                yield (d, "-" if reverse else "+", count, int(tuple(z) == ROWS[d]))


def most(counter):
    return min(counter, key=lambda i: (-counter[i], i)) if counter else -1


def save_zip(file, rows):
    b = io.StringIO()
    writer = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    with (
        file.open("wb") as out,
        gzip.GzipFile(fileobj=out, mode="wb", mtime=0, filename="") as target,
    ):
        target.write(b.getvalue().encode())


def saved_zip(file):
    with gzip.open(file, "rt", encoding="utf8") as f:
        return list(csv.DictReader(f))


def test_input(g, k, ps, fmt):
    for n, raw in ps.items():
        w = list(grouped(raw)) if fmt == "joined" else raw
        if len(w) < 5:
            continue
        yield n, w, [value(t) for t in w]


def search(source, reveal=False):
    fit = defaultdict(Counter)
    learned = {}
    active = Counter()
    pred = []
    ans = []
    successes = []
    columns = []
    aggregate = defaultdict(Counter)
    for g, k, ps, lang in source:
        if k in OMIT:
            continue
        first = set()
        token = "BB" if g == "BB" else ("base" if g in ("unlisted", "recorded") else g)
        if token != "BB" and not learned:
            learned = {x: most(c) for x, c in fit.items()}
        active[token] += 1
        for fmt in ("separate", "joined"):
            for n, w, v in test_input(g, k, ps, fmt):
                for i in range(len(w) - 4):
                    x = v[i]
                    if x is None:
                        continue
                    if token == "BB":
                        if v[i + 4] is not None and (x in INDEX or x // 100 in (0, 4)):
                            fit[fmt, x][v[i + 4]] += 1
                        continue
                    if (
                        reveal
                        and i + 7 <= len(w)
                        and (x in INDEX or v[i + 1] in INDEX or v[i + 2] in INDEX)
                    ):
                        if sum(t in INDEX for t in v[i : i + 3]) >= 2:
                            for d, sign, c, total_hit in blocks(v[i : i + 7]):
                                columns.append(
                                    dict(
                                        fmt=fmt,
                                        panel=token,
                                        id=k,
                                        start=position(n, i),
                                        row=d,
                                        sign=sign,
                                        columns=c,
                                        whole=total_hit,
                                        words=" ".join(w[i : i + 7]),
                                    )
                                )
                    # A blocked target still counts. No target value enters a prediction.
                    for test, target in orientation(w[i], "شمس" in w[i + 1 : i + 4]):
                        side = "+" if target > x else "-"
                        key = (fmt, test)
                        ordinary = learned.get((fmt, x), -1)
                        cover = i + 7 < len(w)
                        new = key not in first
                        spacing = cover and (fmt, test, "spacing") not in first
                        if new or spacing:
                            first.add(key)
                            if spacing:
                                first.add((fmt, test, "spacing"))
                            row = dict(
                                test=test,
                                id=k,
                                group=g,
                                fmt=fmt,
                                start=position(n, i),
                                first=int(new),
                                spacing=int(spacing),
                                word=w[i],
                                initial=x,
                                sign=side,
                                forecast=target,
                                bab=ordinary,
                                masked=signature(" ".join(w[max(0, i - 3) : i + 1])),
                            )
                            pred.append(row)
                        if not reveal:
                            continue
                        hit = int(v[i + 4] == target)
                        copy = int(v[i + 4] == x)
                        same = int(v[i + 4] == ordinary)
                        ta = int(
                            hit
                            and (insertion(w[i], w[i + 4]) or insertion(w[i + 4], w[i]))
                        )
                        ck = aggregate[fmt + "." + token + "." + test]
                        ck.update(
                            dict(
                                n=1,
                                right=hit,
                                copy=copy,
                                bab=same,
                                ta=ta,
                                unpriced=int(v[i + 4] is None),
                            )
                        )
                        if cover:
                            ck["complete"] += 1
                            for z in range(1, 8):
                                ck["gap" + str(z)] += int(v[i + z] == target)
                        if new or spacing:
                            ans.append(
                                dict(
                                    test=test,
                                    id=k,
                                    fmt=fmt,
                                    start=position(n, i),
                                    actual=w[i + 4],
                                    number=v[i + 4] if v[i + 4] is not None else "—",
                                    right=hit,
                                    copy=copy,
                                    common=same,
                                    ta=ta,
                                    gaps="".join(
                                        "1" if v[i + z] == target else "0"
                                        for z in range(1, 8)
                                    )
                                    if spacing
                                    else "",
                                )
                            )
                        if hit and (test != "ordinary" or new):
                            successes.append(
                                dict(
                                    fmt=fmt,
                                    panel=token,
                                    id=k,
                                    start=position(n, i),
                                    test=test,
                                    first=int(new),
                                    a=w[i],
                                    b=w[i + 4],
                                    value=x,
                                    forecast=target,
                                    ta=ta,
                                )
                            )
    return (
        pred,
        ans,
        dict(populations=dict(active), all=dict(aggregate), columns=columns),
        successes,
    )


def results(pred, ans):
    groups = defaultdict(list)
    for r, y in zip(pred, ans, strict=True):
        panel = "base" if r["group"] in ("recorded", "unlisted") else r["group"]
        groups[r["fmt"] + "." + panel + "." + r["test"]].append((r, y))

    def compare(discord):
        win = sum(a > b for a, b in discord)
        loss = sum(a < b for a, b in discord)
        return dict(
            score=sum(b for a, b in discord),
            wins=win,
            losses=loss,
            tail=sign_tail(win, loss),
        )

    def describe(rows):
        first = [(r, y) for r, y in rows if r["first"]]
        space = [(r, y) for r, y in rows if r["spacing"]]
        heading = {
            "n": len(first),
            "hits": sum(y["right"] for _, y in first),
            "ta": sum(y["ta"] for _, y in first),
            "unique_right": len({r["masked"] for r, y in first if y["right"]}),
        }
        for typ in ("+", "-"):
            block = [y for r, y in first if r["sign"] == typ]
            heading[typ] = dict(n=len(block), right=sum(y["right"] for y in block))
            heading["always" + typ] = compare(
                [
                    (y["right"], y["right"] if r["sign"] == typ else y["copy"])
                    for r, y in first
                ]
            )
        for key in ("copy", "common"):
            heading[key] = compare([(y["right"], y[key]) for r, y in first])
        heading["spacing"] = dict(
            n=len(space),
            by_gap=[
                compare([(y["right"], int(y["gaps"][i])) for r, y in space])
                for i in range(7)
            ],
        )
        return heading

    return {name: describe(rows) for name, rows in groups.items()}


def main(a):
    pred, ans, stats, hits = search(corpora(a.base, a.update), a.reveal)
    if not a.reveal:
        save_zip(a.out / "ranks-guesses.csv.gz", pred)
        print("Saved", len(pred), "first decisions")
        return
    locked = saved_zip(HERE / "ranks-guesses.csv.gz")
    assert all(
        {k: str(v) for k, v in x.items()} == y
        for x, y in zip(pred, locked, strict=True)
    )
    stats["first"] = results(pred, ans)
    save_zip(a.out / "ranks-answers.csv.gz", ans)
    save_zip(a.out / "ranks-matches.csv.gz", hits)
    save(a.out / "ranks.json", stats)
    print("Matched", len(locked), "forecasts. Column cases", len(stats["columns"]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions.")
    main(arguments())
