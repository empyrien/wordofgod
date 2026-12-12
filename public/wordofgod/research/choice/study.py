"""Compare paired logistic models with and without letter-sum features."""
import argparse
import json
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
import numpy as np
from scipy.special import expit
from scipy.linalg.blas import dsyrk
from sample import prepare, VISIBLE, BASE, VALUES, FOLD


def contrast(x):
    return (x[:, 0] + x[:, 1]) - (x[:, 2] + x[:, 3])


def design(items):
    words = {}
    indices = np.array([[[words.setdefault(w, len(words)) for w in window] for window in windows]
                        for _, _, windows, _ in items])
    letters = np.zeros((len(words), len(BASE)), dtype=np.int32)
    for word, i in words.items():
        for ch in word.translate(FOLD):
            if ch != 'ء':
                letters[i, BASE.index(ch)] += 1
    base = contrast(np.array([row for _, _, _, row in items]))

    def augmented(values):
        sums = (letters @ np.array(values, dtype=np.int32))[indices]
        x, y = sums[:, :, 2:3], sums[:, :, VISIBLE]
        z = np.stack([x == y, -abs(np.log1p(x) - np.log1p(y)), (x-y) % 9 == 0,
                      (x-y) % 19 == 0, (x+y) % 19 == 0], axis=-1)
        return np.column_stack((base, contrast(z).reshape(len(items), -1)))
    return base, augmented


def score(features, n):
    # Margins already oriented toward the source, equivalent to randomly
    # flipping assignments and labels together in a model without intercept.
    rms = np.sqrt(np.mean(features[:n]**2, axis=0))
    x = np.ascontiguousarray(features[:n] / np.where(rms, rms, 1))
    beta = np.zeros(x.shape[1])
    for _ in range(50):
        p = expit(-(x @ beta))
        weighted = x * np.sqrt(p * (1-p))[:, None]
        h = dsyrk(1., weighted.T)
        h += np.triu(h, 1).T + np.eye(len(beta))
        step = np.linalg.solve(h, x.T @ p - beta)
        beta += step
        if np.max(abs(step)) < 1e-9:
            return features[n:] @ (beta / np.where(rms, rms, 1))
    raise ArithmeticError('No convergence')


def evaluate(margin):
    return np.logaddexp(0., -margin) / np.log(2.), (margin > 0) + 0.5 * (margin == 0)


def interval(pin, delta):
    rng = Random(192812)
    ids, count = np.unique(pin, return_inverse=True)
    totals = np.bincount(count, weights=delta)
    sizes = np.bincount(count)
    draws = []
    for _ in range(2000):
        picks = rng.choices(range(len(ids)), k=len(ids))
        draws.append(totals[picks].sum() / sizes[picks].sum())
    return np.percentile(draws, [2.5, 97.5]).tolist()


def study(info, items, output):
    n = info['pairs'][0]
    pin = np.array([p for p, _, _, _ in items[n:]])
    lang = np.array([l for _, l, _, _ in items[n:]])
    base, augmented = design(items)
    b, ba = evaluate(score(base, n))
    a, aa = evaluate(score(augmented(VALUES), n))
    delta = b - a
    groups = {'all': np.full(len(pin), True), 'Ara': lang == 'Ara', 'Per': lang == 'Per',
              'BB': np.char.startswith(pin, 'BB'), 'BH': np.char.startswith(pin, 'BH')}
    info['test'] = {name: dict(pairs=int(i.sum()), records=len(set(pin[i])),
                              baseline_bits=b[i].mean(), abjad_bits=a[i].mean(),
                              baseline_accuracy=ba[i].mean(), abjad_accuracy=aa[i].mean(),
                              bits_saved=delta[i].mean()) for name, i in groups.items()}
    info['bootstrap_95'] = interval(pin, delta)
    print(info['test'], info['bootstrap_95'], flush=True)
    rng = Random(192811)
    null = []
    for i in range(199):
        values = VALUES.copy()
        rng.shuffle(values)
        losses, _ = evaluate(score(augmented(values), n))
        null.append((b - losses).mean())
        if i % 25 == 24:
            print(i+1, 'reassignments', flush=True)
    info['random_bits_saved'] = null
    info['random_median'] = np.median(null)
    info['rank_fraction'] = (1 + sum(v >= delta.mean() for v in null)) / 200
    info['passes'] = bool(info['bootstrap_95'][0] > 0 and info['rank_fraction'] <= .05)
    output.write_text(json.dumps(info, indent=2, allow_nan=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    study(*prepare(args.collection), args.output)
