"""Report coverage, overlap and forward scores without exporting the phrases.
python3 -B echo.py RAW PREP OLDER OUT QURAN
"""
from columns import *
from measure import primary
sys.path.insert(0,str(BASE))
from controls import select
import numpy as np
import math

SEED=78103
REPS=19999
NTEST=66


def cases(raw,prep,older,out,q):
    chains=list(DictReader((out/'column-chains.csv').open()))
    assert 2*len(chains)==NTEST
    ids=defaultdict(list)
    for i,row in enumerate(chains):ids[row['work']].append((i+1,row))
    # INBA 58 p. 125 falls in the BB00096 section in the catalogue.
    assert set(r['work'] for r in chains if r['author']=='MS')=={'58'}
    assert 'BB00096' in ids
    omitted={r['family'] for r in chains}
    forms={};detail={};test=[];coll=[]
    for base,w,ref in all_books(raw,prep,older,q):
        h=base['work']
        if h not in ids:continue
        seen={i:m[0]for i,x in enumerate(w)if (m:=LEX.get(x.replace('ة','ه')))}
        for no,r in ids[h]:
            ps=[int(t)-1 for t in r['positions'].split()]
            assert str(ref(ps[0]))==r['first']
            assert ''.join(seen[j]for j in ps)==r['sequence']
            k=r['reference']
            vals=[];tok=[];banned=set(REF[k]);both=0
            for step,i in enumerate(ps):
                v=i+1
                if v<len(w) and w[v]in ('و','ف'):v+=1
                vals.append(v)
                if v<len(w):tok.append(w[v])
                if int(r['from_row'])>0:
                    row=ROWS[k][ROWS[k].index(int(r['from_row']))+step]
                    alt={s[ROWS[z].index(row)] for z,s in REF.items() if row in ROWS[z]}-{seen[i]}
                    near={seen[j]for j in range(i-2,i+3) if j in seen and j not in ps}
                    both+=int(bool(alt&near))
                    coll.append(dict(path=no,work=h,rank=step+1,row=row,location=ref(i),mark=seen[i],
                                alternate=''.join(sorted(alt&near)),after=seen.get(v,'')))
            cut=lambda j:ref(j) if base['author']=='MS' else ref(j).split('.')[0]
            crosses=sum(y>=len(w) or cut(x)!=cut(y)for x,y in zip(ps,vals))
            overlaps=len(set(ps)&set(vals))
            duplicates=len(vals)-len(set(vals))
            more=sum(seen.get(v,'') in banned for v in vals)
            for strict in (1,0):
                ok=not(crosses or overlaps or duplicates or (strict and more))
                rec=dict(path=no,work=h,reference=k,strict=strict,length=len(ps),distinct=len(set(tok)),
                  other=both,crosses=crosses,overlaps=overlaps,duplicate=duplicates,extra=more,eligible=int(ok))
                test.append(rec)
                if ok:forms[no]=tok
    test.sort(key=lambda r:(r['path'],-r['strict']))
    assert len(test)==NTEST
    write(out/'column-near.csv',sorted(coll,key=lambda x:(x['path'],x['row'])))
    seed=Random(SEED)
    for l,h,f,(p,_,x) in select(raw,False,skip=omitted):
        assert f not in omitted,h
        omitted.add(f)
        detail[h]=dict(work=h,language=l,paragraph=p)
        forms[h]=x[:14]
        forms[h+'_s']=seed.sample(x[:14],14)
    return forms,omitted,test,detail


def fit(raw,omit,examples):
    words={t for ts in examples for t in ts}
    pairs=Counter()
    n=Counter()
    spans={tuple(t[i:i+4])for t in examples for i in range(len(t)-3)}
    for h,f,l,ps in primary(raw):
        for ix,w in ps:
            for i,t in enumerate(w):
                if t not in words:continue
                if f not in omit and i+1<len(w)and w[i+1]in words:pairs[t,w[i+1]]+=1
                if i+4<=len(w)and (b:=tuple(w[i:i+4])) in spans:n[b]+=1
    return pairs,n


def score(words,pairs,ct,rng):
    sz=len(words)
    m=np.array([[math.log(1+pairs[x,y])-math.log(1+pairs[y,x]) for y in words] for x in words])
    obs=sum(m[i,i+1]for i in range(sz-1))
    perms=rng.random((REPS,sz)).argsort(1)
    null=m[perms[:,:-1],perms[:,1:]].sum(1)
    p=float((1+(null>=obs-1e-9).sum())/(REPS+1))
    matches=sum(ct[tuple(words[i:i+4])]>0 for i in range(sz-3))
    return dict(score=round(float(obs),6),p=p,seen4=matches,bonferroni=round(min(1,NTEST*p),8))


def run(a,b,c,out,q):
    forms,omit,test,detail=cases(a,b,c,out,q)
    pairs,ct=fit(a,omit,list(forms.values()))
    rng=np.random.default_rng(SEED)
    results={h:score(x,pairs,ct,rng) for h,x in forms.items()}
    checks=[];n=Counter()
    for h,d in detail.items():
        for k,z in [('natural',h),('shuffled',h+'_s')]:
            checks.append(dict(**d,kind=k,**results[z]))
            n[k,d['language'],results[z]['bonferroni']<=.05]+=1
    for r in test:
        if r['eligible']:r.update(results[r['path']])
    passed=0;old=0
    for i,r in enumerate(sorted((r for r in test if r['eligible']),key=lambda r:r['p'])):
        old=max(old,min(1,(NTEST-i)*r['p']))
        r['holm']=round(old,8)
        passed+=int(old<=.05)
    print(Counter((r['strict'],r['eligible']) for r in test),passed)
    print(n)
    write(out/'column-echo.csv',test)
    write(out/'column-controls.csv',checks)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
