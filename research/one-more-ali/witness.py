"""Enumerate the complete and short repeated names. Never fill gaps in a source."""

from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, corpus, extract, location, FOURTEEN, PERSON  # noqa: E402
from openings import save  # noqa: E402

F = "".join(dict.fromkeys(FOURTEEN))
R = "".join(t for i, t in enumerate(FOURTEEN) if t in FOURTEEN[:i])
VAR = {R[:i] + R[i + 1 :]: str(i + 1) + t for i, t in enumerate(R)}
CORE = {R, "AMAMHM", "AMAMH"}
D = CORE | set(VAR)
BLOCK = "FSJU"


def insertions(short, target=R):
    return [
        str(i + 1) + t
        for i in range(len(short) + 1)
        for t in PERSON
        if short[:i] + t + short[i:] == target
    ]


def counts(s):
    return dict(AM=s.count("AM"), MA=s.count("MA"))


def enumerate_runs(k, w, at, rows, n):
    names = list(extract(w))
    panel = k[:2]
    n[panel]["works"] += 1
    n[panel]["words"] += len(w)
    n[panel]["marks"] += len(names)
    for mode in ("all", "focus"):
        use = names if mode == "all" else [r for r in names if r[2] not in BLOCK]
        seq = "".join(r[2] for r in use)
        for size in (5, 6, 7):
            for j in range(len(use) - size + 1):
                a, b = use[j][0], use[j + size - 1][1]
                if b - a >= 48:
                    continue
                n[panel][mode + str(size)] += 1
                sig = seq[j : j + size]
                if sig not in D:
                    continue
                end = b + 1 == len(at) or at[b + 1][0] != at[b][0]
                if sig == "AMAMH":
                    if any(pos > b and at[pos][0] == at[b][0] for pos, _, _ in names):
                        continue
                mid = [(i, t) for i, _, t in names if a < i < b and t in BLOCK]
                if mode == "focus" and not mid:
                    continue
                if sig == "AMAMH":
                    n[panel][mode + "_last_mark"] += 1
                    if end:
                        n[panel][mode + "_last_token"] += 1
                group = use[j : j + size]
                parent = [
                    i for i, _, _ in group if i and w[i - 1] in ("بن", "ابن", "بنت")
                ]
                row = dict(
                    **location(k, at, a, b),
                    mode=mode,
                    kind="last_name"
                    if sig == "AMAMH" and not end
                    else "planned"
                    if sig in CORE
                    else "other_deletion",
                    signature=sig,
                    absent=VAR.get(sig, ""),
                    at_end=int(end),
                    parent_near=len(parent),
                    interrupt="".join(t for i, t in mid),
                    marks=" ".join(
                        str(at[i][0]) + "." + str(at[i][1]) for i, _, _ in group
                    ),
                    tokens=" ".join("_".join(w[i : h + 1]) for i, h, _ in group),
                )
                rows.append(row)
                if row["kind"] == "last_name":
                    continue
                n[panel][mode + ("_planned" if sig in CORE else "_diagnostic")] += 1


def main(base, school, out):
    n = {p: Counter() for p in ("BB", "BH", "AB", "SA", "SK")}
    rows = []
    for k, w, at in corpus(base, school):
        enumerate_runs(k, w, at, rows, n)
    fields = "works words marks all5 all6 all7 all_planned all_diagnostic all_last_token all_last_mark focus5 focus6 focus7 focus_planned focus_diagnostic focus_last_token focus_last_mark".split()
    totals = [dict(panel=p, **{f: z[f] for f in fields}) for p, z in n.items()]
    rows.sort(key=lambda r: (r["pin"], r["p"], r["start"], r["width"]))
    c.write(out / "windows.csv", rows)
    c.write(out / "totals.csv", totals)
    save(
        out / "positions.json",
        dict(
            ordinary=FOURTEEN,
            first=F,
            later=R,
            full=counts(R),
            dropping_one={s: dict(replace=insertions(s), **counts(s)) for s in VAR},
        ),
    )
    return rows, totals


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
