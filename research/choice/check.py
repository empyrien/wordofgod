"""Small independent checks on orientation, exclusion, adjacency and the optimizer."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import minimize
from sample import BASE, VALUES, spans, trials, remove_seen
from study import score, contrast, evaluate

assert len(BASE) == len(set(BASE)) == len(VALUES) == 28
assert sum(dict(zip(BASE, VALUES))[ch] for ch in 'وحيد') == 28
assert spans(tuple('abcde')) == (('a', 'c'), ('b', 'c'), ('c', 'd'), ('c', 'e'), ('b', 'c', 'd'))
record = ('BH99999', 'Ara', ['يا رب كريم قد كنت يا من عليم انت هو'.split()])
pair, = list(trials([record]))
assert not remove_seen([pair], [(record[0], record[1], [list(pair[2][2])])])
assert remove_seen([pair], []) == [pair]
x = np.random.default_rng(123).normal(size=(120, 4, 5))
assert np.array_equal(contrast(x), -contrast(x[:, [2, 3, 0, 1]]))
m = contrast(x)
m[:, 0] += 1.2
u = m / np.sqrt(np.mean(m[:100]**2, axis=0))
fit = minimize(lambda b: np.logaddexp(0., -(u[:100] @ b)).sum() + 0.5 * (b @ b), np.zeros(5))
assert fit.success and np.allclose(score(m, 100), u[100:] @ fit.x, atol=1e-5)
assert evaluate(np.zeros(1)) == (1, .5)
print('Checks passed')
