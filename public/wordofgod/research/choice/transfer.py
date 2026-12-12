"""Exploratory transfer to ‘Abdu’l-Bahá with unchanged fitted coefficients."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
import numpy as np
from sample import inventory, split, prepare
from study import design, score, evaluate, VALUES, interval


def transfer(folder, output):
    old = inventory.PIN
    try:
        inventory.PIN = re.compile(r'AB[0-9]{5}')
        extra = split(folder)[2]
    finally:
        inventory.PIN = old
    info, items = prepare(folder, extra)
    n = info['pairs'][0]
    base, augmented = design(items)
    b, ba = evaluate(score(base, n))
    a, aa = evaluate(score(augmented(VALUES), n))
    pin = np.array([p for p, _, _, _ in items[n:]])
    ab = np.char.startswith(pin, 'AB')
    no_short = np.array([all(len(w) >= 3 for window in windows[:2] for w in window)
                         for _, _, windows, _ in items[n:]])
    results = {}
    for label, mask in [('BB_BH', ~ab), ('AB', ab), ('BB_BH_no_short', ~ab & no_short),
                        ('AB_no_short', ab & no_short)]:
        delta = b[mask] - a[mask]
        results[label] = dict(pairs=int(mask.sum()), records=len(set(pin[mask])),
                              baseline_bits=b[mask].mean(), abjad_bits=a[mask].mean(),
                              baseline_accuracy=ba[mask].mean(), abjad_accuracy=aa[mask].mean(),
                              bits_saved=delta.mean(), bootstrap_95=interval(pin[mask], delta))
    output.write_text(json.dumps(results, indent=2, allow_nan=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    transfer(args.collection, args.output)
