"""Reopen every qualifying opposite pair and record exact local clues and Syria parallels."""

import re
from itertools import pairwise
from collections import Counter, defaultdict
from pathlib import Path
import sys
from turns import c, location, idx, cue_terms, HERE, documents
from mirror import MATCH

COUNTS = re.compile(
    r"(?<!\S)(?:[وف]?[لب]?(?:ال)?)?(?:202|606|م(?:ائ|ئ|اي|ي|ا)ت(?:ان|ين) *و *اثن(?:ان|ين|تان|تين)|اثن(?:ان|ين|تان|تين) *و *م(?:ائ|ئ|اي|ي|ا)ت(?:ان|ين)|ست[هة]? *م(?:ائ|ئ|اي|ي|ا)[هة]? *و *ست[ةه]?|ست[ةه]? *و *ست[ةه]? *م(?:ائ|ئ|اي|ي|ا)[هة]?|(?:دو *صد|دويست) *و *دو|شش *صد *و *شش)(?!\S)"
)
LAND = {"بر", "ببر", "وبر", "فبر", "ببرك", "فببر", "وببر", "البر"}


def gather(base, school, qfile, out, private=False):
    records, examples, all_forms, exam = [], [], [], []
    check = defaultdict(Counter)
    for k, w, at in documents(base, school, qfile):
        for m, lookup in MATCH.items():
            hits = [(i, lookup[t]) for i, t in enumerate(w) if t in lookup]
            for (a, x), (b, y) in pairwise(hits):
                if x == y or b - a >= 10:
                    continue
                t = check[k[:2], m]
                t["opposed"] += 1
                clues = cue_terms(w, a, b)
                # The word between the marked terms and up to 48 on each side.
                region = " ".join(w[max(0, a - 48) : b + 49])
                digits = COUNTS.findall(region)
                art = w[a] in ("البر", "الرب") and w[b] in ("البر", "الرب")
                t["solutions"] += bool(digits)
                t["articles"] += art
                for f, v in clues.items():
                    t[f] += bool(v)
                if (
                    art
                    or digits
                    or clues["numeric"]
                    or clues["letter"]
                    or clues["witr"]
                ):
                    row = dict(
                        **location(k, at, a, b),
                        rule=m,
                        order=x + y,
                        both_articles=int(art),
                        text=" ".join(w[a : b + 1]),
                        target=" ".join(digits),
                        **clues,
                    )
                    records.append(row)
                    if private:
                        exam.append({**row, "region": region})
            if m == "close" and k in (
                "BB00076",
                "BB00032",
                "BH00505",
                "BB00654",
                "BB00455",
            ):
                for (a, x), (b, y) in pairwise(hits):
                    if x == y:
                        continue
                    all_forms.append(
                        dict(
                            **location(k, at, a, b),
                            first=w[a],
                            second=w[b],
                            order=x + y,
                            first_at=idx(at[a]),
                            second_at=idx(at[b]),
                        )
                    )
        for i, word in enumerate(w[:-1]):
            if word in LAND and w[i + 1] in ("الشام", "شام"):
                examples.append(
                    dict(
                        pin=k,
                        p=at[i][0],
                        word=at[i][1],
                        before=" ".join(w[max(0, i - 5) : i]),
                        place=" ".join(w[i : i + 2]),
                        after=" ".join(w[i + 2 : i + 8]),
                    )
                )
    if private:
        c.write(out / "windows.csv", exam)
        return
    rfields = ["opposed", "articles", "solutions", *cue_terms([""], 0, 0)]
    totals = [
        dict(panel=p, rule=rule, **{f: ct[f] for f in rfields})
        for (p, rule), ct in sorted(check.items())
    ]
    for name, rows in [
        ("crossings", all_forms),
        ("place", examples),
        ("nearest", records),
        ("coverage", totals),
    ]:
        c.write(out / (name + ".csv"), rows)
    return totals, examples, records


if __name__ == "__main__":
    gather(
        *map(Path, sys.argv[1:4]),
        Path(sys.argv[4]) if len(sys.argv) > 4 else HERE,
        len(sys.argv) > 4,
    )
