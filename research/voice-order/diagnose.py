"""Check familiar formulae, kāf and the word breaks in already collated gates."""
from collections import Counter
from math import fsum
from pathlib import Path
import json
import sys
sys.dont_write_bytecode=True
import audit
import order
import paragraphs as pg
import unbroken as ub

NEXT={575:606,2318:None,3469:3484,3709:3726,3851:3878,3945:3960,4670:4695}
CUT={604:0,3482:0,3724:0,3876:1,3959:-7,4693:-3}


def inspect(folder):
    names=order.study('names')
    raw=names.load(folder)
    a,b=pg.load(folder)
    tr,te=[ub.transformed(data,lambda info:info[0]) for data in (a,b)]
    main=ub.model(tr)
    def odds(w,j):
        return audit.value(main[j],w[-1])-audit.value(main[j+1],w[-1])
    rows=[]
    for g in names.segment(raw):
        m=g['marker']
        if m not in NEXT:
            continue
        j=0 if len(g['sections'])==3 and g['sections'][1]['position']==3 else 2
        for mode in ('PI','clean'):
            if mode=='clean' and m==2318:
                continue
            stream=[]
            for k,p in g['sections'][j]['paras']:
                w=names.fold(p).split()
                if mode=='clean' and k in CUT:
                    w=w[:CUT[k]]
                    assert (not w or w[-1]=={3876:'السبحان',3959:'حاسبين',4693:'النجاء'}[k])
                stream.extend((k,i,x) for i,x in enumerate(w,1))
            total,vals=0,[]
            for _,_,w in stream[:-1]:
                total+=odds(w,j)
                vals.append(total)
            maximum=max(vals)
            cuts=[i+1 for i,x in enumerate(vals) if maximum-x<=order.EPS]
            truth=next((i for i,x in enumerate(stream) if x[0]==NEXT[m]),None)
            rows.append(dict(marker=m,position=j+1,mode=mode,total=len(stream),
                             cuts=cuts,following=[stream[i] for i in cuts],target=truth,
                             signed_error=cuts[0]-truth if truth is not None and len(cuts)==1 else None))
    return rows,tr,te


def last_pair(tr,te):
    result={}
    for label,include in [('all',lambda w:True),('exact',lambda w:w!='ذلك'),
                          ('final',lambda w:not w.endswith('ذلك'))]:
        cases=[]
        for m,b in te.items():
            counts=[]
            for words in b[2:]:
                xs=[w for w in words if include(w)]
                counts.append((sum(w.endswith('ك') for w in xs),len(xs)))
            (a,b),(c,d)=counts
            cases.append(dict(marker=m,counts=counts,decision=pg.pair(c/d-a/b)))
        result[label]=dict(correct=sum(x['decision']==1 for x in cases),
                           ties=sum(x['decision']==0 for x in cases),
                           misses=[x['marker'] for x in cases if x['decision']!=1],rows=cases)
    t,u=[ub.transformed(data,lambda words:[w[:-1] for w in words if len(w)>=2]) for data in (tr,te)]
    probs=ub.model(t)
    wrong=[m for m,s in u.items() if pg.decisions(ub.score(s,probs,'all'),(2,3))!=1]
    result['penultimate']=dict(correct=len(u)-len(wrong),misses=wrong)
    for name,data in [('train',tr),('test',te)]:
        result[name]=[]
        for j in range(4):
            words=[w for s in data.values() for w in s[j]]
            result[name].append(dict(all=len(words),kaf=sum(w.endswith('ك') for w in words),
                                     dhalika=words.count('ذلك')))
    return result


def first_pair(te):
    d=json.loads((order.HERE/'unbroken.json').read_text(encoding='utf-8'))['boundaries']['12']
    freq=Counter()
    ex=[]
    for r in d['rows']:
        m=r['marker']
        a,b=te[m][:2]
        assert r['true']==len(a)
        first=next((j for j,w in enumerate(a+b) if w=='سبحانك'),None)
        hit=r['learned']==len(a)
        cues=[('all',True),('trained',hit),('first_subhanaka',first==len(a)),
              ('starts_subhanaka',b[0]=='سبحانك'),('ends_nun',a[-1].endswith('ن')),
              ('both',a[-1].endswith('ن') and b[0]=='سبحانك')]
        for label,yes in cues:
            if yes:
                freq[label]+=1
                if hit:
                    freq['correct_and_'+label]+=1
        ex.append(dict(marker=m,final=a[-1],initial=b[0],trained=hit,first=first,true=len(a)))
    return dict(counts=freq,rows=ex)


def main(folder):
    difficult,tr,te=inspect(folder)
    end=last_pair(tr,te)
    start=first_pair(te)
    print('last',[(k,r['correct'],r['misses'][:8]) for k,r in end.items() if 'correct' in r])
    print(end['test'])
    print(start['counts'])
    print([(r['marker'],r['mode'],r['signed_error']) for r in difficult])
    out=dict(first_pair=start,last_pair=end,difficult=difficult)
    (order.HERE/'diagnose.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
