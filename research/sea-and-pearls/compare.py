"""Compare the sea and the plural la'ali' in Arabic-script texts.

Run inside this directory. The two required paths are listed in README.md.
Emit coordinates, measurements and short identification strings only.
"""

import argparse
import csv
import hashlib
import json
from collections import Counter
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "points-and-direction"))
from forecast import brl  # noqa: E402
from sources import works  # noqa: E402

DATES = ("additional-tablets-bahaullah", 2337)
AQDAS = ("kitab-i-aqdas", 412)
KNOWN = {DATES, AQDAS}
SEAS = {"بحر", "البحر"}
PREDICT = {"من": -1, "في": 1, "در": 1, "از": -1}
PARTICLES = {
    p + x: x for x in PREDICT for p in (("", "و", "ف") if x in ("في", "من") else ("",))
}
PEARLS = {
    p + a + x
    for p in ("", "و", "ف")
    for a in ("", "ال", "ل")
    for x in ("لالي", "لئالي", "لءالي", "لاليء")
}
MARKS = (" في بحر بياني لعل تطلعون ", " من بحر الكبرياء لعل تجدون ")


def pearl(w):
    # A separate hamza seat on the first syllable distinguishes لئالي from nights.
    return (
        w.removesuffix("ٴ") in PEARLS
        or w.removesuffix("ٴ")[:-1] + "ي" in PEARLS
        and w.removesuffix("ٴ").endswith("ئ")
    )


def edges(words, i):
    for k in range(max(0, i - 7), min(i + 1, len(words) - 7)):
        yield tuple(words[k : k + 8])


def paragraphs(x):
    for n, g in groupby(enumerate(x.at), lambda t: t[1][0]):
        yield n, [x.w[i] for i, _ in g]


def get_seeds(vols):
    seeds = set()
    found = []
    for record in brl(vols):
        for n, w in paragraphs(record):
            if (record.key, n) not in KNOWN:
                continue
            for i, v in enumerate(w):
                if v in SEAS or pearl(v):
                    seeds.update(edges(w, i))
                    found.append((record.key, n, i + 1, v))
    assert {p[:2] for p in found} == KNOWN
    return seeds, found


def searches(seq, seeds, counts):
    for record in seq:
        panel = record.key[:2] if record.key[:2] in ("BH", "BB") else "BRL"
        if panel == "BRL" and not record.key[0].islower():
            continue
        counts[panel]["records"] += 1
        text = " " + " ".join(record.w) + " "
        anchored = panel != "BRL" and any(a in text for a in MARKS)
        for n, w in paragraphs(record):
            seas = [i for i, x in enumerate(w) if x in SEAS]
            if not seas:
                continue
            counts[panel]["sea"] += len(seas)
            pearls = [i for i, x in enumerate(w) if pearl(x)]
            for i in seas:
                prep = PARTICLES.get(w[i - 1] if i > 0 else "", "")
                if prep:
                    counts[panel][prep] += 1
                near = [j for j in pearls if abs(j - i) <= 20]
                if not near:
                    continue
                first = min(abs(j - i) for j in near)
                tied = sum(abs(j - i) == first for j in near) > 1
                short = hashlib.sha256(
                    " ".join(w[max(i - 5, 0) : i + 6]).encode()
                ).hexdigest()[:16]
                lead = i + 2 < len(w) and w[i + 2] == "لعل" and w[i] == "بحر"
                for j in near:
                    nearest = abs(j - i) == first
                    sign = int(j > i) or -1
                    overlap = any(e in seeds for k in (i, j) for e in edges(w, k))
                    why = ""
                    if not nearest:
                        why = "further"
                    elif tied:
                        why = "tie"
                    elif (record.key, n) in KNOWN:
                        why = "seed"
                    elif anchored or any(a in " " + " ".join(w) + " " for a in MARKS):
                        why = "anchor"
                    yield dict(
                        panel=panel,
                        work=record.key,
                        paragraph=n,
                        sea=i + 1,
                        pearl=j + 1,
                        sea_word=w[i],
                        pearl_word=w[j],
                        prep=prep,
                        gap=abs(j - i),
                        order=sign,
                        prediction=PREDICT.get(prep, 0),
                        first_exclusion=why,
                        seed_span=int(overlap),
                        eleven=short,
                        pivot=int(lead),
                        next_word=w[i + 3] if lead and i + 3 < len(w) else "",
                    )


def mark(rows):
    # Apply flags to the surviving rows separately at each sensitivity setting.
    for v in ("fixed", "strict", "far", "unique"):
        seen = set()
        forms = set()
        for row in rows:
            row[v] = 0
            if row["first_exclusion"]:
                continue
            if v != "fixed" and row["seed_span"]:
                continue
            if v in ("far", "unique") and row["gap"] <= 3:
                continue
            key = (row["panel"], row["work"], row["prep"])
            if key in seen:
                continue
            if v == "unique" and row["eleven"] in forms:
                continue
            seen.add(key)
            forms.add(row["eleven"])
            row[v] = 1


def report(rows):
    out = {}
    for panel in ("BRL", "BH", "BB"):
        data = [r for r in rows if r["panel"] == panel]
        out[panel] = {}
        for v in ("fixed", "strict", "far", "unique"):
            sub = [r for r in data if r[v]]
            res = out[panel][v] = {}
            for prep in (*PREDICT, ""):
                group = [r for r in sub if r["prep"] == prep]
                res[prep or "other"] = dict(
                    after=sum(r["order"] == 1 for r in group),
                    before=sum(r["order"] == -1 for r in group),
                    pivot=sum(r["pivot"] for r in group),
                )
            for lang, preps in (("ar", ("في", "من")), ("fa", ("در", "از"))):
                group = [r for r in sub if r["prep"] in preps]
                res[lang] = dict(
                    total=len(group),
                    works=len({r["work"] for r in group}),
                    right=sum(r["order"] == r["prediction"] for r in group),
                    common=max(sum(r["order"] == s for r in group) for s in [-1, 1]),
                )
    return out


def generate(volumes, collection, dest):
    assert (
        pearl("لآلیٴ".replace("آ", "ا").replace("ی", "ي"))
        and pearl("للئالي")
        and pearl("اللئالئ")
    )
    assert not pearl("ليالي") and not pearl("الليالي") and not pearl("اللؤلؤ")
    seeds, source = get_seeds(volumes)
    counts = {x: Counter() for x in ("BRL", "BB", "BH")}
    rows = list(searches(brl(volumes), seeds, counts))
    rows.extend(searches(works(collection), seeds, counts))
    mark(rows)
    hit = [
        (r["work"], r["order"], r["next_word"])
        for r in rows
        if r["first_exclusion"] == "seed" and r["pivot"]
    ]
    assert (DATES[0], -1, "تجدون") in hit and (AQDAS[0], 1, "تطلعون") in hit
    assert not any(r["first_exclusion"] and r["fixed"] for r in rows)
    payload = dict(seed_positions=source, totals=counts, comparisons=report(rows))
    dest.mkdir(exist_ok=True, parents=True)
    with (dest / "pairs.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (dest / "counts.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("Rows", len(rows), "Seed positions", source)
    for panel, t in payload["comparisons"].items():
        print(panel, t["fixed"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    p = argparse.ArgumentParser()
    p.add_argument("volumes", type=Path)
    p.add_argument("collection", type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    args = p.parse_args()
    generate(args.volumes, args.collection, args.out)
