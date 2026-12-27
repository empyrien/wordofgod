"""Retain complete passages between echoes of a chapter's epigraph.
python3 -B between_echoes.py RAW INBA3_TXT OUT PRIVATE
"""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import chain,pairwise
from math import sqrt,fsum
from pathlib import Path
import json, random, sys

from breaks import clean, write, data, digest
from ordered_words import make_scorer
import piece_order as model

RESEARCH=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(RESEARCH/'forty-two-verses'))
import qa_parse

def clean_list(words):
    return [z for t in words if (z:=clean(t))]

BISM=clean_list('بسم الله الرحمن الرحيم'.split())


def datasets(raw,txt):
    assert sha256((raw/'forms.tsv').read_bytes()).hexdigest()=='b6629eee412452b48af66984b2614ed89eeb96bb9cf98182b3f5d6499ba1e4d0'
    assert sha256(txt.read_bytes()).hexdigest()=='7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189'
    pi=[];sun={}
    with (raw/'forms.tsv').open() as src:
        for row in src:
            if row[:7] not in ('BB00002','BH00271'):continue
            h,p,*w=row.rstrip('\n').split('\t')
            if h=='BB00002':
                if clean_list(w)==BISM:pi.append([])
                if pi:pi[-1].append((int(p),w))
            else:sun[int(p)]=w
    assert len(pi)==111 and len(sun)>=31
    for j,paras in enumerate(pi,1):
        if j==1:continue
        # A heading before the following invocation belongs to the next chapter.
        if j<111:
            assert 'سور' in clean(''.join(paras[-1][1]))
            paras=paras[:-1]
        yield 'inventory',j,clean_list(paras[1][1]),clean_list(chain.from_iterable(w for _,w in paras[2:]))

    qa_parse.SRC=txt
    for ch in qa_parse.load():
        j=ch['n']
        if j==1:continue
        ss=[s['text'] for s in qa_parse.segments(ch)[0] if s['text']]
        if j==111:
            assert ss[-1].startswith('كتاب أحسن القصص PAGE 6')
            ss.pop()
        count=3 if j==81 else 2
        before=clean_list(' '.join(ss[:count]).split())
        assert before[:4]==BISM, (j,before[:4])
        yield 'INBA3',j,before[4:],clean_list(' '.join(ss[count:]).split())

    for j,stop in enumerate([3,3,3,4,4,4,13,4,5,3],2):
        w=sun[j+19]
        body=w[stop:]+(sun[27][:9] if j==7 else [])
        yield 'sun',j,clean_list(w[9 if j==8 else 0:stop]),clean_list(body)


def stretches(head,w):
    freq=Counter(w)
    anchors={t for t in head if len(t)>=3 and 1<=freq[t]<=5}
    groups=[]
    for i,t in enumerate(w):
        if t not in anchors:continue
        if not groups or i-groups[-1][-1]>15:groups.append([])
        groups[-1].append(i)
    def quality(ix):
        return len({w[i] for i in ix})
    def verbatim(ix):
        return len(head)>=4 and any(w[j:j+len(head)]==head for j in range(ix[0],ix[-1]+2-len(head)))
    eligible=[ix for ix in groups if quality(ix)>=4 and not verbatim(ix)]
    best=max(eligible,key=quality,default=[])
    return len(anchors),max(map(quality,groups),default=0),len(eligible),best


def pieces(ix):
    return [(i+1,j) for i,j in pairwise(ix) if i+1<j]


def extract(sets,out,private):
    c=defaultdict(list);rows=[];matches=[]
    for tag,n,head,w in sets:
        forms,largest,eligible,ix=stretches(head,w)
        slices=pieces(ix)
        a=' '.join(w[i] for i in ix)
        z=[' '.join(w[i:j]) for i,j in slices]
        rows.append(dict(witness=tag,chapter=n,head=len(head),body=len(w),anchor_forms=forms,
            max_distinct=largest,qualifying_stretches=eligible,positions=' '.join(str(i+1) for i in ix),
            distinct=len(set(a.split())),anchors=len(ix),pieces=len(slices),kept=sum(j-i for i,j in slices),
            joins=max(len(slices)-1,0),sequence_sha256=digest(a+'/'+'|'.join(z)) if a else ''))
        if ix:
            matches.append((tag,n,a,z))
        if len(slices)>=2:c[tag].append((n,w,slices))
    write(out/'echo-stretches.csv',rows)
    (private/'echo-pieces.json').write_text(json.dumps(matches,ensure_ascii=False,indent=1))
    panel=[]
    for tag in ('inventory','INBA3','sun'):
        r=[q for q in rows if q['witness']==tag]
        assert len(r)==(10 if tag=='sun' else 110)
        panel.append(dict(witness=tag,chapters=len(r),four_forms=sum(q['anchor_forms']>=4 for q in r),
            four_in_stretch=sum(q['max_distinct']>=4 for q in r),qualify=sum(q['anchors']>0 for q in r),
            tested=len(c[tag]),joins=sum(q['joins'] for q in r),words=sum(q['kept'] for q in r if q['joins']),
            long=sum(q['pieces']>=6 and q['kept']>=12 for q in r)))
    write(out/'echo-groups.csv',panel)
    print(panel,flush=True)
    return c


