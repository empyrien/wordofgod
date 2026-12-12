"""Compare frozen next-word predictions and alternatives, without counting overlap twice."""
from paths import Path,HERE,json,sys,corpus,GROUP,Counter
from math import comb

def outcome(rows):
    n=len(rows)
    ok=sum(r['scores'][0] for r in rows)
    rivals=[]
    for col in range(1,5):
        values=[(r['scores'][0],r['scores'][col]) for r in rows if r['scores'][col]!=None]
        wins=sum(a>b for a,b in values)
        losses=sum(a<b for a,b in values)
        m=wins+losses
        tail=sum(comb(m,u) for u in range(wins,m+1))/2**m
        rivals.append([len(values),sum(b for a,b in values),wins,losses,min(1,tail*8)])
    return dict(n=n,hits=ok,controls=rivals,passed=ok>=8 and all(w>l and p<.01 for _,_,w,l,p in rivals))

def compare(f):
    source=json.load(open(HERE/'forecasts.json'))['rows']
    texts={k:w for k,w,ps in corpus(f,False) if k in {r[0] for r in source}}
    results=[]
    for i,(k,z,p,method,n,d,q,proposal,alts) in enumerate(source,1):
        answer=texts[k][z-1]
        scores=[int(x==answer) if x is not None else None for x in [proposal]+alts]
        results.append(dict(row=i,pin=k,target=z,proposal=proposal,method=method,word=answer,scores=scores))
    summary={}
    for method in ('link','reverse'):
        selected=[r for r in results if r['method']==method]
        keys=set();unique=[];groups=set();seen=set()
        for r in selected:
            loc=(r['pin'],r['target'])
            if loc in keys:continue
            keys.add(loc)
            group=GROUP[r['pin']]
            if group in groups or r['proposal'] in seen:continue
            unique.append(r);seen.add(r['proposal']);groups.add(group)
        summary[method]=dict(all=outcome(selected),distinct_positions=len(keys),retained=[x['row'] for x in unique],distinct=outcome(unique))
    return dict(summary=summary,results=results)

if __name__=='__main__':
    d=compare(Path(sys.argv[1]))
    print(d['summary'])
    for row in d['results']:
        if row['scores'][0]:print(row)
    path=HERE/'answers.json'
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    else:assert d==json.loads(path.read_text())
