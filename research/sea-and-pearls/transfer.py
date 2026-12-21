"""Extra tāʾ outside the wisdom comparison. See transfer-plan.md."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import re
from wisdom import A, T, W, HERE, exposures
from exchange import emit
from sources import inv

IRFAN = "العرفان"
SUN = {"شمس", "بشموس", "بشمس"}


def distribution(rows):
    c = Counter(r["value"] for r in rows)
    return dict(
        n=len(rows), bay=c[A], tib=c[T], irf=c[IRFAN], other=len(rows) - c[A] - c[T] - c[IRFAN]
    )


def tag(label):
    year = re.search(r"(?<![0-9])[0-9]{4}(?![0-9])", label)
    return year[0] if year else ""


def wisdom_controls(collection):
    with (HERE / "wisdom.csv").open(encoding="utf8") as f:
        raw = [r for r in csv.DictReader(f) if r["panel"] == "BH"]
    selected = [r for r in raw if int(r["selected"])]
    cat = inv.catalog(collection)
    for r in selected:
        r["label"] = cat[r["id"]]["Date"].strip()
        r["year"] = tag(r["label"])
        r["image"] = "sun" if r["prior"] in SUN else r["prior"]
    marked = [r for r in selected if r["earlier"] == A]
    unmarked = [r for r in selected if r["earlier"] != A]
    wide = {r["id"] for r in raw if r["earlier"] == A}
    assert len(wide) == 11
    assert len(marked) == 10 and len(unmarked) == 528
    assert distribution(marked) == dict(n=10, bay=0, tib=9, irf=1, other=0)

    def split(test):
        return dict(
            marked=distribution([r for r in marked if test(r)]),
            controls=distribution([r for r in unmarked if test(r)]),
        )

    strata = {}
    for k in ("prior", "image", "year", "label"):
        strata[k] = {
            v: split(lambda r: r[k] == v) for v in sorted({r[k] for r in marked})
        }
    strata["drop_1290"] = split(lambda r: "1290" not in r["label"])
    strata["drop_solar"] = split(lambda r: r["prior"] not in SUN)
    strata["drop_both"] = split(
        lambda r: "1290" not in r["label"] and r["prior"] not in SUN
    )
    # Report the entire outcome among works that could serve as controls.
    strata["same_prior"] = split(lambda r: r["prior"] in strata["prior"])
    strata["all"] = split(lambda r: True)
    strata["same_as_rains"] = [
        [r["id"], r["paragraph"], r["label"], r["value"]]
        for r in raw
        if r["earlier"] == A and r["prior"] == "امطار" and "label" in r
    ]
    return strata, wide


def inventory(collection, skip):
    known = exposures()
    marks, rest = defaultdict(dict), defaultdict(dict)
    mirror, seen = [], 0
    for key, _, raw in inv.records(collection, "BH"):
        if key in known:
            continue
        seen += int(key not in skip)
        for n, para in enumerate(inv.paragraphs(raw), 1):
            w = inv.normalize(para).split()
            for i in range(2, len(w) - 1):
                x = w[i]
                if not x.startswith("ال") or len(x) < 5:
                    continue
                origin, prior, joint = w[i - 2], w[i - 1], w[i + 1]
                if x == W and origin == T:
                    if joint == "و" and i + 2 < len(w):
                        mirror.append([key, n, i + 1, prior, w[i + 2], "separate"])
                    elif joint.startswith("و") and len(joint) >= 3:
                        mirror.append([key, n, i + 1, prior, joint[1:], "joined"])
                if key in skip or x in (A, W) or joint != "و" or i + 2 >= len(w):
                    continue
                dest = marks if origin == A else rest
                dest[x].setdefault(key, (n, i + 1, prior, w[i + 2]))
    assert seen == 11298
    return marks, rest, mirror


def score(rows):
    totals = distribution(rows)
    totals["avoid"] = sum(r["value"] == r["alternative"] for r in rows)
    totals["no_alternative"] = sum(not r["alternative"] for r in rows)
    totals["works"] = len({r["id"] for r in rows})
    totals["nouns"] = len({r["x"] for r in rows})
    return totals


def ranked(c):
    return sorted(c, key=lambda w: (-c[w], w))


def run(collection, out):
    controls, skip = wisdom_controls(collection)
    marks, rest, mirror = inventory(collection, skip)
    rows = []
    for x in sorted(marks):
        counts = Counter(v[-1] for key, v in rest[x].items() if key not in marks[x])
        order = ranked(counts)
        other = next((a for a in order if a != A), "")
        source = sum(counts.values())
        if source < 10:
            tier = "small"
        elif counts[A] > counts[other]:
            tier = "usual"
        elif counts[A] == counts[other]:
            tier = "tied"
        else:
            tier = "lower"
        for k, (n, j, prior, answer) in marks[x].items():
            rows.append(
                dict(
                    id=k,
                    paragraph=n,
                    position=j,
                    prior=prior,
                    x=x,
                    value=answer,
                    stratum=tier,
                    controls=source,
                    baseline=counts[A],
                    alternative=other,
                    alt_count=counts[other],
                    tib=counts[T],
                    irf=counts[IRFAN],
                )
            )
    tests = {}
    for tier in ("all", "usual", "tied", "lower", "small"):
        subset = [r for r in rows if tier == "all" or r["stratum"] == tier]
        tests[tier] = score(subset)
    focus = [r for r in rows if r["stratum"] == "usual"]
    per_noun = {
        x: score([r for r in focus if r["x"] == x])
        for x in sorted({r["x"] for r in focus})
    }
    report = dict(
        wisdom=controls,
        mirror=mirror,
        skip=sorted(skip),
        transfer=tests,
        primary=per_noun,
    )
    out.mkdir(exist_ok=True, parents=True)
    emit(out, "transfer", rows)
    (out / "transfer.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print(json.dumps(tests, ensure_ascii=False))
    print("Other direction", mirror)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.collection, args.out)
