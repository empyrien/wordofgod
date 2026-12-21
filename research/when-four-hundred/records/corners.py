"""Four terms in the commentary on Be. Do not print the unrevealed words."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from readings import FOLDER, UPPER, read, position, total, annotations, save
from rain import panels
from hearing import mode
from measure import signature
from four_places import save_zip

KINDS = {"انك انت": "ان كنت", "ان كنت": "انك انت"}
BE = "كن"
WAS = "كنت"
ONE = "ان"
YOU = "انت"
SIGNS = {381: 400, 419: 400, -381: -400, -419: -400}
LIT = {BE, ONE, WAS, YOU}
TAIL = {"فيكون": BE, "كنزا": WAS}
value = lru_cache(maxsize=600000)(total)
BH = {"added", "unlisted", "recorded", "exposed"}


def held(group, k):
    return "BH" if group in BH else ("source" if k == "BB00657" else group)


def final(t):
    return t[:-1] if t.endswith("ت") else t + "ت"


def cases(a, b):
    if not a or not b or {a[0], b[0]} != {"ا", "ك"}:
        return
    if a.endswith("ت") == b.endswith("ت"):
        return
    x = a[1:].removesuffix("ت")
    if not x or x.endswith("ت") or x != b[1:].removesuffix("ت"):
        return
    return "rectangle" if x == "ن" else "extended"


def imperative(x):
    if x.startswith("فا"):
        return x[2:] if 4 <= len(x) <= 7 else ""
    if x.startswith("ا"):
        return x[1:] if 3 <= len(x) <= 6 else ""
    return ""


def compact(a, b):
    if not a.endswith("ك") or not b.startswith("ا"):
        return ""
    return a[:-1] + " ك" + b[1:]


def features(w):
    # Each item specifies the source slots, target slots, point forecast and
    # ordinary context for the comparison. No assumption that a verb occurs.
    n = len(w)
    words = [value(x) for x in w]
    stops = []
    for i, x in enumerate(w):
        if i + 13 < n:
            a, b = words[i], words[i + 7]
            if x == BE:
                yield (
                    "four",
                    (i,),
                    (i + 6, i + 7, i + 12, i + 13),
                    "انك انت ان كنت",
                    "",
                    0,
                )
            y = w[i + 7]
            if x[0:1] in {"ا", "ك"}:
                kind = cases(x, y)
                if kind:
                    yield (
                        kind,
                        (i, i + 7),
                        (i + 12, i + 13),
                        final(y) + " " + final(x),
                        "",
                        0,
                    )
            if a is not None and b is not None and b - a in SIGNS:
                yield ("value", (i, i + 7), (i + 12, i + 13), "", "", SIGNS[b - a])
        if (
            x in UPPER
            and UPPER[x][0] == "record"
            and i + 3 < n
            and w[i + 1 : i + 3] == ["في", "قوله"]
        ):
            yield ("mention", (i,), (i + 3,), ("كن", "ذق")[UPPER[x][1]], "mention", 0)
        if x in {"انك", ONE} and i + 7 < n:
            key = x + " " + w[i + 1]
            if key in KINDS:
                yield ("space", (i, i + 1), (i + 6, i + 7), KINDS[key], key, 0)
        if x in TAIL and i:
            yield ("single", (i,), (i - 1,), TAIL[x], x, 0)
            for j in reversed(stops):
                if i - j > 40:
                    break
                if w[j] != x and j != i - 1:
                    yield (
                        "pair",
                        (j, i),
                        (j - 1, i - 1),
                        TAIL[w[j]] + " " + TAIL[x],
                        w[j] + " " + x,
                        0,
                    )
            stops.append(i)
        if i + 3 < n and w[i + 1] == ONE:
            stem = imperative(x)
            if stem:
                if w[i + 3] == "ت" + stem:
                    yield ("middle", (i, i + 1, i + 3), (i + 2,), WAS, "after_if", 0)
                if w[i + 2] == WAS:
                    yield (
                        "outer",
                        (i, i + 1, i + 2),
                        (i + 3,),
                        "ت" + stem,
                        "after_both",
                        0,
                    )


def compare_inputs(w):
    for i, x in enumerate(w):
        if x in TAIL and i:
            yield x, w[i - 1]
        if x in {ONE, "انك"} and i + 1 < len(w):
            if x == ONE:
                yield "after_if", w[i + 1]
                if w[i + 1] == WAS and i + 2 < len(w):
                    yield "after_both", w[i + 2]
            key = x + " " + w[i + 1]
            if key in KINDS and i + 7 < len(w):
                yield key, " ".join(w[i + 6 : i + 8])
        if x == "في" and i + 2 < len(w) and w[i + 1] == "قوله":
            yield "mention", w[i + 2]


def mask(w, source, target):
    i, j = min(source + target), max(source + target)
    return signature(
        " ".join(
            "_" if q in target else w[q]
            for q in range(max(i - 4, 0), min(j + 5, len(w)))
        )
    )


def make_rows(g, k, ps, lang):
    for seq, (n, w) in enumerate(ps.items(), 1):
        for test, src, at, guess, bench, shift in features(w):
            x, y = w[src[0]], w[src[-1]]
            num = ""
            if shift:
                num = f"{value(y) - shift} {value(x) + shift}"
            yield dict(
                panel=held(g, k),
                paragraph_order=seq,
                group=g,
                id=k,
                lang=lang,
                test=test,
                start=" ".join(position(n, z) for z in src),
                cue=" ".join(w[z] for z in src),
                at=" ".join(position(n, z) for z in at),
                gap=src[-1] - src[0],
                guess=guess,
                values=num,
                shift=shift,
                bench=bench,
                masked=mask(w, src, at),
                earlier="",
                para="",
                work="",
                library="",
                strict=0,
            )


def train(ps, acc):
    for w in ps.values():
        for key, answer in compare_inputs(w):
            acc[key][answer] += 1


def collect(opts):
    source = defaultdict(Counter)
    per = defaultdict(lambda: defaultdict(Counter))
    sizes = defaultdict(Counter)
    selections = {}
    rows = []
    for g, k, ps, lang in panels(opts):
        group = held(g, k)
        sizes[group]["works"] += 1
        sizes[group]["words"] += sum(map(len, ps.values()))
        if group == "BB":
            train(ps, source)
            train(ps, per[k])
        sites = list(make_rows(g, k, ps, lang))
        if group == "BH" and sites:
            selections[k] = ps
        rows.extend(sites)
    # A BH site's flags refer only to positions in previous experiments.
    bh = [r for r in rows if r["panel"] == "BH"]
    annotations(bh, selections, opts.volumes)
    coordinates = set()
    paragraphs = set()
    for z in read(FOLDER / "guesses.csv"):
        for pt in z["at"].split():
            coordinates.add((z["id"], pt))
            paragraphs.add((z["id"], pt.split(".")[0]))
    for r in bh:
        k = r["id"]
        if any((k, pos) in coordinates for pos in r["at"].split()):
            r["earlier"] = (r["earlier"] + " records").strip()
        if (k, r["at"].split(".")[0]) in paragraphs:
            r["para"] = 1
            r["strict"] = 0
    cache = {}

    def control(k, s):
        code = (k if k.startswith("BB") else "", s)
        if code not in cache:
            d = source[s]
            if k in per:
                d = d - per[k][s]
            cache[code] = mode(d)
        return cache[code]

    for r in rows:
        name = r.pop("bench")
        keys = name.split() if r["test"] == "pair" else [name] if name else []
        r["ordinary"] = " ".join(control(r["id"], key) for key in keys)
    rows.sort(
        key=lambda r: (
            r["panel"],
            r["id"],
            r["paragraph_order"],
            tuple(int(loc.rsplit(".", 1)[1]) for loc in r["start"].split()),
            r["test"],
            r["at"],
        )
    )
    return rows, sizes


def checks():
    assert compact("انك", "انت") == "ان كنت"
    assert value("انك") + value(YOU) == 522
    assert value("ان") + value(WAS) == 521
    assert [value(x) for x in [ONE, BE, YOU, WAS]] == [51, 70, 451, 470]
    for a, b in [(BE, YOU), (YOU, BE), (WAS, ONE), (ONE, WAS)]:
        assert cases(a, b) == "rectangle"
        x, y = value(a), value(b)
        inc = SIGNS[y - x]
        assert value(final(a)) == x + inc and value(final(b)) == y - inc
        w = [a] + ["س"] * 6 + [b] + ["ص"] * 6
        assert {"value", "rectangle"} <= set(t[0] for t in features(w))
        assert not list(features(w[:-1]))
    assert cases("كس", "است") == "extended"
    for a, b in [
        ("ك", "ات"),
        ("كستت", "است"),
        ("ان", "كن"),
        ("كن", "كت"),
        ("انت", "كنت"),
    ]:
        assert not cases(a, b)
    w = "كن كاف السجين في قوله ذق انك انت العزيز الكريم الحكيم فاعرف ان كنت تعرف".split()
    idx = {test: where for test, _, where, *_ in features(w)}
    assert idx["four"] == (6, 7, 12, 13)
    assert idx["space"] == idx["rectangle"] == (12, 13)
    assert idx["middle"] == (13,) and idx["outer"] == (14,)
    assert idx["mention"] == (5,)
    for a, b in [("ان كنت", "انك انت"), ("انك انت", "ان كنت")]:
        test = [r for r in features((a + " س ص ع ط ك ز").split()) if r[0] == "space"]
        assert test[0][3] == b
    assert not any(r[0] == "pair" for r in features(["كن", "فيكون", "كنزا"]))
    assert any(r[0] == "pair" for r in features(["كن", "فيكون", "كنت", "كنزا"]))
    assert "middle" not in {r[0] for r in features("فاعرف ان كنت علم".split())}


def args():
    p = argparse.ArgumentParser()
    for key in ("base", "update", "volumes", "school", "history", "typed"):
        p.add_argument(key, type=Path)
    p.add_argument("--out", type=Path, default=FOLDER)
    return p.parse_args()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opt = args()
    table, counts = collect(opt)
    save_zip(opt.out / "corner-guesses.csv.gz", table)
    save(opt.out / "corner-sources.json", counts)
    print(len(table), "forecasts")
    print(Counter((r["test"], r["panel"]) for r in table if r["panel"] == "BH"))
