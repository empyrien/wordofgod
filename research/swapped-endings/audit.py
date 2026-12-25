#!/usr/bin/env python3
"""Audit saved trials using only prepared local input. Python 3.9 standard library."""
import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import contrast as spec


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def check(condition, name, failures):
    if not condition:
        failures[name] += 1


def interval(data, z):
    n = len(data)
    if n < 2:
        return dict(n=n, mean=None, low=None, high=None)
    mean = sum(data) / n
    var = max(sum((v - mean) ** 2 for v in data) / (n - 1), 1e-9) / n
    radius = z * math.sqrt(var)
    return dict(n=n, mean=round(mean, 4), low=round(mean - radius, 4),
                high=round(mean + radius, 4))


def count_scores(scores):
    c = Counter(scores)
    return dict(n=len(scores), wins=c[1], losses=c[0], ties=c[.5],
                **{k: v for k, v in interval(scores, spec.Z).items() if k != 'n'})


def metadata(raw):
    catalogue = {row['pin']: row for row in rows(raw / 'records.csv')}
    records, family_splits, failures = {}, defaultdict(set), Counter()
    with (raw / 'records.tsv').open(encoding='utf-8-sig') as file:
        for line in file:
            pin, fam, _, split, payload = line.split(None, 4)
            split = int(split)
            family_splits[fam].add(split)
            fields = payload.split()
            n = int(fields[0])
            ends = list(map(int, fields[1:n+1]))
            total = int(fields[n+1])
            check(pin not in records, 'duplicate record pin', failures)
            row = catalogue.get(pin)
            check(row is not None and row['family'] == fam and int(row['split']) == split,
                  'catalogue metadata mismatch', failures)
            records[pin] = (fam, split, ends, total)
    return records, family_splits, failures


def resolve(encoded, recs):
    pin, para, first, second = re.fullmatch(r'([^:]+):p(~?\d+)w(\d+)>w(\d+)', encoded).groups()
    rec = recs[pin]
    p = rec.paras.index(para)
    a, b = rec.spans[p]
    j = a + int(first)
    k = a + int(second) - 1
    return rec, p, a, b, j, k


def features(model, resolved):
    r, _, a, b, j, k = resolved
    t = r.tok
    left = t[j-12:j]
    right = t[k:k+12]
    near = t[max(a, j-40):min(b, k+40)]
    return left, right, near, t[j-1], t[k]


def fourwords(t):
    return set(zip(t, t[1:], t[2:], t[3:]))


def score_credit(x):
    return int(x > 0) if abs(x) > 1e-9 else .5


def verify_forms(raw, root, recs, vocab):
    expected = {}
    for directory in ('first', 'reserved'):
        for row in rows(root / directory / 'trials.csv'):
            for field in ('first', 'second'):
                r, p, a, b, j, k = resolve(row[field], recs)
                expected[r.pin, r.paras[p]] = r.tok[a:b]
    counts = Counter()
    with (raw / 'forms.tsv').open(encoding='utf-8-sig') as file:
        for line in file:
            fields = line.rstrip('\r\n').split('\t', 2)
            if len(fields) < 3:
                continue
            pin, para, remaining = fields
            key = (pin, para)
            if key not in expected:
                continue
            words = [w.strip() for w in remaining.split('\t') if w.strip()]
            counts['forms_paragraphs_found'] += 1
            counts['tokens_with_listed_punctuation'] += sum(any(c in spec.PUNCT for c in word) for word in words)
            tokens = [vocab.get(spec.fold(w), vocab['#']) for w in words]
            original = expected.pop(key)
            if len(tokens) != len(original):
                counts['length_disagreement'] += 1
            elif list(original) != tokens:
                counts['token_disagreement_paragraphs'] += 1
                counts['token_disagreement_positions'] += sum(a != b for a,b in zip(tokens,original))
            counts['positions_checked'] += len(original)
    counts['missing_paragraphs'] = len(expected)
    return dict(counts)