def edges(gaps,score):
    # The integer pair score used by piece_order.study, cached across dummy cuts.
    s=[''.join(w) for w in gaps]
    return [[0 if i==j else round(model.UNIT*(score(a+b)-score(a)-score(b)))
             for j,y in enumerate(s) for b in [y[:model.HALF]]]
            for i,x in enumerate(s) for a in [x[-model.HALF:]]]


def measure(m):
    n=len(m)
    t=sum(map(sum,m))
    squares=sum(x*x for row in m for x in row)
    clash=sum(sum(r)**2 for r in m)+sum(sum(r)**2 for r in zip(*m))
    back=sum(x*m[j][i] for i,row in enumerate(m) for j,x in enumerate(row))
    # Integer numerator of the population variance with denominator n²(n-1).
    var=n*(n-1)*squares+n*(t*t-clash+squares-back)-(n-1)*t*t
    assert var>=0
    return sum(m[i][i+1] for i in range(n-1))-t/n,var/(n*n*(n-1))


def zscore(entries):
    s,v=map(fsum,zip(*entries))
    return s/sqrt(v) if v else 0.


def shuffle_tail(tables,n,rng):
    obs=zscore([measure(m) for m in tables])
    # Each permutation has the same expectation and variance. Compare integer totals.
    actual=sum(sum(m[i][i+1] for i in range(len(m)-1)) for m in tables)
    orders=[list(range(len(m))) for m in tables]
    count=0
    for _ in range(n):
        y=0
        for m,order in zip(tables,orders):
            rng.shuffle(order)
            y+=sum(m[i][j] for i,j in pairwise(order))
        count+=y>=actual
    return obs,(1+count)/(1+n)


def evaluate(tag,samples,score):
    rng=random.Random(int(digest('echoes fixed 1 '+tag),16))
    obs=[];control=[];nulls=[]
    for j,w,p in samples:
        q=[w[a:b] for a,b in p]
        m=edges(q,score)
        v=model.study(q,score)
        mean,var=measure(m)
        assert abs(mean/model.UNIT-v['observed']+v['expected'])<1e-7
        assert abs(var/(model.UNIT**2)-v['variance'])<1e-7
        obs.append(m)
        span=sum(b-a for a,b in p)
        k=rng.randrange(len(w)-span+1)
        plant=[]
        for a,b in p:
            plant.append(w[k:k+b-a])
            k+=b-a
        control.append(edges(plant,score))
        # Preserve any leading/trailing consecutive anchors, not only the first gap.
        # Real origin ranges are recomputed with the actual anchors by plan_origin.
        origins=plan_origin[tag,j]
        assert 0 in origins and len(origins)>1
        def draw(shift):
            return measure(edges([w[a+shift:b+shift]for a,b in p],score))
        outcomes={s:draw(s) for s in sorted(set(origins)-{0})}
        nulls.append([outcomes[rng.choice(tuple(outcomes))] for _ in range(999)])
    z,tail=shuffle_tail(obs,9999,rng)
    pz,ptail=shuffle_tail(control,9999,rng)
    other=[zscore(t) for t in zip(*nulls)]
    return dict(witness=tag,joins=sum(len(m)-1 for m in obs),z=round(z,6),shuffle=tail,
                ordinary=(1+sum(t>=z for t in other))/1000,plant_z=round(pz,6),plant_p=ptail)


def tests():
    a='اول ثاني ثالث رابع'.split()
    w='اول بين ثالث بعد ثاني حول رابع'.split()
    assert stretches(a,w)==(4,4,1,[0,2,4,6])
    assert stretches(a,a)[-1]==[]
    assert stretches(a,w[:4]+['x']*15+w[4:])[-1]==[]
    assert pieces([0,1,4,6,7])==[(2,4),(5,6)]


def run(raw,txt,out,private):
    tests()
    sets=list(datasets(raw,txt))
    c=extract(sets,out,private)
    if not any(c.values()):return
    for tag,n,head,w in sets:
        ix=stretches(head,w)[-1]
        if ix:plan_origin[tag,n]=range(-ix[0],len(w)-ix[-1])
    model.StudyTest('test_moments_against_enumeration').test_moments_against_enumeration()
    train,_=data(raw)
    score=lru_cache(300000)(make_scorer(train['ar']))
    checks=[]
    for t,samples in c.items():
        if samples:
            d=evaluate(t,samples,score)
            print(d,flush=True)
            checks.append(d)
    write(out/'echo-junctions.csv',checks)


plan_origin={}
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
