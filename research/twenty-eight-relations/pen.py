"""Recover the operands in the commentary, including distinctions lost on normalizing letters.
The formulas are a transcription of a published explanation, not fits to output letters.
"""

from collections import Counter
from itertools import groupby
from pathlib import Path
import csv
import re
import sys
from names import write, dump, HERE
from diadem import INV
from sources import commentary, inv, scripture
from geometry import ABC
from into_tens import rank, NAMES

DIGIT = re.compile(r"\d+")
# B ordinary, b visible, A ordinary or visible (both one), E hamza.
# y and z = two distinct counts of spelled names in Rafati, BMT pp. 122-123.
AMOUNT = dict(B=2, b=1, A=1, E=1, y=2, z=3)
# ¶, formula, decimal destination, printed placement pp 133-141, INBA56 (printed),
# lexical sign at the output (checked against the first head of the block).
OPS = [
    (14, "B", 100, 133, 26, "راء"),
    (21, "BAz", 1, 134, 28, "واو"),
    (28, "b", 1, 135, 28, "الف"),
    (30, "bAzyy", 10, 135, 29, "صاد"),
    (32, "BAz", 10, 135, 29, "سين"),
    (36, "B", 1, 135, 30, "باء"),
    (44, "b", 100, 136, 31, "قاف"),
    (53, "bAyz", 10, 137, 32, "عين"),
    (59, "bAzyy", 100, 138, 32, "ظاء"),
    (60, "B", 10, 138, 33, "كاف"),
    (64, "BAyz", 1, 138, 33, "حاء"),
    (70, "bAyz", 100, 139, 34, "ذال"),
    (71, "BAE", 10, 139, 34, "ميم"),
    (80, "BA", 100, 139, 35, "شين"),
    (83, "BA", 10, 140, 35, "لام"),
    (84, "byyAz", 1, 140, 35, "طاء"),
    (85, "b", 1000, 140, 35, "غين"),
    (88, "BAyz", 10, 140, 35, "فاء"),
    (92, "BAy", 1, 141, 36, "هاء"),
    (93, "BA", 1, 141, 36, "جيم"),
    (95, "BAz", 100, 141, 36, "خاء"),
    (97, "BAE", 1, 141, 36, "دال"),
]
HIJAI = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
assert set(ABC) == set(HIJAI)


def original(collection):
    path = Path(collection)
    assert "AB00015" in commentary.ab_catalog(path)
    for archive in inv.SNAPSHOT["sha256"]:
        if archive.startswith("original-"):
            for f, raw in inv.contents(path, archive):
                if f == "AB00015.txt":
                    return {n: t for n, t in enumerate(commentary.paragraphs(raw), 1)}
    raise ValueError("missing AB00015")


def alphabet_score(s, text):
    # Keep only first appearance of the eligible letters in an ordered source.
    r = "".join(dict.fromkeys(c for c in text if c in s))
    idx = [r.index(c) for c in s if c in r]
    return dict(
        order=r,
        differences=len(set(s) ^ set(r)),
        prefix=next((i for i, (u, v) in enumerate(zip(s, r)) if u != v), min(len(s), len(r))),
        same=sum(u == v for u, v in zip(s, r)),
        consecutive=sum(b == a + 1 for a, b in zip(idx, idx[1:])),
        reversed=sum(b == a - 1 for a, b in zip(idx, idx[1:])),
        inversions=sum(y < x for i, x in enumerate(idx) for y in idx[i + 1 :]),
    )


def named(ps):
    out = []
    for p in range(14, 98):
        w = inv.normalize(ps[p]).split()
        names = [w[i + 1] for i, v in enumerate(w[:-1]) if v == "اسم" and w[i + 1].startswith("ال")]
        if p == 83:
            assert "اللطيف" in w
            names = ["اللطيف"]
        if p == 29:
            assert "الاخر" in w or "والاخر" in w
            names.append("الاخر")
        assert len(names) == 1 + (p in {29, 66}), (p, names)
        for t in names:
            out.append((len(out) + 1, p, t[2], t))
    assert len(out) == len({a[-1] for a in out}) == 86
    return out


