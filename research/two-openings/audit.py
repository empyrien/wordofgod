"""Recheck sources, reconstructed masked prompts and paired judgments.
Run with: python3 -B audit.py RAW OUT PRIVATE
The source and prompt checks are deterministic. The grades are recorded observations.
"""

import re
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from across import source_map, tag, write
from exchange import read, report
from overlaps import measure

BASES = ("residue", "sound", "sum19", "carry", "scale", "part1", "part2", "part3", "part4")
STAGES = [s + f for s in BASES for f in ("Start", "Long")] + [
    "winners",
    "exchange",
    "variant",
    "handoff",
]


def positions(row):
    if "refs" in row:
        return [(p, int(i)) for p, i in (x.split(".") for x in row["refs"].split())]
    idx = [(row["work"], int(t)) for t in row["positions"].split()]
    if row.get("other"):
        idx.extend((row["other"], int(t)) for t in row["next"].split())
    return idx


def rows(out, stages=STAGES):
    table = {}
    for s in stages:
        for r in read(out, s + "-key"):
            assert r["id"] not in table
            table[r["id"]] = s, r, positions(r)
    return table


def verify_positions(raw, out, priv, stages=STAGES):
    table = rows(out, stages)
    src = source_map(raw, {p for _, _, seq in table.values() for p, i in seq})
    targets = []
    same = defaultdict(list)
    for s in stages:
        with (priv / (s + "-all.csv")).open() as h:
            import csv

            words = {row["id"]: row["text"] for row in csv.DictReader(h)}
        assert set(words) == {r for r, k in table.items() if k[0] == s}
        for code, text in words.items():
            _, r, idx = table[code]
            assert tag(text) == r["sha256"]
            same[s, tag(text)].append(code)
            if not idx:
                assert s == "variant" and r["group"] == "local"
                continue
            assert all(i >= 1 for p, i in idx)
            assert " ".join(src[p][2][i - 1] for p, i in idx) == text
            pos = [k for k, ((p, i), (q, j)) in enumerate(pairwise(idx), 1) if p != q or i + 1 != j]
            seq = tuple(src[p][1][i - 1] for p, i in idx)
            targets.append(((s, code, r["kind"], r["work"]), seq, pos))
    write(
        out,
        "same-words",
        "stage sha256 count ids",
        [
            [s, h, len(ids), " ".join(sorted(ids))]
            for (s, h), ids in sorted(same.items())
            if len(ids) > 1
        ],
    )
    measure(raw, out, targets)
    return table


def verify_grades(out, priv, table, stages=STAGES):
    rubric = (
        (Path(__file__).resolve().parent.parent / "open-passages/continuation.txt")
        .read_text()
        .strip()
    )
    seen = set()
    labels = defaultdict(dict)
    for s in stages:
        receipts = {r["review"]: r for r in read(out, s + "-sessions")}
        used = defaultdict(set)
        for r in read(out, s + "-grades"):
            code = r["id"]
            panel = int(r["panel"])
            session = r["session"]
            assert session in receipts and re.fullmatch("[0-9a-f]{64}", r["digest"])
            q = receipts[session]
            assert q["error"] == "0" and q["stop"] == "end_turn"
            assert q["model"] == "claude-opus-5-6"
            assert re.fullmatch("[0-9a-f]{64}", q["reply"])
            stage, row, _ = table[code]
            assert stage == s and panel in [1, 2] and panel not in labels[code]
            val = int(r["grade"])
            assert 0 <= val <= 3
            labels[code][panel] = val
            packet = row["packet"]
            used[session, packet, panel].add(code)
        assert len(used) == len(receipts) and set(receipts) == {r for r, k, j in used}
        for (session, k, j), ids in used.items():
            assert session not in seen
            seen.add(session)
            body = (priv / f"{s}-{k}-{j}.txt").read_text()
            assert tag(rubric + "\n" + body) == receipts[session]["prompt"], (s, session)
            assert ids == {x.split(" ", 1)[0] for x in body.splitlines()}
    assert set(labels) == set(table) and all(len(v) == 2 for v in labels.values())
    print(len(seen), "sessions", len(labels), "rows", 2 * len(labels), "grades")
    return labels


def method(stage, group):
    if stage.startswith("part"):
        return group.split("-")[0] + "-" + group.split("-")[-1]
    if stage.startswith("scale"):
        return group.split("-")[0]
    return group.split("-")[0]


def results(out, table, marks):
    overlap = {r["id"]: r for r in read(out, "overlap")}
    bykey = {}
    checks = []
    for code, (s, r, idx) in table.items():
        z = marks[code]
        hit = int(min(z.values()) == 3)
        g = r["group"]
        k = r["kind"]
        o = overlap.get(code, {})
        checks.append(
            [
                s,
                g,
                k,
                code,
                z[1],
                z[2],
                hit,
                *[
                    o.get(col, "")
                    for col in ("words", "joins", "longest", "longest_across", "unseen_pairs")
                ],
            ]
        )
        if s in ("winners", "exchange", "variant", "handoff"):
            continue
        islong = s.endswith("Long")
        name = method(s, g)
        key = name, g, k, islong
        assert key not in bykey
        bykey[key] = (code, hit, idx)
    write(
        out,
        "checked",
        "stage group kind id panel1 panel2 joint words joins longest across unseen",
        sorted(checks),
    )
    transitions = []
    totals = defaultdict(Counter)
    for (m, g, k, islong), (code, early, idx) in sorted(bykey.items()):
        if islong:
            continue
        c = totals[m, k]
        c["n"] += 1
        c["open"] += early
        if k == "random":
            continue
        final, long, seq = bykey[m, g, k, True]
        assert idx == seq[: len(idx)] and len(idx) < len(seq)
        c["full"] += long
        c["both"] += early * long
        c["lost"] += early * (1 - long)
        c["gained"] += long * (1 - early)
        transitions.append([m, g, k, code, final, early, long, early * long])
    write(out, "transitions", "method group arm opening extended first full both", transitions)
    write(
        out,
        "totals",
        "method arm n opening full both lost gained",
        [
            [
                m,
                k,
                c["n"],
                c["open"],
                *[c[q] if k != "random" else "" for q in ("full", "both", "lost", "gained")],
            ]
            for (m, k), c in sorted(totals.items())
        ],
    )
    report(out)


def audit(raw, out, priv, only=False):
    table = verify_positions(raw, out, priv)
    if not only:
        results(out, table, verify_grades(out, priv, table))


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:4]), only="--positions" in sys.argv[4:])
