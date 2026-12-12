"""Post-result feature checks with the same split and eligible pairs."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import numpy as np
from study import prepare, design, score, evaluate, contrast, VALUES, VISIBLE, interval


def orthography(window):
    c = window[2]
    row = []
    # Context interactions with candidate morphology and letter composition.
    for i in VISIBLE:
        word = window[i]
        row.extend([c[0] == word[0], c.startswith('ال') == word.startswith('ال'),
                    -abs(len(word) - len(c)), -abs(len(set(word)) - len(set(c)))])
        for predicate in (len(word) <= 2, word == 'و', word == 'تو'):
            row.extend([predicate * x for x in (c.startswith('ال'), c.startswith('و'),
                                                len(set(c)), sum(ch in 'اوي' for ch in c))])
    return row


def diagnose(info, items, output):
    n = info['pairs'][0]
    pin = np.array([p for p, _, _, _ in items[n:]])
    base, augmented = design(items)
    numbers = augmented(VALUES)[:, base.shape[1]:]
    log = np.arange(numbers.shape[1]) % 5 == 1
    extra = contrast(np.array([[orthography(w) for w in windows] for _, _, windows, _ in items]))
    results = {}
    for label, x in [('original', base), ('expanded', np.column_stack((base, extra)))]:
        loss, acc = evaluate(score(x, n))
        results[label] = dict(baseline_bits=loss.mean(), baseline_accuracy=acc.mean())
        for name, features in [('all', numbers), ('log_only', numbers[:, log]),
                               ('without_log', numbers[:, ~log])]:
            y, ya = evaluate(score(np.column_stack((x, features)), n))
            results[label][name] = dict(bits_saved=(loss-y).mean(), accuracy=ya.mean(),
                                        bootstrap_95=interval(pin, loss-y))
    output.write_text(json.dumps(results, indent=2, allow_nan=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    diagnose(*prepare(args.collection), args.output)