def run(collection, simple):
    ps = original(collection)
    ns = named(ps)
    write("pen-names.csv", "index paragraph initial name", ns)
    allg = [(group, list(items)) for group, items in groupby(ns, key=lambda z: z[2])]
    assert len(allg) == 22
    outputs = []
    summary = Counter()
    for (p, code, place, page, ms, label), (letter, names) in zip(OPS, allg, strict=True):
        assert names[0][1] == p
        raw = ps[p]
        w = inv.normalize(raw).split()
        # Literal digit test independent of the calculation.
        d = [int(n) for n in DIGIT.findall(raw)]
        assert len(d) <= 1
        num = d[0] if d else ""
        t = [i for i in range(len(w)) if rank(w, i)]
        if place != 1:
            assert t and rank(w, t[0]) == place, (p, place, t)
        assert label in {s.removeprefix("ال") for s in w}
        amount = sum(AMOUNT[c] for c in code)
        pred = INV.get(place * amount, "-")
        # Drop Rafati's [عدد ظاهر] twice to see the other possible reading.
        bare = code.replace("b", "B") if "[" in raw and p in {53, 70} else code
        no_insert = INV.get(place * sum(AMOUNT[c] for c in bare), "-")
        good = num == amount if d else ""
        summary["all"] += 1
        summary["hits"] += pred == letter
        summary["without_brackets"] += no_insert == letter
        summary["figures"] += bool(d)
        summary["agree"] += bool(good)
        if place != 1:
            summary["ranks"] += 1
            summary["figures_rank"] += bool(d)
            summary["agree_at_rank"] += bool(good)
        outputs.append(
            (
                p,
                code,
                "+".join(str(AMOUNT[c]) for c in code),
                amount,
                num,
                place,
                amount * place,
                pred,
                letter,
                no_insert,
                names[0][-1],
                len(names),
                page,
                ms,
            )
        )
    write(
        "pen-operations.csv",
        "paragraph recipe sum input written place value guess actual without_brackets first_name count print_page inba56",
        outputs,
    )
    obs = "".join(t[0] for t in allg)
    q = "".join("".join(w) for k, w in scripture(simple) if k.startswith("68."))
    base = "بسماللهالرحمنالرحيم"
    if q.startswith(base):
        q = q[len(base) :]
    q = q.translate(str.maketrans("ؤئىة", "وييه"))
    modes = {"abjad": ABC, "hijai": HIJAI, "q68": q, "with_basmala": base + q}
    counts = Counter(n[2] for n in ns)
    rng = {}
    for i in range(1, 10):
        rng[i] = [INV[n * i] for n in [1, 10, 100, 1000] if n * i in INV and INV[n * i] in obs]
    positions = {
        r["pos"]: r
        for r in csv.DictReader((HERE / "tens-first.csv").open())
        if r["work"] == "AB00015" and r["mode"] == "either"
    }
    assert len(positions) == 15
    # ¶100 input to be independently read from the actual 50.
    source = inv.normalize(ps[100])
    assert [int(n) for n in DIGIT.findall(ps[100])] == [50]
    assert "النون" in source.split() and "الاحاد تخرج منه الهاء" in source
    rows = []
    for loc, row in positions.items():
        p = int(loc.split(".")[0])
        r = ps[p]
        assert len(DIGIT.findall(r)) <= 1
        d = next(iter(DIGIT.findall(r)), None)
        if d is None:
            continue
        u = int(d)
        a = int(row["level"])
        b = int(row["observed"])
        assert b == NAMES[row["right"]][0]
        x = [int(d[0]), int(d[-1]), sum(map(int, d)), (u - 1) % 9 + 1, u]
        rows.append(
            (
                p,
                u,
                a,
                b,
                *[int(v * a == b) for v in x],
                int(
                    u // int(d[0]) in {1, 10, 100, 1000} and int(d[0]) * a == b and u % int(d[0]) == 0
                ),
            )
        )
    write(
        "pen-figures.csv",
        "paragraph input place observed first last once reduced keep single_significant",
        rows,
    )
    dump(
        "pen.json",
        dict(
            comparisons={k: alphabet_score(obs, s) for k, s in modes.items()},
            actual=obs,
            missing="".join(c for c in ABC if c not in obs),
            totals=summary,
            names=len(ns),
            groups=counts,
            families=rng,
            candidates=len(positions),
            with_figures=len(rows),
            method_totals=[sum(t[k] for t in rows) for k in range(4, 10)],
        ),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
