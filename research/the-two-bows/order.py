"""Direction of a one-consonant contrast in Arabic and Persian devotional writing."""

from collections import defaultdict, Counter
from hashlib import sha256
from math import comb
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("measure-of-rising", "order-clues")]
from values import abjad, TABLE, c  # noqa: E402
from prayers import FAMILY  # noqa: E402
import commentary  # noqa: E402

SEEN = set(
    "BB00003 BB00004 BB00005 BB00070 BB00110 BB00190 BB00678 BH00987 BH03676".split()
)
MARK = re.compile("خا?([ضش])[او]?ع")
LETTERS = set(TABLE)
NAMES = ("لربوبيتك", "لالوهيتك", "لازليتك")
EXACT = "يخ_ع"
RISE = {"مشرق", "مغرب"}


def plain(w):
    return w[1:] if w[:1] in ("و", "ف") else w


def marks(tokens):
    for i, w in enumerate(tokens):
        if "خ" not in w or "ع" not in w or not set(w) <= LETTERS:
            continue
        s = plain(w)
        hits = list(MARK.finditer(s))
        if not hits:
            continue
        if len(hits) != 1:
            yield i, s, "?", "?"
            continue
        match = hits[0]
        core = s[: match.start(1)] + "_" + s[match.end(1) :]
        yield i, s, core, match[1]


def record(k, p, tokens, summary, ambiguities):
    found = list(marks(tokens))
    summary["words"] += len(tokens)
    summary["paragraphs"] += bool(tokens)
    summary["marks"] += len(found)
    for i, s, core, t in found:
        if core == "?":
            ambiguities.append(dict(pin=k, p=p, i=i + 1, token=s))
    for (i, a, x, t), (j, b, y, u) in zip(found, found[1:]):
        if j - i > 19 or t == u or "?" in (t, u):
            continue
        n = t == "ض"
        step = abjad(a) - abjad(b)
        if x == y:
            assert step == (500 if n else -500)
        first = tokens[i + 1]
        second = tokens[j + 1] if j + 1 < len(tokens) else ""
        lam = int(
            first != second
            and all(w.startswith("ل") and w.endswith("ك") for w in (first, second))
        )
        cuts = [plain(w) for w in tokens[max(i - 19, 0) : i]]
        around = (
            tokens[max(i - 2, 0) : i]
            + [x]
            + tokens[i + 1 : j]
            + [y]
            + tokens[j + 1 : j + 3]
        )
        ctx = sha256(" ".join(around).encode()).hexdigest()[:20]
        words = (first, second)
        code = {
            NAMES[:2]: "RU",
            NAMES[1:]: "UE",
            NAMES[1::-1]: "UR",
            NAMES[:0:-1]: "EU",
        }.get(words, "")
        yield dict(
            pin=k,
            p=p,
            i=i + 1,
            j=j + 1,
            known=int(k in SEEN),
            exact=int(EXACT in (x, y)),
            paired=int(x == y),
            down=int(n),
            step=step,
            left=tokens[i],
            right=tokens[j],
            shape=x,
            other=y,
            distance=j - i,
            context=ctx,
            first=first,
            second=second,
            lam=lam,
            complements=code,
            made=int("جعلتني" in cuts),
            rise=int(bool(RISE.intersection(cuts))),
        )


def paragraphs(base):
    for k, _, raw in c.inv.records(base):
        if FAMILY[k] == k:
            for p, s in enumerate(c.inv.paragraphs(raw), 1):
                yield k, p, c.inv.normalize(s).split()
    for k, p, t in commentary.make(base):
        yield k, p, t.split()


def first(rows, field):
    table = {}
    for r in rows:
        table.setdefault(r[field], r)
    return list(table.values())


def counts(rows):
    n = len(rows)
    down = sum(r["down"] for r in rows)
    return dict(
        total=n,
        down=down,
        up=n - down,
        works=len({r["pin"] for r in rows}),
        patterns=len({r["shape"] for r in rows}),
        contexts=len({r["context"] for r in rows}),
        adjacent=sum(r["distance"] == 1 for r in rows),
        adjacent_down=sum(r["down"] and r["distance"] == 1 for r in rows),
        two_lam=sum(r["lam"] for r in rows),
        made=sum(r["made"] for r in rows),
        rise=sum(r["rise"] for r in rows),
        both=sum(r["made"] and r["rise"] for r in rows),
        **{
            k: sum(r["complements"] == k for r in rows)
            for k in ("RU", "UR", "UE", "EU")
        },
    )


def tail(n, k):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2**n if n else None


def main(base, out):
    out.mkdir(parents=True, exist_ok=True)
    rows, stats, chosen, amb = [], [], [], []
    pop = defaultdict(Counter)
    works = defaultdict(set)
    for k, p, t in paragraphs(base):
        rows.extend(record(k, p, t, pop[k[:2]], amb))
        works[k[:2]].add(k)
    rows.sort(key=lambda r: (r["pin"], r["p"], r["i"]))
    populations = {}
    for code in ("BB", "BH", "AB"):
        allrows = [r for r in rows if r["pin"].startswith(code)]
        primary = [
            r for r in allrows if not r["known"] and not r["exact"] and r["paired"]
        ]
        selections = first(primary, "pin")
        chosen.extend(selections)
        populations[code] = dict(**pop[code], works=len(works[code]))
        for name, panel in [
            ("all", allrows),
            ("seen_works", [r for r in allrows if r["known"]]),
            ("exact_verb", [r for r in allrows if r["exact"] and r["paired"]]),
            ("all_matched", [r for r in allrows if r["paired"]]),
            (
                "other_unequal",
                [
                    r
                    for r in allrows
                    if not r["known"] and not r["exact"] and not r["paired"]
                ],
            ),
            ("other_matched", primary),
            ("by_work", selections),
            ("by_work_spelling", first(selections, "shape")),
            ("by_spelling", first(primary, "shape")),
            ("by_context", first(primary, "context")),
            ("other_adjacent", [r for r in primary if r["distance"] == 1]),
            ("other_separated", [r for r in primary if r["distance"] > 1]),
            ("other_lam", [r for r in primary if r["lam"]]),
        ]:
            stat = counts(panel)
            stats.append(
                dict(
                    author=code,
                    scope=name,
                    **stat,
                    tail=tail(stat["total"], stat["down"])
                    if name == "by_work"
                    else None,
                )
            )
    c.write(out / "pairs.csv", rows)
    c.write(out / "first.csv", chosen)
    c.write(out / "directions.csv", stats)
    c.save(
        out / "corpora.json",
        dict(seen=sorted(SEEN), populations=populations, ambiguous=amb),
    )
    return stats, rows, chosen, populations


if __name__ == "__main__":
    stats, rows, chosen, pops = main(*map(Path, sys.argv[1:]))
    print(pops)
    for r in stats:
        if r["scope"] in ("by_work", "by_work_spelling"):
            print(r["author"], r["scope"], r["down"], r["total"], r["tail"])
