"""Reproduce the later, exploratory progression and context audit."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from chains import ALIASES, diff
from corpus import normalize, paragraphs, records
from partners import keys, val

SEEDS = {"BB00090", "BH11278"}
START = ("قائم", "قيوم")
THREE = {"وهاب", "وجه", "يد"}
SQUARE = re.compile(r"(?<!\S)[وف]?ا?ضرب(?: \S+){0,3} في (?:عد |عدد )?نفسه\b")


def one(word):
    return word.replace("ئ", "ء")


def value(word):
    return val(one(word))


def qaf(w):
    return len(w) == 4 and w.startswith("ق")


def runs(words):
    row = []
    for i, t in enumerate(words):
        if t == "و" and row and i + 1 < len(words) and words[i + 1].startswith("ال"):
            continue
        w = t.removeprefix("و")
        if w.startswith("ال") and len(w) > 2 and val(w[2:]) >= 0:
            row.append((i + 1, w[2:]))
        elif row:
            yield row
            row = []
    if row:
        yield row


def test_key(rows, k, step=14):
    score = np.zeros(k.shape[1], dtype=np.int64)
    for j in range(0, len(rows), 400):
        block = rows[j : j + 400]
        match = np.ones((len(block), len(score)), dtype=bool)
        for i in [0, 1]:
            mat = np.array([diff(one(r[i + 1]), one(r[i])) for r in block], dtype="f")
            assert np.abs(mat).sum(1).max() < 16000
            match &= mat @ k == step
        score += match.sum(axis=0)
    return {
        "real": int(score[0]),
        "median": float(np.median(score[1:])),
        "q99": float(np.quantile(score[1:], 0.99)),
        "p": float((score >= score[0]).mean()),
    }


def check(table, k=None):
    out = {}
    for name in ["all", "same_initial_four_letters"]:
        rows = sorted(
            r
            for r in table
            if name == "all" or (len({w[0] for w in r}) == 1 and all(len(w) == 4 for w in r))
        )
        hits = []
        steps = Counter()
        for r in rows:
            a, b, c = map(value, r)
            if b - a == c - b and b - a:
                steps[b - a] += 1
                if b - a == 14 or name != "all":
                    hits.append([r, b - a, *table[r]])
        row = {
            "types": len(rows),
            "nonzero_progressions": sum(steps.values()),
            "positive_14": steps[14],
            "examples": hits,
        }
        if k is not None:
            row["alternative_keys"] = test_key(rows, k)
            assert row["alternative_keys"]["real"] == steps[14]
        out[name] = row
    return out


def analyze(folder):
    out = {}
    lex = defaultdict(Counter)
    k = keys()
    for author in ["BB", "BH"]:
        data = {}
        other = {}
        continuations = []
        squares = []
        near = []
        for pin, _, raw in records(folder, author):
            for n, par in enumerate(paragraphs(raw), 1):
                t = normalize(par)
                if "ضرب" in t:
                    for m in SQUARE.finditer(t):
                        if "هو" in m.group().split() or "هو" in t[: m.start()].split()[-3:]:
                            squares.append([pin, n, m.group()])
                words = t.split()
                if author == "BH":
                    items = [(i, v) for i, w in enumerate(words) if (v := ALIASES.get(w))]
                    present = {w for i, w in items}
                    if THREE <= present:
                        spans = [
                            (j - i + 1, i, j)
                            for i, _ in items
                            for j, _ in items
                            if i < j and THREE <= {w for h, w in items if i <= h <= j}
                        ]
                        width, i, j = min(spans)
                        joined = sum(w != "و" for w in words[i : j + 1])
                        near.append([pin, n, sorted(present), i + 1, width, joined])
                for row in runs(words):
                    seq = [w for i, w in row]
                    if author == "BB" and pin not in SEEDS:
                        for w in seq:
                            if qaf(w):
                                lex[value(w)][w] += 1
                    for i in range(len(row) - 1):
                        pos = row[i][0]
                        if tuple(seq[i : i + 2]) == START:
                            c = seq[i + 2] if i + 2 < len(seq) else None
                            later = next((w for w in seq[i + 2 :] if qaf(w)), None)
                            continuations.append([pin, n, pos, c, later])
                        r = tuple(seq[i : i + 3])
                        if len(set(r)) != 3:
                            continue
                        data.setdefault(r, [pin, n, pos])
                        if pin not in SEEDS:
                            other.setdefault(r, [pin, n, pos])
        out[author] = {
            "all": check(data),
            "without_examples": check(other, k if author == "BH" else None),
            "pair_next_and_next_qaf": sorted(continuations),
            "square_candidates": sorted(squares),
        }
        if author == "BH":
            out[author]["three_in_paragraph"] = sorted(near)
    out["BB_lexicon"] = {
        "types": sum(map(len, lex.values())),
        "candidates": {v: dict(sorted(lex[v].items())) for v in (161, 165, 170, 184)},
    }
    return out


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(analyze(Path(sys.argv[1])), indent=2, ensure_ascii=False) + "\n",
        encoding="utf8",
    )
