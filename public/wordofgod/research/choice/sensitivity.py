"""Post-result sensitivity check. Preserve units, tens and hundreds groups."""
import argparse
import json
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
import numpy as np
from study import prepare, design, score, evaluate, VALUES


def sensitivity(info, items, output):
    n = info['pairs'][0]
    base, augmented = design(items)
    loss, _ = evaluate(score(base, n))

    def improvement(values):
        return (loss - evaluate(score(augmented(values), n))[0]).mean()

    observed = improvement(VALUES)
    rng = Random(192813)
    null = []
    for _ in range(199):
        values = []
        for start in (0, 9, 18):
            block = VALUES[start:start + 9]
            rng.shuffle(block)
            values.extend(block)
        null.append(improvement(values + [1000]))
    result = dict(bits_saved=observed, random_median=np.median(null),
                  rank_fraction=(1 + sum(x >= observed for x in null)) / 200,
                  random_bits_saved=null)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    sensitivity(*prepare(args.collection), args.output)