def audit_split(raw, root, split, index, all_fams, model, weights, recs):
    source = root / ('first' if split == 3 else 'reserved')
    saved = json.loads((source / 'summary.json').read_text())
    trial_rows = rows(source / 'trials.csv')
    failures, groups, gates, used = Counter(), defaultdict(list), {}, defaultdict(set)
    arm_rows = defaultdict(list)
    punctuation = Counter()
    for row in trial_rows:
        arm, L, panel = row['arm'], row['lang'], row['panel']
        gap = 24 if arm == 'gap' else 0
        sides = [resolve(row[field], recs) for field in ('first', 'second')]
        check(arm in ('next', 'gap', 'recall'), 'unknown arm', failures)
        check(L in ('ar', 'fa'), 'unknown language', failures)
        for r, p, a, b, j, k in sides:
            check(r.split == split and index[r.pin][1] == split, 'incorrect split', failures)
            check(all_fams[r.fam] == {split}, 'family shared across split', failures)
            check(r.fam not in used[arm], 'family repeated within arm', failures)
            used[arm].add(r.fam)
            check(r.panel == panel, 'panel mismatch', failures)
            check(b - a >= 48 and j - a >= 12 and b - k >= 12 and k-j == gap,
                  'invalid cut or gap', failures)
            raw_ends = index[r.pin][2]
            raw_spans = [(a0, b0) for a0, b0 in zip([0]+raw_ends, raw_ends) if b0>a0]
            check((a,b) == raw_spans[p],
                  'paragraph length disagreement', failures)
            punctuation[str(r.marks is not None)] += 1
        f = [features(model, side) for side in sides]
        its = [spec.make(model, side[0], side[1], side[4], gap, arm != 'recall') for side in sides]
        check(all(it is not None for it in its), 'frozen item ineligible', failures)
        if all(it is not None for it in its):
            x, y = its
            check(x.key == y.key and x.L == L and x.key[2] == row['genre']
                  and ''.join(map(str, x.key[9:11])) == row['marks'], 'match key disagreement', failures)
        check(len(model.stems(f[0][2]) & model.stems(f[1][2])) >= 2,
              'topic criterion mismatch', failures)
        check(not (fourwords(f[0][2]) & fourwords(f[1][2])), 'copied fourword run', failures)
        score_grid = {}
        wide_grid = {}
        seen_grid = {}
        for i, left in enumerate(f):
            for j, right in enumerate(f):
                check(left[3] != right[4], 'identical boundary tokens', failures)
                check(not (model.stems(left[0]) & model.stems(right[1])
                           or set(zip(left[0], left[0][1:])) & set(zip(right[1], right[1][1:]))),
                      'stem or run crosses join', failures)
                seen_grid[i, j] = model.level(left[3], right[4])
                if arm != 'recall':
                    check(seen_grid[i, j] == 0, 'seen terminal pair', failures)
                r1, _, a1, _, j1, _ = sides[i]
                r2, _, _, b2, _, k2 = sides[j]
                score_grid[i, j] = model.channels(L, model.left(r1.tok, j1, a1),
                                                   model.right(r2.tok, k2, b2))
                ws1 = model.stems(r1.tok[max(a1, j1-40):j1])
                ws2 = model.stems(r2.tok[k2:min(b2, k2+40)])
                wide_grid[i, j] = sum(model.idf[s] for s in sorted(ws1 & ws2))
        def contrast(grid):
            return grid[0, 0] + grid[1, 1] - grid[0, 1] - grid[1, 0]
        channels = [contrast({k: v[i] for k, v in score_grid.items()}) for i in range(4)]
        for name, value in zip(spec.CHANNELS, channels):
            check(round(value, 4) == float(row[name]), 'channel score disagreement', failures)
        total = contrast(seen_grid) if arm == 'recall' else sum(w*d for w,d in zip(weights, channels))
        wide = contrast(wide_grid)
        c = float(row['credit'])
        check(round(total, 4) == float(row['total']), 'total disagreement', failures)
        check(score_credit(total) == c, 'credit disagreement', failures)
        check(round(wide, 4) == float(row['wide']), 'wide disagreement', failures)
        groups[arm, L, panel].append(c)
        if panel in ('BB', 'BH'):
            groups[arm, L, 'MAIN'].append(c)
        arm_rows[arm].append(row)
    for (arm, L, panel), values in groups.items():
        if panel != 'MAIN':
            check(interval(values, spec.Z) == saved['by_panel_description_only'][arm][panel+' '+L],
                  'panel estimate disagreement', failures)
    for L in ('ar', 'fa'):
        next_rows = [r for r in arm_rows['next'] if r['lang'] == L and r['panel'] in ('BB', 'BH')]
        g = {arm: interval(groups[arm, L, 'MAIN'], spec.Z) for arm in ('next', 'gap', 'recall')}
        g['topic_against'] = interval([float(r['credit']) for r in next_rows if float(r['wide']) <= 0], spec.Z_SUB)
        g['no_punctuation'] = interval([float(r['credit']) for r in next_rows if r['marks']=='00'], spec.Z_SUB)
        g['rival_shared_words'] = interval([score_credit(float(r['wide'])) for r in next_rows], spec.Z)
        n, p = groups['next', L, 'MAIN'], groups['gap', L, 'MAIN']
        mn, mp = sum(n)/len(n), sum(p)/len(p)
        def variance(values, avg):
            return max(sum((v-avg)**2 for v in values)/(len(values)-1), 1e-9)/len(values)
        h = spec.Z * math.sqrt(variance(n,mn)+variance(p,mp))
        g['next_minus_gap'] = dict(mean=round(mn-mp,4), low=round(mn-mp-h,4), high=round(mn-mp+h,4))
        check(g == saved['gates'][L], 'gate estimate disagreement', failures)
        gates[L] = g
        # Conservative upper bound for the difference standard error, allowing arbitrary
        # covariance between the two arm means, under their marginal variance estimates.
        gates[L]['next_minus_gap_covariance_bound_low'] = round(mn-mp-spec.Z*(math.sqrt(variance(n,mn))+math.sqrt(variance(p,mp))),4)
    for arm, fams in used.items():
        check(len(fams) == 2 * len(arm_rows[arm]), 'arm total distinct families disagreement', failures)
        check(len(arm_rows[arm]) == saved['exchanges'][arm]['exchanges'], 'arm count disagreement', failures)
    return dict(split=split, failures=dict(failures),
                counts={'|'.join(group):count_scores(data) for group,data in sorted(groups.items())},
                gates=gates, family_count={arm:len(fams) for arm,fams in used.items()},
                cross_arm_family_intersections={f'{a}|{b}':len(used[a]&used[b])
                       for a,b in [('next','gap'),('next','recall'),('gap','recall')]},
                marks_aligned=dict(punctuation), saved_decisions=saved['decision'],
                calibration=saved['calibration'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    raw, out = args.raw.resolve(), args.out.resolve()
    if out.exists() or out == raw or raw in out.parents:
        raise SystemExit('OUT must be fresh and outside RAW')
    root = Path(__file__).resolve().parent
    index, family_splits, meta_fail = metadata(raw)
    recs, vocab, info = spec.load(raw, {0,1,2,3,4})
    lex = spec.Lexicon(list(vocab))
    part = lambda *splits: [r for r in recs if r.split in splits]
    first_model = spec.Model(lex, part(0,1))
    pairs = spec.match(first_model, spec.sample(first_model, part(2), 0, True), True, 'fit')
    weights = spec.fit_weights([spec.contrast(first_model,x,y) for x,y in pairs])
    del first_model, pairs
    model = spec.Model(lex, part(0,1,2))
    lookup = {r.pin:r for r in recs}
    coverage = Counter()
    for rec in recs:
        coverage['aligned' if rec.marks is not None else 'unaligned'] += 1
        if rec.marks:
            coverage['written_punctuation'] += sum(rec.marks)
    report = dict(metadata_failures=dict(meta_fail), all_record_count=len(index),
                  crossing_families=sum(len(v)>1 for v in family_splits.values()),
                  punctuation=dict(coverage), forms_crosscheck=verify_forms(raw,root,lookup,vocab),
                  weights=dict(zip(spec.CHANNELS,weights)),
                  splits=[audit_split(raw,root,split,index,family_splits,model,weights,lookup)
                          for split in (3,4)])
    out.mkdir(parents=True)
    (out/'audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(metadata_failures=report['metadata_failures'],
                          splits=[dict(split=s['split'],failures=s['failures']) for s in report['splits']],
                          punctuation=report['punctuation'])))


if __name__ == '__main__':
    main()
