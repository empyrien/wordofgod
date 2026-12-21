"""Test within-work changes against cue positions from other works of the same length."""
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
import json
import random
import sys

sys.dont_write_bytecode = True
from order import study, train, features, HERE, EPS

BHA = study("baha")
CUES = [x for x in BHA.PRAYER if x != ['يا', 'من']]
MODES = ["end", "interior", "no_k", "no_kn"]
TRIALS = 49_999
SEED = 20261219


def cue(words):
    return next((' '.join(x) for x in CUES if BHA.starts(words, x)), None)


def llr(logp, x):
    return logp[1].get(x, logp[1][None]) - logp[0].get(x, logp[0][None])


def change(vals):
    return [(fsum(vals[i+1:i+4])-fsum(vals[i-3:i]))/3 for i in range(3, len(vals)-3)]


def ranks(values):
    # Use integer twice-midrank within each work for the permutation.
    result = []
    for v in values:
        result.append(2*sum(w < v-EPS for w in values) + sum(abs(v-w)<=EPS for w in values)-1)
    return result


def read(collection, models):
    exclusions = {"Ara": Counter(), "mixed": Counter()}
    seen, rows = set(), defaultdict(list)
    for pin, row, raw in sorted(BHA.inventory.records(collection, "BH"), key=lambda r:r[0]):
        lang = row['Language'].strip()
        if lang not in exclusions or row['Extract'].strip() == 'ext':
            continue
        excl = exclusions[lang]
        plain = BHA.inventory.paragraphs(raw)
        numbered = [(i, BHA.fold(p).split()) for i,p in enumerate(plain,1)]
        numbered = [(i,w) for i,w in numbered if w]
        for _ in range(2):
            if numbered and len(numbered[0][1]) <= 8 and numbered[0][1][0] in BHA.HEAD_WORDS:
                numbered.pop(0)
        key = (lang, tuple(w for _,words in numbered for w in words)[:10])
        if key in seen:
            excl['duplicate opening'] += 1
            continue
        seen.add(key)
        keep = [(i,w) for i,w in numbered if BHA.endings([w])]
        if not keep:
            excl['no eligible paragraphs'] += 1
            continue
        if BHA.kind(numbered[0][1][:20]) == 'P':
            excl['opening prayer'] += 1
            continue
        i = next((k for k,(_,w) in enumerate(keep) if cue(w)), None)
        if i is None:
            excl['no cue'] += 1
            continue
        if i < 3 or i+3 >= len(keep):
            excl['insufficient flanks'] += 1
            continue
        letters = ''.join(w[-1][-1] for n,w in keep)
        interior = ''.join(w[-2][-1] for n,w in keep)
        r = dict(pin=pin, cue=cue(keep[i][1]), paragraph=keep[i][0], index=i, n=len(keep),
                 positions=[n for n,_ in keep], letters=letters, interior=interior, changes={})
        for mode in MODES:
            x = 'interior' if mode == 'interior' else 'end'
            chars = interior if x == 'interior' else letters
            remove = {'no_k':'ك', 'no_kn':'كن'}.get(mode, '')
            vals = [llr(models[x], ch) if ch not in remove else 0.0 for ch in chars]
            r['changes'][mode] = change(vals)
        rows[lang].append(r)
    return rows,exclusions


def summary(rows,mode):
    if not rows:
        return dict(n=0)
    pos, top, tie, valid, score, alt, base = 0,0,0,0,[],[],[]
    for r in rows:
        vals, j = r['changes'][mode], r['index']-3
        pos += vals[j]>EPS
        tie += abs(vals[j])<=EPS
        if len(vals) > 1:
            valid += 1
            rank = ranks(vals)
            score.append(rank[j]/(2*(len(vals)-1)))
            best = max(vals)
            ok = sum(abs(v-best)<=EPS for v in vals) == 1
            top += ok and abs(vals[j]-best)<=EPS
            alt.append(ok/len(vals))
            base.append(vals[j])
    return dict(n=len(rows), positive=pos, zero=tie, with_choice=valid, top=top,
                uniform_top_expectation=fsum(alt), mean_rank=fsum(score)/valid if valid else None,
                mean_change=fsum(base)/valid if valid else None)


def test(rows):
    by_size = defaultdict(list)
    for r in rows:
        by_size[r['n']].append(r)
    batches = [g for n,g in sorted(by_size.items()) if len({r['index'] for r in g}) >= 2]
    matched = [r for g in batches for r in g]
    passed = {r["pin"] for r in matched}
    for r in rows:
        r['matched'] = r['pin'] in passed
    report = {k:{m:summary(v,m) for m in MODES} for k,v in [('all',rows), ('matched',matched)]}
    if len(matched)<20:
        report['stop'] = 'fewer than 20 matched works'
        return report
    design = []
    expected, top, nulls = [], [], [0.0]*TRIALS
    for g in batches:
        idx = [r['index']-3 for r in g]
        den = 2*(g[0]['n']-7)
        observed_positions = Counter(idx)
        lookup = []
        for r in g:
            a = ranks(r['changes']['end'])
            lookup.append(a)
            expected.append(sum(a[i] for i in idx) / (den*len(idx)))
            top.append(0 if a.count(max(a))!=1 else observed_positions[a.index(max(a))]/len(idx))
        design.append((idx,den,lookup))
    obs = report['matched']['end']['mean_rank']
    rng = random.Random(SEED)
    for k in range(TRIALS):
        score = 0
        for idx,den,lookup in design:
            rng.shuffle(idx)
            score += sum(arr[j] for j,arr in zip(idx,lookup))/den
        nulls[k] = score/len(matched)
    ge = sum(v >= obs-EPS for v in nulls)
    report['test'] = dict(groups={str(g[0]['n']):len(g) for g in batches}, rank=obs,
                          exact_null_mean=fsum(expected)/len(expected),expected_unique_top=fsum(top),
                          trials=TRIALS, at_least=ge, p=(ge+1)/(TRIALS+1), seed=SEED,
                          sampled_mean=fsum(nulls)/TRIALS)
    return report


def main(collection):
    five = study("five")
    training = [[features(five,s) for s in d["sections"][:4]]
                for d in five.segment(five.load(collection))]
    models = {m:train(training,m)[1] for m in ("end","interior")}
    rows,removed = read(collection,models)
    out = {l:test(rows[l]) for l in removed}
    prev = 0.0
    for i, item in enumerate(sorted((v['test'] for v in out.values() if 'test' in v),key=lambda t:t["p"])):
        prev = item["holm"] = max(prev,min(1.0,(2-i)*item['p']))
    out["excluded"] = removed
    for name, obj in [("transitions",out), ("locations",rows)]:
        (HERE/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding="utf-8")
    for l in removed:
        print(l,out[l]['matched']['end'],out[l].get('test',{}).get('p'))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
