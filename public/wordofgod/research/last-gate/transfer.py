"""Distant reprises in two separately catalogued pieces. Python 3.9+, NumPy."""
from bisect import bisect_right
from collections import Counter,defaultdict
import csv,json,sys
from pathlib import Path
import numpy as np
from sources import HERE,records,paragraphs,normalize,rank
sys.path.insert(0,str(HERE.parent/'text-families'))
from families import corpus,combine

def groups():
    with (HERE.parent/'text-families'/'components.csv').open() as f:
        return {r['pin']:r['main'] for r in csv.DictReader(f)}

def select(data,grp):
    letters=np.concatenate([d[2] for d in data])
    ends=np.cumsum([0]+[len(d[2]) for d in data])
    ids=np.repeat(np.arange(len(data),dtype=np.uint32),np.diff(ends))
    four=combine(combine(letters,1),2)
    ranks=combine(combine(four,4),1)
    valid=np.flatnonzero((ends[ids[:len(ranks)]+1]-np.arange(len(ranks)))>=9)
    order=valid[np.argsort(ranks[valid],kind='stable')]
    tags=ranks[order]
    loc=np.r_[0,1+np.flatnonzero(tags[1:]!=tags[:-1]),len(tags)]
    double=loc[:-1][np.diff(loc)==2]
    counts=Counter(distinct=len(loc)-1,twice=len(double))
    hits=defaultdict(list)
    for j in double:
        p,q=int(order[j]),int(order[j+1])
        a,b=int(ids[p]),int(ids[q])
        if a==b:continue
        if len(data[a][2])>len(data[b][2]):a,b,p,q=b,a,q,p
        x,y=data[a][0],data[b][0]
        if x[:2]!=y[:2] or grp[x]==grp[y] or len(data[b][2])<4*len(data[a][2]):continue
        u,v=p-int(ends[a]),q-int(ends[b])
        assert np.array_equal(data[a][2][u:u+9],data[b][2][v:v+9])
        hits[a,b].append((u,v))
    pairs=[]
    for (a,b),anchors in sorted(hits.items()):
        short,long=data[a][2],data[b][2]
        counts[data[a][0][:2]+'_one']+=1
        (u,v),*rest=sorted(anchors)
        for i,j in rest:
            if 9<=i-u<=61 and abs(j-v)>=256 and i+15<=len(short) and j+15<=len(long):
                pairs.append([a,b,u,v,i,j])
                break
    counts['selected']=len(pairs)
    return pairs,dict(counts)

def par(s,t):
    n=bisect_right(s,t)
    return n,t-s[n-1]+1

def step(s,t,side,total):
    n,z=par(s,t)
    n=n+side-1
    if not 0<=n<len(s):return -1
    p=s[n]+z-1
    return p if p<(s+[total])[n+1] else -1

def window(w,j,n):
    if j<0 or j+n>len(w):return ()
    return tuple(map(int,w[j:j+n]))

def evaluate(data,pairs):
    rows=[]
    for a,b,u,v,i,j in pairs:
        x,s,w=data[a]
        y,t,z=data[b]
        expected=window(w,i+9,6)
        anchor=window(w,i,9)
        prompt=anchor[-3:]
        first=next(int(k) for k in np.flatnonzero(z==prompt[0]) if window(z,int(k),3)==prompt)
        advance=v+i-u
        tests=[window(z,j+9,6),window(z,advance+9,6),window(w,i-6,6),window(z,first+3,6)]
        controls=[window(z,k,9) for k in (step(t,v,1,len(z)),step(t,v,-1,len(z)),advance)]
        rows.append(dict(short=x,source=y,short_starts=[u+1,i+1],source_starts=[v+1,j+1],
            short_pars=[par(s,k)[0] for k in (u,i)],source_pars=[par(t,k)[0] for k in (v,j)],
            direction='forward' if j>v else 'back',six=[f==expected for f in tests],nine=[f==anchor for f in controls],
            first_three_is_same=first==j+6,forecast=tests[0]))
    docs=defaultdict(set)
    firsts={r['forecast'][0] for r in rows}
    wanted={r['forecast'] for r in rows}
    for k,_,seq in data:
        for m in np.flatnonzero(np.isin(seq,list(firsts))):
            a=window(seq,int(m),6)
            if a in wanted:docs[a].add(k)
    counts=defaultdict(Counter)
    for r in rows:
        r['other_records']=len(docs[r.pop('forecast')]-{r['short'],r['source']})
        tag=r['short'][:2]+'_'+r['direction']
        if [r['short'],r['source']]==['BB00373','BB00003']:tag='calibration'
        c=counts[tag]
        c['trials']+=1
        c['unique_correct']+=int(r['six'][0] and not r['other_records'])
        c['same_position']+=int(r['first_three_is_same'])
        for k,v in zip(['second','continue','repeat','last_three','plus_one','minus_one','straight'],r['six']+r['nine']):
            c[k]+=int(v)
    return dict(totals=counts,rows=rows)

def run(f):
    data=corpus(f)
    pairs,screen=select(data,groups())
    d=evaluate(data,pairs)
    a=paragraphs(next(records(f,'BB00003'))[2])
    d['neighbors']={}
    for k in ('BB00305','BB00539'):
        b=list(map(normalize,paragraphs(next(records(f,k))[2])))
        d['neighbors'][k]={str(n):rank(a,b,n) for n in (3,5)}
    return dict(screen=screen,**d)

if __name__=='__main__':
    assert step([0,6,14],11,-1,15)==5 and step([0,6,14],12,-1,15)==-1
    d=run(Path(sys.argv[1]))
    p=HERE/'transfer.json'
    if '--create' in sys.argv:
        with p.open('x') as stream:stream.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert json.loads(json.dumps(d))==json.loads(p.read_text())
    print(d['screen'],dict(d['totals']))
    for k,v in d['neighbors'].items():
        for i,r in enumerate(v['5'],1):
            print(k,i,r['score'],r['second'],r['matches'][:2])
    for a in ('BB','BH'):
        print(next((r for r in d['rows'] if r['short'].startswith(a) and r['six'][0] and r['short']!='BB00373'),None))
