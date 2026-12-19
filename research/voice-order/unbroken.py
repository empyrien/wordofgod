"""Two new tests on known texts, with full diagnostics in unbroken-plan.md."""
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
from statistics import median
import json
import sys

sys.dont_write_bytecode=True
import audit
import order
import paragraphs as pg
import verify


def model(rows):
    return audit.log_probs(pg.details({m:[[w[-1] for w in sec] for sec in b]
                                      for m,b in rows.items()}))


def score(block,probs,mode):
    def one(word,k):
        if (mode=='three' and word[-1] not in 'هنك') or (mode=='mute' and word[-1] in 'هنك'):
            return 0
        return audit.value(probs[k],word[-1])
    return [[fsum(one(w,k) for w in s)/len(s) for k in range(4)] for s in block]


def simple(block,mode):
    def one(w):
        if mode=='net':
            return (w[-1]=='ه')-(w[-1] in 'نك')
        return (w[-1]==mode)*(1 if mode=='ه' else -1)
    a,b=[fsum(map(one,s))/len(s) for s in block[2:]]
    return a-b


def ngrams(words,size=5):
    return zip(*(words[i:] for i in range(size)))


def sets(data):
    return {g for b in data.values() for s in b for g in ngrams(s)}


def without(words,shared):
    bad=set()
    for i,span in enumerate(ngrams(words)):
        if span in shared:
            bad.update(range(i,i+5))
    return [w for i,w in enumerate(words) if i not in bad]


def transformed(data,fn):
    return {m:[fn(words) for words in b] for m,b in data.items()}


def costs(tr,te):
    all_probs=model(tr)
    words=Counter(w for b in tr.values() for s in b for w in s)
    common=sorted(words,key=lambda w:(-words[w],w))[:100]
    kill=set(common)
    shared=sets(tr)&sets(te)
    results={}
    for variant in ('all','trim','three','mute','ه','ن','ك','net','rare','phrases'):
        training,target,probs=tr,te,all_probs
        if variant in ['trim','rare','phrases']:
            fn={'trim':lambda w:w[30:-30], 'rare':lambda w:[x for x in w if x not in kill],
                'phrases':lambda w:without(w,shared)}[variant]
            training,target=transformed(tr,fn),transformed(te,fn)
            if variant=='trim':
                for b in training.values():
                    if not b[2] or not b[3]:
                        b[2]=b[3]=[]
            probs=model(training)
        measures={}
        for m,s in target.items():
            if not s[2] or not s[3]:
                continue
            if variant in ('ه','ن','ك','net'):
                d=simple(s,variant)
            else:
                v=score(s if all(s) else [s[2],s[3],*s[2:]],probs,variant)
                d=v[2][2]-v[2][3]-v[3][2]+v[3][3]
            measures[m]=d
        results[variant]=dict(margins=measures,
                              retained=[sum(len(b[i]) for b in target.values()) for i in range(4)])
    return results,common,len(shared)


def signals(te,probs,markers):
    letters=Counter()
    words=Counter()
    formula={}
    for m,b in te.items():
        if m not in markers:
            continue
        for sign,sec in zip((1,-1),b[2:]):
            for w in sec:
                v=sign*(audit.value(probs[2],w[-1])-audit.value(probs[3],w[-1]))/len(sec)
                letters[w[-1]]+=v
                words[w]+=v
    for j in [2,3]:
        for pos in ('start','end'):
            c=Counter(' '.join(b[j][:4] if pos=='start' else b[j][-4:])
                      for m,b in te.items() if m in markers)
            formula[str(j+1)+'_'+pos]=[t for t in c.most_common(4) if t[1]>1]
    return dict(letters=letters.most_common(),words=words.most_common(18),
                opposite=words.most_common()[:-11:-1],formula=formula)


def classify(te,markers,probs,groups):
    votes=defaultdict(Counter)
    rows={}
    for m in markers:
        a=score(te[m],probs,'all')
        choice=order.solve(a,order.ALL)['best']
        first,last=pg.decisions(a,(0,1)),pg.decisions(a,(2,3))
        rows[m]=dict(all_orders=choice,first=first,last=last)
        votes[groups[m]][{1:'1234',-1:'1243',0:'tie'}[last]]+=1
    num,ge,total=verify.probability(votes,['1234','1243'])
    assert num==sum(r['last']==1 for r in rows.values())
    return dict(n=len(markers),full=sum(r['all_orders']==['1234'] for r in rows.values()),
                first=sum(r['first']==1 for r in rows.values()),last=num,ge=ge,den=total,p=ge/total,
                groups={k:v for k,v in sorted(votes.items())},orders=rows)


def cuts(tr,te,probs,j):
    left,right=probs[j:j+2]
    def val(x):
        return audit.value(left,x)-audit.value(right,x)
    share=median(len(b[j])/(len(b[j])+len(b[j+1])) for b in tr.values())
    rows=[]
    for m,b in te.items():
        a,c=b[j:j+2]
        n=len(a)+len(c)
        # All-right is constant. Every possible moved prefix has one score.
        acc,vals=0,[]
        for w in (a+c)[:-1]:
            acc+=val(w[-1])
            vals.append(acc)
        high=max(vals)
        best=[i+1 for i,v in enumerate(vals) if high-v<=order.EPS]
        rows.append(dict(marker=m,total=n,true=len(a),best=best,learned=best[0] if len(best)==1 else None,
                         halfway=n//2,training=int(n*share)))
    report={}
    for method in ('learned','halfway','training'):
        err=[abs(r[method]-r['true']) for r in rows if r[method] is not None]
        report[method]=dict(ties=len(rows)-len(err),exact=err.count(0),
                            within10=sum(e<=10 for e in err),within30=sum(e<=30 for e in err),
                            median_absolute_error=median(err))
    return dict(share=share,summary=report,rows=rows)


def main(folder):
    a,b=pg.load(folder)
    tr,te=[transformed(data,lambda s:s[0]) for data in (a,b)]
    probs=model(tr)
    alt,common,nshared=costs(tr,te)
    groups=verify.ending_data()[2]
    out=dict(excluded_frequent=common,nshared=nshared,alternatives=alt)
    for sample,large in [('long',True),('short',False)]:
        ids=[m for m,blocks in b.items() if (min(len(idx) for s,idx in blocks)>=3)==large]
        d=classify(te,ids,probs,groups)
        assert d['n']==56
        print(sample,d['full'],d['first'],d['last'],d['ge'],d['den'],d['p'])
        d['signals']=signals(te,probs,ids)
        print('strongest',d['signals']['letters'][:4],d['signals']['words'][:6])
        d['tests']={}
        for k,x in alt.items():
            r=x['margins']
            items=[pg.pair(r[m]) for m in ids if m in r]
            d['tests'][k]=dict(hits=items.count(1),ties=items.count(0),n=len(items))
        print(' '.join(f"{k} {v['hits']}/{v['n']}" for k,v in d['tests'].items()))
        out[sample]=d
    assert out['long']['last']==56
    out['boundaries']={}
    for j in range(3):
        ans=cuts(tr,te,probs,j)
        print(j+1,ans['summary'])
        out['boundaries'][f'{j+1}{j+2}']=ans
    (order.HERE/'unbroken.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
