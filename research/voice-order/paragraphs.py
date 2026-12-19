"""Separate all-word style and paragraph-edge information. Python stdlib only."""
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
from random import Random
from statistics import mean
import json
import sys

sys.dont_write_bytecode=True
import audit
import order

TRIALS=4999
SEED=173911


def section(module,s):
    end=dict(module.endings(s['paras']))
    words,indices=[],[]
    for i,p in s['paras']:
        words.extend(module.fold(p).split())
        if i in end:
            indices.append(len(words)-1)
            assert words[-1]==end[i]
    return words,indices


def load(folder):
    five,names=map(order.study,('five','names'))
    tr={i:[section(five,s) for s in day['sections'][:4]]
        for i,day in enumerate(five.segment(five.load(folder)),1)}
    te={g['marker']:[section(names,s) for s in g['sections']]
        for g in names.segment(names.load(folder)) if g['eligible']}
    te={i:b for i,b in te.items() if all(ii for w,ii in b)}
    assert len(tr)==12 and len(te)==112
    return tr,te


def suffix(word):
    if word.endswith(('ون','ين')):
        return 'ون/ين'
    return word[-1] if word.endswith(('ك','ه')) else 'other'


def project(data,mode,rng=None):
    out={}
    for marker,sections in data.items():
        vals=[]
        for words,indices in sections:
            if mode=='rotate':
                step=rng.randrange(len(words))
                xs=[words[(i+step)%len(words)] for i in indices]
            elif mode=='all':
                xs=words
            elif mode=='sixty':
                xs=words[:60]
            else:
                xs=[words[i] for i in indices]
            if mode=='suffix':
                vals.append([suffix(w) for w in xs])
            elif mode=='silence':
                vals.append([w[-1] if suffix(w)=='other' else '' for w in xs])
            else:
                vals.append([w[-1] for w in xs])
        out[marker]=vals
    return out


def details(stream):
    return [Counter(x for s in stream.values() for x in s[j]) for j in range(4)]


def matrix(block,probs):
    return [[fsum(row.get(x,row[None]) if x else 0 for x in xs)/len(xs)
             for row in probs] for xs in block]


def pair(delta):
    return 1 if delta>order.EPS else -1 if delta<-order.EPS else 0


def decisions(values,slots):
    a,b=slots
    return pair((values[a][a]-values[a][b])-(values[b][a]-values[b][b]))


def full(values):
    r0,r1,r2,r3=values
    x=sorted((r0[a]+r1[b]+r2[c]+r3[d],(a,b,c,d)==(0,1,2,3))
             for a,b,c,d in order.ALL)
    if x[-1][0]-x[-2][0]<=order.EPS:
        return 0
    return 1 if x[-1][1] else -1


def use(mode,job,block,marker,allowed):
    n={'full':range(4),'last':(2,3),'first':(0,1)}[job]
    return marker in allowed[job] and (mode!='sixty' or min(len(block[k]) for k in n)>=60)


def signs(block):
    a,b=[(xs.count('ن')-xs.count('ك'))/len(xs) for xs in block[:2]]
    return pair(a-b)


def head3(block,probs):
    a,b=[fsum((probs[0].get(x,probs[0][None])-probs[1].get(x,probs[1][None])) if x else 0
                 for x in xs[:3]) for xs in block[:2]]
    return pair(a-b)


def compare(tr,te,allowed,mode):
    train=project(tr,'end' if mode=='silence' else mode)
    test=project(te,mode)
    probs=audit.log_probs(details(train))
    out=defaultdict(dict)
    for marker,b in test.items():
        mat=matrix(b,probs)
        if use(mode,'first',b,marker,allowed):
            out['first'][marker]=decisions(mat,(0,1))
            if mode not in ('suffix','silence'):
                out['signs'][marker]=signs(b)
            if mode in ('end','suffix','silence'):
                out['head3'][marker]=head3(b,probs)
        if use(mode,'last',b,marker,allowed):
            out['last'][marker]=decisions(mat,(2,3))
        if use(mode,'full',b,marker,allowed):
            out['full'][marker]=full(mat)
    summary={k:dict(hits=list(r.values()).count(1),n=len(r),ties=list(r.values()).count(0),rows=r)
             for k,r in out.items()}
    remaining=[sum(bool(x) for b in test.values() for x in b[j]) for j in range(4)]
    return dict(comparisons=summary,counts=details(train),nonzero_positions=remaining)


