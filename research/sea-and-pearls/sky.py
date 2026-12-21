"""Check sky frames, an exposed continuation and the two fresh tests."""

import argparse
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import csv
import json
from exchange import emit
from compare import HERE, SEAS, pearl, brl, works, paragraphs


MODS = {"البيان", "العرفان", "البرهان"}
TARGET = {"البيان", "العرفان"}
BRIGHT = {"بنير", "بشمس"}
FIRST = ("كذلك", "نورنا", "افق", "سماء")


def source_rows(path):
    source = {}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["common"] == " ".join(FIRST):
                for k, loc in [(r["left"], r["first"]), (r["right"], r["second"])]:
                    assert k not in source or source[k] == loc
                    source[k] = loc
    assert len(source) == 8
    return source


def spans(w, k, n):
    # A 12-word run must contain at least four of the n words starting at k.
    for a in range(max(0, k - 8), min(k + n - 4, len(w) - 12) + 1):
        yield tuple(w[a : a + 12])


def panel(x):
    return x.key[:2] if x.key[:2] in ("BH", "BB") else "BRL"


def eligible(a, b):
    return (
        len(a) >= 3
        and len(b) >= 3
        and not a.startswith("ال")
        and not b.startswith("ال")
    )


def fresh(a, b):
    return not any("بحر" in w or "سماء" in w or pearl(w) for w in (a, b))


def definite(x):
    return x.startswith("ال") and len(x) >= 5


def all_rows(vols, collection, anchors):
    sky = []
    motifs = defaultdict(lambda: defaultdict(list))
    any_slots = Counter()
    for r in chain(brl(vols), works(collection)):
        p = panel(r)
        offset = 0
        for n, w in paragraphs(r):
            for i in range(len(w) - 3):
                a, x, b, y = w[i : i + 4]
                start = offset + i
                if (
                    a == "سماء"
                    and b.startswith("ب")
                    and len(b) >= 3
                    or a in SEAS
                    and pearl(b)
                ):
                    pref = w[max(0, i - 3) : i]
                    specs = []
                    if a == "سماء":
                        if b in BRIGHT:
                            specs.append("sky")
                        if x.startswith("ال") and y.startswith("ال"):
                            if pref == list(FIRST[:-1]):
                                specs.append("full")
                            elif pref[-2:] == ["نورنا", "افق"]:
                                specs.append("horizon")
                            elif pref[-1:] == ["نورنا"]:
                                specs.append("light")
                    else:
                        specs.append("sea")
                    if specs:
                        length = (
                            3
                            if "full" in specs
                            else 2
                            if "horizon" in specs
                            else 1
                            if "light" in specs
                            else 0
                        )
                        t = start - length
                        prior = set(r.w[max(0, t - 40) : t]) & {x, y}
                        nxt = r.w[start + 4 : start + 6]
                        sky.append(
                            dict(
                                panel=p,
                                id=r.key,
                                paragraph=n,
                                position=i + 1,
                                kind="+".join(specs),
                                before=" ".join(pref),
                                a=a,
                                x=x,
                                b=b,
                                y=y,
                                cue=next(iter(prior)) if len(prior) == 1 else "",
                                after=nxt[0] if nxt else "",
                                second=nxt[1] if len(nxt) > 1 else "",
                                exposed=int(r.key in anchors),
                                anchor=int(
                                    r.key in anchors and anchors[r.key] == r.loc(t)
                                ),
                                spans=set(spans(r.w, t, length + 4)),
                            )
                        )
                if (
                    not definite(x)
                    or not definite(y)
                    or x == y
                    or not eligible(a, b)
                    or len({a, x, b, y}) != 4
                ):
                    continue
                any_slots[p] += 1
                left, right = sorted((x, y))
                motifs[p][left, right, a, b].append((r.key, n, i + 1, x == left))
            offset += len(w)
    return sky, motifs, dict(any_slots)


