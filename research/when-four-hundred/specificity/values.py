"""Control for word value and language on all panels of the original study."""

import json
from collections import Counter, defaultdict
from joined import (
    args,
    FOLDER,
    JOINED,
    DONE,
    ASK,
    THAT,
    form,
    position,
    save,
    save_zip,
    value,
)
from corpus import write
from measure import STEMS
from sunset import panels, BH

PRIOR = set(json.loads((FOLDER / "bounty-sources.json").read_text())["excluded"])
CUES = {**JOINED, ASK: ASK, DONE: DONE, THAT: THAT}
TARGET = "فتح"
COST = 888
assert value(TARGET) + 400 == COST
GROUPS = defaultdict(list)
for stem in sorted(STEMS):
    GROUPS[value(stem)].append(stem)
assert len(GROUPS) == 53


def count(opt):
    sizes = defaultdict(Counter)
    prices = []
    occurrences = []
    for group, k, ps, _ in panels(opt):
        label = ("BH_previous" if k in PRIOR else "BH") if group in BH else group
        totals = sizes[label]
        totals["works"] += 1
        for n, w in ps.items():
            totals["words"] += len(w)
            prev = ""
            for i, word in enumerate(w):
                p = value(word)
                if p is not None:
                    totals["priced"] += 1
                if p == COST:
                    occurrences.append(
                        dict(
                            panel=label,
                            id=k,
                            at=position(n, i),
                            cue=prev if prev in CUES else "",
                            word=word,
                        )
                    )
                if prev in CUES:
                    c = CUES[prev]
                    totals[prev] += 1
                    if p is not None:
                        totals["priced_" + prev] += 1
                        bases = GROUPS.get(p if c == THAT else p - 400, ())
                        if bases:
                            prices.append(
                                dict(
                                    panel=label,
                                    id=k,
                                    at=position(n, i),
                                    cue=prev,
                                    word=word,
                                    total=p,
                                )
                            )
                prev = word
    return sizes, occurrences, prices


def first(rows):
    seen = set()
    for r in rows:
        if r["id"] not in seen:
            yield r
            seen.add(r["id"])


def exposed(rows):
    dist = Counter(x["word"] for x in rows)
    return dict(
        n=len(rows),
        first=len(list(first(rows))),
        distinct=len(dist),
        front=dist["تفتح"],
        end=dist["فتحت"],
        other=len(rows) - dist["تفتح"] - dist["فتحت"],
        common=sorted(dist.items(), key=lambda x: (-x[1], x[0]))[:12],
    )


def type_of(cue):
    return ("joined" if cue in JOINED else "separate") + (
        "_base" if CUES[cue] == THAT else ""
    )


def aggregate(sizes, occurrences, prices):
    stats = []
    witness = {}
    ledgers = defaultdict(list)
    by = defaultdict(list)
    for r in prices:
        by[r["panel"], type_of(r["cue"]), int(r["total"])].append(r)
    for r in occurrences:
        ledgers[r["panel"]].append(r)
    for label, tot in sorted(sizes.items()):
        for base in sorted(STEMS):
            for typ in ["separate", "joined", "separate_base", "joined_base"]:
                cues = [c for c in CUES if type_of(c) == typ]
                p = value(base) + (0 if typ.endswith("_base") else 400)
                rr = by[label, typ, p]
                asked = sum(tot[c] for c in cues)
                priced = sum(tot["priced_" + c] for c in cues)
                nm = Counter(CUES[r["cue"]] for r in rr)

                def ok(r):
                    return r["word"] == form(CUES[r["cue"]], base)

                r1 = list(first(rr))
                owned = {form(CUES[c], base) for c in cues}
                stats.append(
                    dict(
                        panel=label,
                        test=typ,
                        base=base,
                        total=p,
                        bases=len(GROUPS[value(base)]),
                        all_sites=asked,
                        priced=priced,
                        n=len(rr),
                        bare=nm[THAT],
                        front=nm[ASK],
                        end=nm[DONE],
                        eligible=sum(r["word"] in owned for r in rr),
                        exact=sum(map(ok, rr)),
                        distinct=len({r["word"] for r in rr}),
                        first=len(r1),
                        first_exact=sum(map(ok, r1)),
                    )
                )
        ww = ledgers[label]
        sides = {
            t: exposed(
                [a for a in ww if (type_of(a["cue"]) if a["cue"] else "other") == t]
            )
            for t in ["joined", "separate", "other", "joined_base", "separate_base"]
        }
        after = {c: exposed([a for a in ww if a["cue"] == c]) for c in CUES}
        witness[label] = dict(input=tot, value=exposed(ww), sides=sides, after=after)
    return stats, witness


def main(opt):
    sizes, occurrences, prices = count(opt)
    stats, witness = aggregate(sizes, occurrences, prices)
    save_zip(opt.out / "occurrences.csv.gz", occurrences)
    save_zip(opt.out / "same-price.csv.gz", prices)
    write(opt.out / "base-totals.csv", stats)
    save(opt.out / "values.json", witness)
    print(len(occurrences), "888 locations,", len(prices), "eligible amounts")
    for label, w in witness.items():
        relevant = [
            x
            for x in stats
            if x["panel"] == label
            and x["test"] == "separate"
            and x["n"] >= 10
            and x["front"]
            and x["end"]
        ]
        print(
            label,
            w["value"]["n"],
            w["value"]["distinct"],
            [
                (x["test"], x["exact"], x["n"], x["eligible"])
                for x in stats
                if x["panel"] == label and x["base"] == TARGET
            ],
            "perfect",
            [x["base"] for x in relevant if x["n"] == x["exact"]],
            "of",
            len(relevant),
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    main(args())
