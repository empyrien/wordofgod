"""Marks alone give upper bounds. Read the actual glosses separately."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,sys,json
from continuation import exact_mcnemar, wilcoxon_signed_rank
HERE=Path(__file__).resolve().parent

def read(p):
    return list(csv.DictReader(p.open()))

def collect(base):
    pilot=base==HERE
    tags={((r['item'],r['slot']) if pilot else r['card_id']):(int(r['item']),r['kind']) for r in read(base/'arms.csv')}
    cases=defaultdict(dict)
    for stage in ('first','later'):
        root=base/stage
        for r in read(root/'ids.csv'):
            d=r['deck']
            t=tags[(r['item'],r['slot']) if pilot else r['card_id']]
            f=[s.strip() for s in (root/(d+'.psv')).read_text().splitlines()[int(r['id'])-1].split('|')]
            assert f[0]==r['id'] and len(f)==5 and f[1] in ('Y','N','U')
            assert (stage,d[-1]) not in cases[t]
            cases[t][stage,d[-1]]=f
    assert len(cases)==(48 if pilot else 72)
    result={}
    for (item,arm),v in cases.items():
        assert len(v)==4
        def marks(stage):return ''.join(v[stage,r][1] for r in 'ab')
        opening,later=marks('first'),marks('later')
        def add():return min(int(v['later',r][2]) for r in 'ab')
        if not pilot and later=='YY':assert add()==6
        if opening=='YY':assert all(int(v['first',r][2]) in range(1,6) for r in 'ab')
        length=add() if opening=='YY' and not pilot else 0
        result[item,arm]=(opening,later,length)
    return result,cases

def summary(data,skip=()):
    keys=sorted(set(t[0] for t in data)-set(skip))
    arms=sorted(set(t[1] for t in data))
    counts={}
    def scores(i,k):
        a,b,n=data[i,k]
        return [int(a=='YY'),int(b=='YY'),int(a==b=='YY'),n]
    for arm in arms:
        counts[arm]=dict(zip(('open','later','both','added'),map(sum,zip(*(scores(i,arm) for i in keys)))))
    paired={}
    for a,b in ('OR','OP'):
        for x,name in [(0,'opening'),(2,'both')]:
            diffs=[scores(i,a)[x]-scores(i,b)[x] for i in keys]
            w,l=diffs.count(1),diffs.count(-1)
            paired[a+b+'_'+name]=[w,l,exact_mcnemar(w,l)]
    signed=wilcoxon_signed_rank([scores(i,'O')[3]-scores(i,'R')[3] for i in keys])
    return dict(pairs=len(keys),upper_bounds=counts,paired=paired,signed_rank=signed)

def run(out):
    out.mkdir()
    all_counts={}
    with (out/'votes.csv').open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('panel item kind first later added'.split())
        for panel,base in [('pilot',HERE),('primary',HERE/'batch')]:
            data,cases=collect(base)
            all_counts[panel]=summary(data)
            if panel=='primary':all_counts['restricted']=summary(data,[14,15,23])
            for (i,k),(a,b,n) in sorted(data.items()):
                w.writerow([panel,i,k,a,b,n if panel=='primary' else ''])
    for k,x in all_counts.items():print(k,x['pairs'],x['upper_bounds'])
    (out/'counts.json').write_text(json.dumps(all_counts,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    run(Path(sys.argv[1]))