def exchanges(motifs):
    pairs = []
    focus = []
    counts = defaultdict(lambda: [0, 0])
    all_pairs = set()
    seen = Counter()
    for p, m in motifs.items():
        for (x, y, a, b), rows in sorted(m.items()):
            side1 = [(k, n, i) for k, n, i, c in rows if c]
            side2 = [(k, n, i) for k, n, i, c in rows if not c]
            keys = {k for k, n, i, c in rows}
            new = fresh(a, b)
            ok = bool(side1 and side2 and len(keys) >= 2)
            all_pairs.add((p, x, y))
            if new:
                seen[p, x, y] += 1
            if ok:
                counts[p, x, y][0] += 1
                counts[p, x, y][1] += int(new)
                pairs.append(
                    dict(
                        panel=p,
                        x=x,
                        y=y,
                        a=a,
                        b=b,
                        new=int(new),
                        xy=" ".join(f"{k}:{n}.{i}" for k, n, i in side1),
                        yx=" ".join(f"{k}:{n}.{i}" for k, n, i in side2),
                    )
                )
            if {x, y} == TARGET:
                for k, n, i, first in rows:
                    focus.append(
                        dict(
                            panel=p,
                            id=k,
                            paragraph=n,
                            position=i,
                            a=a,
                            x=x if first else y,
                            b=b,
                            y=y if first else x,
                            new=int(new),
                            exchange=int(ok),
                        )
                    )
    output = {}
    for p in ("BH", "BB", "BRL"):
        out = output[p] = {}
        for suffix in (True, False):
            for mask in (True, False):
                t = [
                    item
                    for item in all_pairs
                    if item[0] == p
                    and (
                        not suffix or item[1].endswith("ان") and item[2].endswith("ان")
                    )
                    and (not mask or item in seen)
                ]
                both = Counter(counts[item][int(mask)] for item in t)
                main = counts[p, *sorted(TARGET)][int(mask)]
                out[("rhyme" if suffix else "all") + ("-new" if mask else "")] = dict(
                    types=len(t),
                    score=main,
                    above=sum(c for v, c in both.items() if v > main),
                    same=both[main],
                    hist=dict(sorted(both.items())),
                )
    return pairs, focus, output


def control(rows, vols, collection, anchors):
    refs = set()
    for r in rows:
        if r["anchor"]:
            refs.update(r["spans"])
    assert sum(r["anchor"] for r in rows) == 8
    for r in rows:
        r["copied"] = int(not refs.isdisjoint(r.pop("spans")))
        r.update(
            test="", kept=0, baseline="", available=0, typical_count=0, typical_bless=0
        )
    used = set()
    endings = set()
    for r in rows:
        for key in ("full", "horizon", "light"):
            if key not in r["kind"]:
                continue
            r["test"] = key
            label = (r["id"], key)
            if r["copied"] or r["exposed"] or not r["after"] or label in used:
                break
            used.add(label)
            r["kept"] = 1
            if r["panel"] == "BH":
                endings.add((r["b"], r["y"]))
            break
    following = defaultdict(Counter)
    local = defaultdict(Counter)
    by_pair = defaultdict(Counter)
    here = defaultdict(Counter)
    tail = {y for b, y in endings}
    for x in works(collection):
        if not x.key.startswith("BH") or x.key in anchors:
            continue
        for i in range(len(x.w) - 1):
            t = x.w[i]
            if t not in tail:
                continue
            z = x.w[i + 1]
            following[t][z] += 1
            local[x.key, t][z] += 1
            pair = (x.w[i - 1], t) if i else None
            if pair in endings:
                by_pair[pair][z] += 1
                here[x.key, pair][z] += 1
    for r in rows:
        if r["panel"] != "BH" or not r["kept"]:
            continue
        y, k = r["y"], r["id"]
        c = following[y] - local[k, y]
        d = by_pair[r["b"], y] - here[k, (r["b"], y)]
        if c:
            r["baseline"] = min(c, key=lambda z: (-c[z], z))
        r.update(
            available=sum(c.values()),
            typical_count=sum(d.values()),
            typical_bless=d["طوبي"],
        )
    results = {}
    for panel_id in ("BH", "BB", "BRL"):
        for key in ("full", "horizon", "light"):
            t = [r for r in rows if r["panel"] == panel_id and r["test"] == key]
            scored = [r for r in t if r["kept"]]
            results[panel_id + "-" + key] = dict(
                all=len(t),
                n=len(scored),
                one=sum(r["after"] == "طوبي" for r in scored),
                two=sum(r["after"] == "طوبي" and r["second"] == "لمن" for r in scored),
                alternative=sum(r["after"] == "نعيما" for r in scored),
                base=sum(r["after"] == r["baseline"] for r in scored),
                with_base=sum(bool(r["baseline"]) for r in scored),
            )
    return results


def run(volumes, collection, out):
    anchors = source_rows(HERE / "other-pairs.csv")
    sky, motifs, slots = all_rows(volumes, collection, anchors)
    pairs, focus, counts = exchanges(motifs)
    cont = control(sky, volumes, collection, anchors)
    out.mkdir(exist_ok=True, parents=True)
    emit(out, "sky", sky)
    emit(out, "reciprocals", pairs)
    emit(out, "two-words", focus)
    short = [
        (r["id"], r["paragraph"], r["b"])
        for r in sky
        if {r["x"], r["y"]} == {"البرهان", "العرفان"}
    ]
    summary = dict(
        anchors=anchors,
        slots=slots,
        comparisons=counts,
        blessing=cont,
        missing_side=short,
    )
    (out / "sky.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print(
        len(sky),
        "phrases",
        len(pairs),
        "exchanges",
        len(focus),
        "instances",
        short[:12],
    )
    print("BH", counts["BH"], cont["BH-full"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = argparse.ArgumentParser()
    p.add_argument("volumes", type=Path)
    p.add_argument("collection", type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    run(args.volumes, args.collection, args.out)
