"""Compare order of the opposed images and of the words that follow them."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

from directions import c, FAMILY, expand, LABELS, KINDS, order
from four_words import BROAD, contrast

PAIRS = {
    "rise": tuple(u | v for u, v in zip(LABELS[2], LABELS[3])),
    "sun": (expand("شمس", True), expand("قمر", True)),
    "start": LABELS[0],
}
HEADS = {
    form: (kind, str(n))
    for kind, pair in PAIRS.items()
    for n, group in enumerate(pair)
    for form in group
}
assert len(HEADS) == sum(len(s) for p in PAIRS.values() for s in p)
ATTR = {w: code for code, forms in zip("QD", KINDS["exact"]) for w in forms}
CUES = {"جعلتني", "وجعلتني", "فجعلتني"}
OMIT = {"BB00166", "BB00185", "BH01570", "BH00181"}


def positions(raw, p):
    pos = defaultdict(list)
    take = []
    adj = []
    for i, w in enumerate(raw):
        if w in HEADS and i + 1 < len(raw):
            kind, k = HEADS[w]
            pos[kind].append((i, k))
        if w in ATTR:
            pos["attributes"].append((i, ATTR[w]))
        if w in BROAD:
            label = BROAD[w]
            adj.append((i, p, i + 1, label, w))
            if label.isupper():
                pos["heights" if label in "AS" else "states"].append((i, label))
                take.append((i, label))
    return pos, take, adj


def imagery(pin, p, raw, pos):
    for kind in PAIRS:
        for i, j, head in order(pos[kind]):
            if j - i < 2:
                continue
            u, v = raw[i + 1], raw[j + 1]
            yield dict(
                pin=pin,
                p=p,
                i=i + 1,
                j=j + 1,
                kind=kind,
                order=head,
                first=raw[i],
                x=u,
                second=raw[j],
                y=v,
                possessive=int(all(len(w) >= 5 and w.endswith("يتك") for w in (u, v))),
                cue=" ".join(
                    str(k + 1) for k in range(max(0, i - 19), i) if raw[k] in CUES
                ),
            )


def relations(pairs):
    grouped = defaultdict(list)
    for r in pairs:
        if r["x"] != r["y"]:
            grouped[tuple(sorted([r["x"], r["y"]]))].append(r)
    events = []
    for (a, b), rows in sorted(grouped.items()):
        for x, y in combinations(rows, 2):
            if x["pin"] == y["pin"]:
                continue
            mode = "different_heads"
            if x["kind"] == y["kind"]:
                if x["order"] != y["order"]:
                    mode = "heads" if x["x"] == y["x"] else "both"
                else:
                    mode = "repeat" if x["x"] == y["x"] else "complements"
            events.append(
                dict(
                    a=a,
                    b=b,
                    first=x["kind"],
                    second=y["kind"],
                    change=mode,
                    left=x["pin"],
                    lpos=f"{x['p']}.{x['i']}.{x['j']}",
                    right=y["pin"],
                    rpos=f"{y['p']}.{y['i']}.{y['j']}",
                )
            )
    return events


def groups(events):
    # One count per distinct unordered pair in each category it exhibits.
    def count(rows):
        return len({(r["a"], r["b"]) for r in rows})

    return dict(
        repeated=count(events),
        changes={
            tag: count([r for r in events if r["change"] == tag])
            for tag in ("heads", "complements", "repeat", "both", "different_heads")
        },
    )


def stats(events):
    results = {}
    for auth in ("BB", "BH", "all"):
        pool = [r for r in events if auth == "all" or r["pin"].startswith(auth)]
        for kind in (*PAIRS, "combined"):
            for flag in ("all", "suffix"):
                subset = [
                    r
                    for r in pool
                    if (kind == "combined" or r["kind"] == kind)
                    and (flag == "all" or r["possessive"])
                ]
                pairs = relations(subset)
                results[f"{auth}_{kind}_{flag}"] = dict(
                    sites=len(subset),
                    works=len({r["pin"] for r in subset}),
                    cue=sum(bool(r["cue"]) for r in subset),
                    **groups(pairs),
                )
    return results


def noun_pairs(pin, p, pos):
    for k in ("heights", "states"):
        for (i, one), (j, two) in combinations(pos[k], 2):
            if one != two:
                yield dict(
                    pin=pin, p=p, i=i + 1, j=j + 1, kind=k, order=one + two, gap=j - i
                )


def older(rows):
    total = {}
    for k in ("heights", "states"):
        for auth in ("BB", "BH", "all"):
            for focus in ("all", "outside"):
                for span in ("short", "paragraph"):
                    pool = [
                        r
                        for r in rows
                        if r["kind"] == k
                        and (auth == "all" or r["pin"].startswith(auth))
                        and (focus == "all" or r["pin"] not in OMIT)
                        and (span == "paragraph" or r["gap"] <= 49)
                    ]
                    choices = {}
                    for r in sorted(pool, key=lambda x: (x["gap"], x["p"], x["i"])):
                        choices.setdefault(r["pin"], r)
                    total[f"{auth}_{k}_{focus}_{span}"] = dict(
                        all=Counter(r["order"] for r in pool),
                        closest=Counter(r["order"] for r in choices.values()),
                    )
    return total


def edition(folder, spec, ok, blocked, first):
    titles = set()
    nonempty = set()
    events = []
    nouns = []
    facts = set()
    uncertain = Counter()
    for a in ("BB", "BH"):
        for pin, book in c.inventory(folder, spec, ok, blocked, a):
            titles.add(pin)
            main = first and FAMILY[pin] == pin
            for p, raw in book.items():
                if not raw:
                    continue
                nonempty.add(pin)
                pos, take, adj = positions(raw, p)
                rows = list(imagery(pin, p, raw, pos))
                for r in rows:
                    if r["possessive"]:
                        facts.add(
                            (
                                r["kind"],
                                pin,
                                p,
                                str(r["i"]) + " " + str(r["j"]),
                                " ".join(r[k] for k in ("first", "x", "second", "y")),
                            )
                        )
                for i, j, d in order(pos["attributes"]):
                    facts.add(
                        (
                            "attributes",
                            pin,
                            p,
                            f"{i + 1} {j + 1}",
                            raw[i] + " " + raw[j],
                        )
                    )
                if main:
                    events.extend(rows)
                    nouns.extend(noun_pairs(pin, p, pos))
                if len({k for i, k in take}) == 4:
                    facts.add(
                        (
                            "four",
                            pin,
                            p,
                            " ".join(str(i + 1) for i, k in take),
                            " ".join(raw[i] for i, k in take),
                        )
                    )
                if main and adj:
                    for mode in ("original", "omit"):
                        use = [
                            h
                            for h in adj
                            if mode == "original"
                            or (pin, p, h[2]) != ("BH00181", 8, 71)
                        ]
                        if len({h[3] for h in use if h[3].isupper()}) == 4:
                            uncertain[mode + "_four"] += 1
                        for d, hits in contrast(use):
                            if d[0].lower() == d[-1].lower():
                                uncertain[mode + "_mirror"] += 1
    return dict(
        facts=facts,
        titles=titles,
        nonempty=nonempty,
        events=events,
        nouns=nouns,
        uncertain={
            key: uncertain[key]
            for key in ("original_four", "original_mirror", "omit_four", "omit_mirror")
        },
    )


def versions(old, new):
    rows = []
    for seq in sorted(old["facts"] | new["facts"]):
        kind, pin, p, indices, forms = seq
        status = (
            "stable"
            if seq in old["facts"] and seq in new["facts"]
            else "old_only"
            if seq in old["facts"]
            else "new_only"
        )
        group = (
            "both"
            if pin in old["nonempty"] and pin in new["nonempty"]
            else "old"
            if pin in old["nonempty"]
            else "new"
        )
        rows.append(
            dict(
                kind=kind,
                pin=pin,
                p=p,
                indices=indices,
                forms=forms,
                status=status,
                available=group,
            )
        )
    return rows


def main(base, update, out):
    out.mkdir(exist_ok=True, parents=True)
    one, x = c.catalogue(base, c.OLD)
    two, y = c.catalogue(update, c.NEW)
    old = edition(base, c.OLD, one, x | y, True)
    new = edition(update, c.NEW, two, x | y, False)
    diff = versions(old, new)
    events = sorted(old["events"], key=lambda r: (r["pin"], r["p"], r["i"], r["j"]))
    nouns = sorted(old["nouns"], key=lambda r: (r["pin"], r["p"], r["i"], r["j"]))
    c.write(out / "opposites.csv", events)
    c.write(out / "head-orders.csv", relations(events))
    c.write(out / "noun-orders.csv", nouns)
    c.write(out / "editions.csv", diff)
    info = dict(
        heads=stats(events),
        nouns=older(nouns),
        uncertain=old["uncertain"],
        editions={
            name: dict(files=len(d["titles"]), nonempty=len(d["nonempty"]))
            for name, d in (("old", old), ("later", new))
        },
        changes=Counter(r["status"] + "_" + r["kind"] for r in diff),
        new_nonempty=sorted(new["nonempty"] - old["nonempty"]),
        lost_nonempty=sorted(old["nonempty"] - new["nonempty"]),
    )
    c.save(out / "opposites.json", info)
    return info


if __name__ == "__main__":
    info = main(*map(Path, sys.argv[1:]))
    print(info["editions"], info["changes"])
    for tag, values in info["heads"].items():
        if tag.startswith("all_"):
            print(tag, values)
    print(info["uncertain"])
