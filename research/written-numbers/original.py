"""Run either frozen design with cardinals recognized from the display forms.

python3 -B original.py RAW OUT  # new OUT, two subdirectories
"""
from pathlib import Path
from collections import Counter
import json
import sys
import study
import pilot


def run(mod, raw, dest):
    # Interpose only on loading the numeral-bearing index. Every position now
    # has its own (original token ID, normalized written form) key if needed.
    read_ids, read_recs = mod.load_index, mod.load_records_tsv
    index = read_ids(raw)
    saved = dict(index)
    next_id = max(index) + 1
    lookup = {}
    spellings = {}
    changes = Counter()

    def classify(w):
        if mod is study:
            return mod.card_value(w)[0]
        return mod.classify(w)[1]

    def reindex(root,*args):
        nonlocal next_id
        recs = read_recs(root,*args)
        cursor,prev = Counter(),Counter()
        with (root/'forms.tsv').open(encoding='utf-8') as inp:
            for line in inp:
                cells = line.rstrip('\n').split('\t')
                key = cells[0]
                if key not in recs or len(cells)<3:
                    continue
                par = int(cells[1])
                assert par>prev[key],(key,par,prev[key])
                prev[key] = par
                tokens = recs[key]['ids']
                i = cursor[key]
                for token in cells[2:]:
                    if not token:
                        continue
                    old = tokens[i]
                    ab,entry = saved[old]
                    if token not in spellings:
                        spellings[token] = mod.norm(token)
                    written = spellings[token]
                    if written != entry:
                        pair = (old,written)
                        if pair not in lookup:
                            lookup[pair] = next_id
                            index[next_id] = (ab,written)
                            next_id += 1
                        tokens[i] = lookup[pair]
                    before,after = classify(entry),classify(written)
                    changes['compared'] += 1
                    if before is not None:
                        changes['before'] += 1
                    if after is not None:
                        changes['after'] += 1
                    if before!=after:
                        changes['added' if before is None else 'lost' if after is None else 'different'] += 1
                    i+=1
                cursor[key] = i
        assert all(cursor[k]==r['total'] for k,r in recs.items())
        changes['works'] = len(recs)
        assert changes['before']+changes['added']-changes['lost']==changes['after']
        return recs

    mod.load_records_tsv = reindex
    mod.load_index = lambda root:index
    argv = sys.argv
    try:
        sys.argv = [mod.__name__,str(raw),str(dest)]
        result = mod.main()
        assert result in (0,None),result
    finally:
        sys.argv = argv
        mod.load_records_tsv = read_recs
        mod.load_index = read_ids
    with (dest/'delta.json').open('x') as out:
        json.dump(changes,out,sort_keys=True,indent=2)
        out.write('\n')
    print(mod.__name__,dict(changes))


if __name__=='__main__':
    root,output = map(Path,sys.argv[1:])
    output.mkdir()
    for design in (study,pilot):
        run(design,root,output/design.__name__)