def rotate(tr,te,allowed,rng):
    training=project(tr,'rotate',rng)
    test=project(te,'rotate',rng)
    probs=audit.log_probs(details(training))
    hits=dict(full=0,last=0,head3=0)
    for marker,b in test.items():
        if marker in allowed['first']:
            hits['head3']+=head3(b,probs)==1
        if marker in allowed['full']:
            mat=matrix(b,probs)
            hits['last']+=decisions(mat,(2,3))==1
            hits['full']+=full(mat)==1
    return hits


def contributions(te,allowed,probs):
    out=[]
    by_letter=defaultdict(list)
    for marker,b in project(te,'end').items():
        if marker not in allowed['last']:
            continue
        scores=matrix(b,probs)
        c=defaultdict(float)
        for sign,xs in zip([1,-1],b[2:]):
            for x in xs:
                c[x]+=sign*(audit.value(probs[2],x)-audit.value(probs[3],x))/len(xs)
        score=scores[2][2]-scores[2][3]-scores[3][2]+scores[3][3]
        assert abs(sum(c.values())-score)<1e-9
        for k,v in c.items():
            by_letter[k].append(v)
        out.append(dict(marker=marker,score=score,components=c))
    return dict(total={k:sum(v) for k,v in sorted(by_letter.items(),key=lambda p:-sum(p[1]))},
                rows=out)


def common(data):
    return [Counter(b[j][0][k] for b in data.values() for k in b[j][1]).most_common(10) for j in range(4)]


def main(folder):
    tr,te=load(folder)
    allowed={'first':{m for m,b in te.items() if min(len(ii) for w,ii in b[:2])>=3},
             'full':{m for m,b in te.items() if min(len(ii) for w,ii in b)>=3}}
    allowed['last']=allowed['full']
    assert (len(allowed['first']),len(allowed['full']))==(109,56)
    comparisons={m:compare(tr,te,allowed,m) for m in ('end','all','sixty','suffix','silence')}
    # Show the end baseline on exactly the gates retained for the sixty-word screen.
    matched={}
    for job,c in comparisons['sixty']['comparisons'].items():
        a=comparisons['end']['comparisons'][job]['rows']
        matched[job]=dict(n=c['n'],hits=sum(a[k]==1 for k in c['rows']),ties=sum(a[k]==0 for k in c['rows']))
    primary=comparisons['end']['comparisons']
    observed={k:primary[k]['hits'] for k in ('full','last','head3')}
    assert list(observed.values())==[36,42,106]
    for m,r in comparisons.items():
        print(m,*(f"{k} {c['hits']}/{c['n']} ({c['ties']})" for k,c in r['comparisons'].items()),flush=True)
    print('matched',matched,flush=True)
    rng=Random(SEED)
    hist={k:Counter() for k in observed}
    for _ in range(TRIALS):
        for k,v in rotate(tr,te,allowed,rng).items():
            hist[k][v]+=1
    results={}
    for k,v in hist.items():
        tail=sum(n for x,n in v.items() if x>=observed[k])
        results[k]=dict(obs=observed[k],avg=mean(v.elements()),max=max(v),ge=tail,
                        p=(tail+1)/(TRIALS+1),histogram=dict(sorted(v.items())))
    prev=0
    for i,r in enumerate(sorted(results.values(),key=lambda x:x['p'])):
        prev=r['holm']=min(1,max(prev,r['p']*(3-i)))
        print({k:v for k,v in r.items() if k!='histogram'})
    parts=contributions(te,allowed,audit.log_probs(comparisons['end']['counts']))
    print('3 vs 4',list(parts['total'].items())[:6])
    out=dict(comparisons=comparisons,matched_end=matched,rotations=results,trials=TRIALS,seed=SEED,
             contributions=parts,frequent=dict(training=common(tr),target=common(te)))
    (order.HERE/'paragraphs.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
