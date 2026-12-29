"""Merge shards, apply the frozen thresholds and label known letter orders."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
HIJA = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
SIX = "فردحيقيومحكمعدلقدوس"


def follow(letters, order):
    """Share of agreeing letters that lie on one diagonal of a known order, forward or back."""
    kept = [(i, c) for i, c in enumerate(letters) if c != "·"]
    best = 0
    for seq in (order, order[::-1]):
        for shift in range(-len(letters), len(seq)):
            best = max(best, sum(0 <= i + shift < len(seq) and seq[i + shift] == c for i, c in kept))
    return best / len(kept) if kept else 0


def label(letters):
    scores = {n: follow(letters, o) for n, o in (("abjad", ABJAD), ("hija", HIJA), ("six names", SIX))}
    name = max(scores, key=scores.get)
    return (name if scores[name] >= .8 else "other"), {k: round(v, 2) for k, v in scores.items()}


def main(folder):
    folder = Path(folder)
    limits = json.loads((HERE / "thresholds.json").read_text())
    kept, seen = [], set()
    for f in limits:
        for path in sorted(folder.glob(f"test-{f}*.json")):
            for r in json.loads(path.read_text(encoding="utf8"))["rows"]:
                r["passes"] = r["score"] > limits[f]["threshold"]["within" if r["within"] else "across"]
                key = (f, r["a"]["id"], r["b"]["id"], str(r["a"]["places"]), str(r["b"]["places"]),
                       r["a"]["stream"], r["b"]["stream"])
                if key in seen:
                    continue
                seen.add(key)
                r["order"], r["shares"] = label(r["letters"])
                kept.append(r)
    kept.sort(key=lambda r: (-r["score"], r["family"], r["a"]["id"], r["b"]["id"]))
    return kept


if __name__ == "__main__":
    rows = main(sys.argv[1])
    dest = HERE / "segments.json"
    dest.write_text(json.dumps(rows, ensure_ascii=False, indent=0) + "\n", encoding="utf8")
    passed = [r for r in rows if r["passes"]]
    print(len(rows), "segments,", len(passed), "above threshold")
