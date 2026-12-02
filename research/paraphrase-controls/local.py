"""Re-evaluate the published longest path with local chapter shuffles."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "bab-sequences"))
from sequences import DISCOVERY, ITERATIONS, anchors, cross_path, orders, qa, quran


def check(inba, quran_path):
    verses, index = quran(quran_path)
    ordinal = {key:i for i, key in enumerate(verses)}
    chapters, _ = qa(inba)
    positions = anchors(chapters, index)
    sources = {n:sorted({key for segment in groups.values() for key in segment})
               for n, groups in positions.items()}
    parts = orders(DISCOVERY)
    observed = cross_path(sources, parts, ordinal)
    results = {}
    for size in (3, 5):
        rng = random.Random(190600 + size)
        hist = Counter()
        for _ in range(ITERATIONS):
            shuffled = []
            for group in parts:
                draws = []
                for i in range(0, len(group), size):
                    block = group[i:i + size]
                    draws.extend(rng.sample(block, len(block)))
                shuffled.append(draws)
            hist[len(cross_path(sources, shuffled, ordinal))] += 1
        exceeded = sum(count for value, count in hist.items() if value >= len(observed))
        results[size] = dict(distribution=dict(sorted(hist.items())), equal_or_longer=exceeded,
                             p=(1 + exceeded) / (1 + ITERATIONS))
    return dict(inba_sha256=sha256(inba.read_bytes()).hexdigest(),
                quran_sha256=sha256(quran_path.read_bytes()).hexdigest(),
                path=observed, permutations=ITERATIONS, comparisons=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inba", type=Path)
    parser.add_argument("quran", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(check(args.inba, args.quran), indent=2) + "\n")
