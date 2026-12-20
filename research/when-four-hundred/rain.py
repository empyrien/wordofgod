"""What comes after the sea or the rains? No numeric filtering of answers."""

from collections import Counter, defaultdict
from itertools import groupby
import argparse
import json
from pathlib import Path
from hashlib import sha256

from corpus import HERE, corpora, inv, position, write, save
from hearing import mode, verify
from measure import signature, number

KNOWN = {"BH09187", "BH10312", "BH04856"}
OTHER = {
    "BH08352",
    "BH01479",
    "BH00798",
    "BH01847",
    "BH04053",
    "BH00884",
    "BH05577",
    "BH02532",
    "BH08518",
}
BY_NOUN = {"بحر": "ماج", "امطار": "هطلت", "بحار": "ماجت", "مطر": "هطل"}
TARGET = {"بحر": "امطار", "امطار": "بحر"}
LONG = {p + n: v for p in ("", "ال") for n, v in BY_NOUN.items()}
FORMS = set(BY_NOUN.values())
PREFIXED = {p + v: v for p in ("و", "ف") for v in FORMS | {"هاج"}}
KNOWNVERBS = FORMS | {w for w, v in PREFIXED.items() if v in FORMS}
TOPICS = {
    p + w
    for p in ("", "ال")
    for w in "بحر امطار بحار مطر شمس عرف انوار ابواب نسمات رياح سحاب سماء لسان شجره شجرة نهر ارض افق نور فجر بدر نجم نجوم".split()
}


