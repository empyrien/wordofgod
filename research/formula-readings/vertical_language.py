"""Calibration of unspaced.py on the multicolumn manuscript, no adjustments.
python3 -B vertical_language.py RAW SOURCE_TABLES_DIR OUT
"""
from pathlib import Path
import sys
import numpy as np
from unspaced import N, LANG, BYTE, digest, rng, check, books, Model, read, write, clean, score
from vertical_read import letters


def within(w):
    """A new letter contributes once, with up to three preceding letters."""
    return w.translate(BYTE).encode('latin-1')


def shuffled(model, pieces, tag, physical=None):
    assert len(pieces) in (17, 34)
    r = rng(tag)
    bank = [within(z) for z in pieces]
    idx = np.tile(np.arange(len(bank)), (N+1, 1))
    if physical is None:
        physical = [list(range(i, i+17)) for i in range(0, len(bank), 17)]
    assert sorted(j for group in physical for j in group) == list(range(len(pieces)))
    for group in physical:
        assert len(group) == 17
        a = idx[1:, group]
        r.permuted(a, axis=1, out=a)
        idx[1:, group] = a
        assert np.all(np.sort(idx[1:, group], axis=1) == group)
    # An empty fragment stays at the position assigned by the same permutation.
    seq = b''.join(bank[j] for row in idx for j in row)
    a = np.frombuffer(seq, np.uint8).reshape(N+1, -1).astype('i')
    raw = model.evaluate(a)
    assert list(raw[:, 0]) == model.reference(''.join(pieces))
    inherited = np.sum([model.reference(z) for z in pieces if z], axis=0)
    seam = raw - inherited[:, None]
    entry = dict(n=a.shape[1], pieces=len(pieces), nonempty=sum(bool(z) for z in pieces),
                 inherited_ar=int(inherited[0]), inherited_fa=int(inherited[1]))
    for name, values in [('raw', raw), ('seam', seam)]:
        best = values.max(axis=0)
        entry[name+'_lang'] = LANG[int(values[:, 0].argmax())]
        entry[name+'_score'] = int(best[0])
        entry[name+'_exceed'] = int((best[1:] >= best[0]).sum())
        entry[name+'_p'] = (1+entry[name+'_exceed'])/(N+1)
    return entry


def run(raw, src, out):
    check()
    train, _ = books(raw)
    model = Model(train)
    rows = read(src/'vertical-letters.csv')
    keys = read(src/'vertical-key.csv')
    ordinary, intact, ledger, physical = [], [], [], []
    for reader in ('lead', 'reserve'):
        data = [r for r in rows if r['reader'] == reader]
        assert [(r['leaf'], int(r['line'])) for r in data] == [
            (leaf, i) for leaf in ('15a', '15b') for i in range(1, 18)]
        for q in keys:
            order = [int(z)-1 for z in q['order'].split()]
            assert sorted(order) == list(range(34))
            col, code = q['col'], q['code']
            w = [letters(data[j][col]) for j in order]
            if reader == 'lead':
                assert digest(''.join(w)) == q['sha256']
            pieces = [clean(z) for z in w]
            arm = 'vertical-'+reader
            row = score(model, arm, code, 'ar', ''.join(pieces), len(keys))
            ordinary.append(row)
            info = dict(reader=reader, code=code, col=col, rule=q['rule'])
            for j, (a, b) in enumerate(zip(pieces, pieces[1:]), 1):
                ledger.append(dict(**info, after=j, source_a=order[j-1]+1,
                                   source_b=order[j]+1, a=a, b=b))
            # The pair exchange crosses the physical boundary at lines 17 and 18.
            # The archived first calculation used the first/last 17 positions in
            # the sequence instead. Keep it, and preserve physical faces here.
            groups = [[j for j, u in enumerate(order) if u//17 == side] for side in (0, 1)]
            for part, group in [('15a', groups[0]), ('15b', groups[1]), ('all', None)]:
                if group is None:
                    idx = range(34)
                    layout = sorted(groups)
                    tag = 'all'
                else:
                    idx, layout = group, None
                    tag = 'first' if group[0] == 0 else 'last'
                result = shuffled(model, [pieces[i] for i in idx], f'{arm}:{code}:pieces:{tag}', layout)
                physical.append(dict(**info, part=part, **result))
            for part, subset in [('first', pieces[:17]), ('last', pieces[17:]), ('all', pieces)]:
                result = shuffled(model, subset, f'{arm}:{code}:pieces:{part}')
                intact.append(dict(**info, part=part, **result))
                if part == 'all':
                    if q['rule'] != 'pairs':
                        assert result == {k: physical[-1][k] for k in result}
                    assert row['full_score'] == result['raw_score']
                    print(reader, code, row['full_p'], row['pass_both'], result['raw_p'],
                          result['seam_p'], flush=True)
    write(out/'vertical-language.csv', ordinary)
    write(out/'vertical-pieces.csv', intact)
    write(out/'vertical-joins.csv', ledger)
    write(out/'vertical-faces.csv', physical)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
