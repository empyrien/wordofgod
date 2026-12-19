"""Diagnostic conditional on the observed fourth- and first-position words."""
import sys
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
from statistics import mean
sys.dont_write_bytecode=True
from read import HERE,consecutives,reference,json


def main(folder):
    gates=[g for g in json.loads((HERE/'ledger.json').read_text(encoding='utf-8')) if 'stop' not in g]
    attested,_=reference(folder)
    groups=defaultdict(list)
    def words(g):
        return [w['word'] for w in g['picks']]
    rows=[]
    for a,b in consecutives(gates):
        x,y=words(a),words(b)
        groups[a['vahid']].append((x[-1],y[0]))
        rows.append(dict(left=a['marker'],right=b['marker'],pair=[x[-1],y[0]],
                         hit=(x[-1],y[0]) in attested,reverse_words=(y[0],x[-1]) in attested,
                         reverse_gates=(y[-1],x[0]) in attested))
    rng=Random(491711)
    def draw(pool):
        first=[y for x,y in pool]
        rng.shuffle(first)
        return sum((x,y) in attested for (x,_),y in zip(pool,first))
    seq=[row for block in groups.values() for row in block]
    obs=sum(r['hit'] for r in rows)
    grouped,global_ = [],[]
    for _ in range(49999):
        grouped.append(sum(draw(pool) for pool in groups.values()))
        global_.append(draw(seq))
    def stats(d):
        return dict(mean=mean(d),p=(1+sum(v>=obs for v in d))/(1+len(d)),hist=dict(sorted(Counter(d).items())))
    out=dict(observed=obs, reverse_words=sum(r['reverse_words'] for r in rows),
             reverse_gates=sum(r['reverse_gates'] for r in rows),groups={k:len(v) for k,v in groups.items()},
             within=stats(grouped),unrestricted=stats(global_),pairs=rows)
    (HERE/'joins.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print({k:v for k,v in out.items() if k!='pairs'})


if __name__=='__main__':
    main(Path(sys.argv[1]))