def parse():
    p = argparse.ArgumentParser()
    for k in ("base", "update", "volumes", "school", "history", "typed"):
        p.add_argument(k, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--reveal", action="store_true")
    return p.parse_args()


def extra(a):
    from attestation import texts

    for (label, k), batch in groupby(
        texts(a.volumes, a.base, a.school, a.history), key=lambda t: t[:2]
    ):
        if label in {"BB", "BH"}:
            continue
        yield label, k, {n: w for _, _, n, w in batch}, ""
    for num, info in json.loads(
        (HERE.parent / "calendar-turn/sources.json").read_text()
    ).items():
        name = info["url"].split("/")[-1]
        raw = (a.typed / name).read_bytes()
        content = (a.typed / (name + ".txt")).read_bytes()
        assert (
            sha256(raw).hexdigest() == info["sha256"]
            and sha256(content).hexdigest() == info["utf8"]
        )
        yield (
            "INBA",
            "INBA" + num.zfill(3),
            {
                i: inv.normalize(t).split()
                for i, t in enumerate(content.decode("utf-8-sig").split("\n"), 1)
            },
            "",
        )


def panels(a):
    yield from corpora(a.base, a.update)
    yield from extra(a)


def label(group, k):
    if k in KNOWN:
        return "discovery"
    if k in OTHER:
        return "previous"
    if group in ("unlisted", "recorded", "exposed", "added"):
        return "BH"
    return group


def context(w, i, j):
    return signature(" ".join(w[max(i - 5, 0) : i] + ["_"] + w[j : j + 5]))


def item(w, i):
    return w[i] if 0 <= i < len(w) else "∅"


def coord(w, i):
    # Here i is the position of the left verb. No selection on the gap.
    t = item(w, i + 3)
    if t == "و":
        return "separate", i + 4
    if len(t) >= 3 and t.startswith("و"):
        return "joined", i + 3
    return "", -1


def triggers(w):
    for i, x in enumerate(w):
        t = PREFIXED.get(x, x)
        if t not in FORMS:
            continue
        noun = item(w, i + 1)
        if noun not in TARGET or BY_NOUN[noun] != t:
            continue
        fmt, j = coord(w, i)
        if fmt:
            yield i, j, noun, fmt if t == x else "prefix_" + fmt


def draw(w, i, j, fmt):
    t = item(w, j)
    if fmt.endswith("joined"):
        t = t[1:]
    return t, item(w, j + 1)


def tests(w):
    for i, j, noun, fmt in triggers(w):
        other = TARGET[noun]
        v = BY_NOUN[other]
        a, b = draw(w, i, j, fmt)
        direction = "+" if noun == "بحر" else "-"
        yield (
            "ahead",
            i,
            j,
            fmt,
            direction,
            noun,
            w[i + 2],
            v + " " + other,
            a + " " + b,
            j + 2,
        )
        yield ("verb", i, j, fmt, direction, noun, w[i + 2], v, a, j + 1)
        yield (
            "fragrance",
            i,
            j,
            fmt,
            direction,
            noun,
            w[i + 2],
            "هاج عرف",
            a + " " + b,
            j + 2,
        )
    for j, x in enumerate(w):
        if x not in LONG or not j:
            continue
        i = j - 1
        noun = x.removeprefix("ال")
        yield (
            "single",
            j,
            i,
            "article" if x != noun else "separate",
            "",
            x,
            "",
            LONG[x],
            w[i],
            i + 1,
        )
        # The nouns alone define this site, even for non-verbs.
        if x not in TARGET:
            continue
        fmt, h = coord(w, i)
        if not fmt or item(w, h + 1) != TARGET[x]:
            continue
        v, b = draw(w, i, h, fmt)
        if h + 2 >= len(w):
            yield (
                "short",
                j,
                i,
                fmt,
                "+" if x == "بحر" else "-",
                x,
                b,
                BY_NOUN[x] + " " + BY_NOUN[b],
                w[i] + " " + v,
                h + 1,
            )
            continue
        sign = "+" if x == "بحر" else "-"
        yield (
            "both",
            j,
            i,
            fmt,
            sign,
            x,
            b,
            BY_NOUN[x] + " " + BY_NOUN[b],
            w[i] + " " + v,
            h + 1,
        )
        if v == BY_NOUN[b]:
            yield ("back", h, i, fmt, sign, x, b, BY_NOUN[x], w[i], i + 1)


def inspect(source):
    complete = []
    events = []
    spans = []
    score = Counter()
    scopes = defaultdict(Counter)
    prev = defaultdict(Counter)
    for g, k, ps, lang in source:
        bucket = label(g, k)
        scopes[bucket]["works"] += 1
        offset = 0
        recent = []
        for n, w in ps.items():
            scopes[bucket]["tokens"] += len(w)
            if not KNOWNVERBS.intersection(w) and not LONG.keys() & set(w):
                offset += len(w)
                continue
            for i, t in enumerate(w):
                if t in KNOWNVERBS:
                    base = PREFIXED.get(t, t)
                    recent = [q for q in recent if offset + i - q[0] <= 40]
                    for dist, p, other in recent:
                        spans.append(
                            dict(
                                panel=bucket,
                                id=k,
                                start=p,
                                end=position(n, i),
                                a=other,
                                b=t,
                                gap=offset + i - dist,
                                plain=int(other in FORMS and t in FORMS),
                                delta=number(PREFIXED.get(other, other), base),
                            )
                        )
                    recent.append((offset + i, position(n, i), t))
                if t in LONG and i and bucket in {"BH", "BB"}:
                    prev[bucket, t][w[i - 1]] += 1
            for t, i, j, fmt, sign, x, y, f, a, right in tests(w):
                row = dict(
                    panel=bucket,
                    group=g,
                    id=k,
                    test=t,
                    source=position(n, i),
                    start=position(n, j),
                    fmt=fmt,
                    sign=sign,
                    noun=x,
                    other=y,
                    forecast=f,
                    masked=context(w, j, right),
                )
                complete.append((row, a))
                score[bucket + "." + t + "." + fmt] += 1
            offset += len(w)
    # Each eligible ordinary BH comparison uses the other works only.
    own = defaultdict(Counter)
    for r, a in complete:
        if r["panel"] == "BH" and r["test"] == "single":
            own[r["id"], r["noun"]][a] += 1
    simple = {
        panel: {x: mode(prev[panel, x]) for x in sorted(LONG)} for panel in ("BB", "BH")
    }
    lookup = {}

    def frequent(key, noun):
        if (key, noun) not in lookup:
            lookup[key, noun] = mode(prev["BH", noun] - own.get((key, noun), Counter()))
        return lookup[key, noun]

    seen = set()
    for r, a in sorted(
        complete, key=lambda elem: (elem[0]["panel"], elem[0]["id"], elem[0]["test"])
    ):
        k, t, x, y = r["id"], r["test"], r["noun"], r["other"]
        first = (k, t, r["fmt"])
        r["first"] = int(first not in seen)
        seen.add(first)
        if t in ("single", "both", "back", "short"):
            tokens = [x, y] if t in ("both", "short") else [x]
            r["usual"] = " ".join(frequent(k, z) for z in tokens)
            r["bab"] = " ".join(simple["BB"][z] for z in tokens)
        else:
            r["usual"] = (
                "هاج عرف"
                if t == "ahead"
                else ("هاج" if t == "verb" else BY_NOUN[TARGET[x]] + " " + TARGET[x])
            )
            r["bab"] = ""
        delta = number(*a.split()) if t in ("both", "short") else ""
        response = dict(
            id=k,
            test=t,
            start=r["start"],
            actual=a,
            right=int(a == r["forecast"]),
            usual=int(a == r["usual"]),
            bab=int(a == r["bab"]),
            delta=delta,
        )
        events.append((r, response))
    return (
        [r for r, y in events],
        [y for r, y in events],
        spans,
        dict(by_panel=dict(scopes), modes=simple, counts=dict(score)),
    )


def main(a):
    pred, answers, spans, scope = inspect(panels(a))
    if not a.reveal:
        write(a.out / "rain-guesses.csv", pred)
        for q in ("ahead", "both", "back"):
            for variant in ("separate", "joined", "prefix_separate", "prefix_joined"):
                hits = [
                    x
                    for x in pred
                    if x["test"] == q and x["fmt"] == variant and x["panel"] == "BH"
                ]
                first = hits[0] if hits else {}
                print(
                    q,
                    variant,
                    len(hits),
                    first.get("id", "—"),
                    first.get("start", ""),
                    first.get("forecast", ""),
                )
        return
    verify(pred, HERE / "rain-guesses.csv")
    write(a.out / "rain-answers.csv", answers)
    write(a.out / "rain-spans.csv", spans)
    save(a.out / "rain-scope.json", scope)
    print("Matches", len(pred), "previously frozen positions.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required.")
    main(parse())
