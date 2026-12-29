"""Count paired outcomes, including disagreements, without promoting new votes."""
from collections import Counter,defaultdict
from review import load,read,h,HERE
from pathlib import Path
import sys,json,csv


def tally():
    raw=defaultdict(dict)
    model=Counter()
    for k,t,d,num,author,v,start,note in csv.reader((HERE/'judgments.psv').open(),delimiter='|'):
        assert t not in raw[k] and v in ('Y','U','N') and note.strip()
        assert t in ('1','2') and (int(start)==0 if v=='N' else 1<=int(start)<=5)
        if t=='1':assert num==k
        raw[k][t]=(v,start)
        model[t+'-'+author]+=1
    assert len(raw)==10510 and all(set(v)=={'1','2'} for v in raw.values())
    v={k:' '.join(v[i][0] for i in '12').replace(' ','') for k,v in raw.items()}
    extra=load(HERE/'resolve.csv')
    check=set(k for k,w in v.items() if w!='NN')
    check.update(sorted((k for k,w in v.items() if w=='NN'),key=lambda k:h('negative/'+k))[:48])
    assert check=={r['card'] for r in extra} and len(check)==len(extra)
    third={}
    for d in sorted({r['deck'] for r in extra}):
        rs=[r for r in extra if r['deck']==d]
        for r,x in zip(rs,read(HERE/'third'/(d+'.psv'),[r['local'] for r in rs])):
            third[r['card']]=x[1]
    a=defaultdict(Counter)
    checks=defaultdict(Counter)
    selected=[]
    distinct=set()
    for r in load(HERE/'lookup.csv'):
        k=r['card']
        key=r['path']+'/'+r['arm']
        t=v[k]
        assert k not in distinct
        distinct.add(k)
        a[key][t]+=1
        if k in third:
            checks[key][t+'+'+third[k]]+=1
            selected.append([k,r['route'],r['path'],r['arm'],t,third[k]])
    assert len(distinct)==10510
    return dict(coverage=dict(model),paired={k:dict(v) for k,v in a.items()},
                follow={k:dict(v) for k,v in checks.items()}),selected


def run(out):
    out.mkdir()
    counts,subset=tally()
    (out/'counts.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')
    with (out/'review.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['card','route','path','arm','original_votes','third'])
        w.writerows(subset)
    print(counts['coverage'])
    print(Counter(r[-1] for r in subset if r[3] in ['order','rival']))


if __name__=='__main__':
    run(Path(sys.argv[1]))
