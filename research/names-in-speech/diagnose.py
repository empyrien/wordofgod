"""Exact ablations on the trained scores. python3 -B diagnose.py RAW OUT
All actual paragraph, word, group and row references below are one-based.
"""
from pathlib import Path
import sys
from collections import Counter,defaultdict
from types import SimpleNamespace
from dataclasses import fields
from copy import copy
import json
from study import source,route,SECOND,ORIGINAL
from panel import write


def data(raw,spec='BH'):
    _,forms,lookup,_,_,items=source(raw,spec)
    route.TRADITION=SECOND if spec=='enumeration' else ORIGINAL
    lex=route.lexicon(forms)
    p,u,info=route.read_corpus(items(),lex)
    assert len(p)<=route.MAX_PASSAGES
    m=route.usage_model(u,lex)
    p=[SimpleNamespace(**{f.name:getattr(v,f.name) for f in fields(v)}) for v in p]
    for i,q in enumerate(p):
        q.no=i
        q.original=lookup[q.ref['work']][q.ref['paragraph']]
        q.disc=route.predicted(q.names,q.gaps,m[q.half][0],lex.V)
    return lex,p,m


def trace(end):
    path=[]
    while end:
        path.append(end[2:4])
        end=end[4]
    return path[::-1]


def total(p,by):
    half=[Counter(),Counter()]
    for q in p:half[q.half][q.family]+=by.get(q.no,0)
    def sub(cnt):
        return sum(min(route.CAP,n) for n in sorted(cnt.values(),reverse=True)[route.TRIM:])
    return sum(map(sub,half))


def assess(lex,p,model,setting,reverse=False,ablate=False):
    dest=list(range(route.ROWS))
    if reverse:dest.reverse()
    positives=[]
    knocks=[]
    summary=[]
    for flag in [True,False]:
        block='speech' if flag else 'other'
        ps=[q for q in p if q.speech==flag]
        def score(q,lexicon=lex):
            return route.route(q.names,q.disc,model[q.half][2],dest,lexicon)
        rows=defaultdict(list)
        pairs=defaultdict(list)
        base={}
        breadth=Counter()
        for q in ps:
            bits,end=score(q)
            if not bits:continue
            path=trace(end)
            fids=[q.names[k] for r,k in path]
            words=[lex.form[f] for f in fids]
            locs=[q.at[k]+1 for r,k in path]
            rr=[r for r,k in path]
            for r in rr:rows[r].append(q)
            for edge in set(zip(fids,fids[1:])):pairs[edge].append(q)
            base[q.no]=bits
            breadth[len(path)]+=1
            positives.append(dict(test=setting,group=block,i=q.no,half=q.half,id=q.ref['work'],family=q.family,
                     lang=q.ref['lang'],paragraph=q.original,start=q.ref['words'][0]+1,stop=q.ref['words'][1],
                     names=len(q.names),n=len(path),positions=' '.join(map(str,locs)),width=locs[-1]-locs[0]+1,
                     route=' '.join(str(r+1) for r in rr),forms=' '.join(words),score=round(bits,6)))
        score0=total(ps,base)
        summary.append(dict(test=setting,group=block,n=len(ps),hits=len(base),
                     pair=breadth[2],triple=breadth[3],longer=sum(n for k,n in breadth.items() if k>3),
                     distinct_rows=len(rows),distinct_pairs=len(pairs),score=round(score0,6)))
        if not ablate:continue
        for kind,items in [('row',rows),('pair',pairs)]:
            for uid,qs in sorted(items.items()):
                variant=copy(lex)
                if kind=='row':
                    variant.rows_of=[[u for u in uu if u!=uid] for uu in lex.rows_of]
                    label=str(uid+1)
                else:
                    a,b=uid
                    variant.blocked=lex.blocked|{a*lex.V+b}
                    label=lex.form[a]+' '+lex.form[b]
                updated=base.copy()
                # If the chosen path never used this link/row, its score cannot fall.
                for q in qs:
                    x=score(q,variant)[0]
                    assert x<=base[q.no]+1e-9
                    updated[q.no]=x
                score1=total(ps,updated)
                knocks.append(dict(group=block,kind=kind,remove=label,hits=len(qs),families=len({q.family for q in qs}),
                                   total=round(score1,6),loss=round(score0-score1,6)))
    return summary,positives,knocks


def main(raw,out):
    lex,p,m=data(raw)
    s,h,k=assess(lex,p,m,'chosen',ablate=True)
    expected=json.loads((out/'BH.json').read_text())
    for r in s:
        assert round(r['score'],1)==expected[r['group']]['scrambled list']['bits']
    ss,hh,_=assess(lex,p,m,'reverse',True)
    s+=ss
    h+=hh
    l2,p2,m2=data(raw,'enumeration')
    ss,hh,_=assess(l2,p2,m2,'enumeration')
    s+=ss
    h+=hh
    for name,t in [('scores',s),('positive',h),('loss',k)]:
        write(out/(name+'.csv'),' '.join(t[0]),t)
    for r in s:print(*r.values())
    for group in ['speech','other']:
        for kind in ['row','pair']:
            print(*max((r for r in k if r['kind']==kind and r['group']==group),key=lambda r:r['loss']).values())


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
