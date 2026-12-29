"""Count every feasible exchange of objects, without scoring the pairings.
python3 -B quartets.py RAW PRIVATE OUT"""
import sys
from pathlib import Path
from itertools import groupby
from bisect import bisect_right
from collections import Counter,defaultdict
from base import PANELS,LANG,SIDES,alphabet,read,save,np

def streams(par,arr):
    w=arr['w']
    for pin,group in groupby(par,lambda p:p[0]):
        ps=list(group)
        for l,language in enumerate(LANG):
            events=[]
            for p,_,side,i,x,a,b,omit in ps:
                if omit or x!=language:continue
                ws=w[a:b]
                zi=np.flatnonzero(arr['verbs'][l,ws])
                verb=(int(arr['verbs'][l,ws[zi[0]]])if len(zi)else 0)
                m=np.flatnonzero(arr['eligible'][l,ws[1:]])+a
                events.append((i,verb,m))
            if events:yield pin,side,l,events

def assigns(events,w,v):
    # Each value has its own clock. On a paragraph containing both a verb
    # and an object, use the latter for a preceding verb or the former for
    # a future object. Never assign both to the same value on this paragraph.
    pending=[];terms=[];last={};out=defaultdict(list)
    for n,verb,m in events:
        if pending:
            for a in m:
                r=v[w[a]]
                if r<=0:continue
                prev=last.get(r,0)
                if prev>=pending[-1]:continue
                j=bisect_right(pending,prev)
                out[r].append((terms[j],int(w[a+1]),pending[j],n))
                last[r]=n
        if verb:pending.append(n);terms.append(verb)
    return out

def slow(events,w,v):
    out={}
    for n in set(v)-{0,-1}:
        chain=[];term=None
        for i,k,m in events:
            if not term:
                if k:term=k,i
                continue
            match=next((int(w[a+1]) for a in m if v[w[a]]==n),None)
            if match is not None:
                chain.append((term[0],match,term[1],i));term=None
        if chain:out[n]=chain
    return out

def why(t,u,near):
    a,x=t[:2];b,y=u[:2]
    if a==b:return 'same_class'
    if x==y:return 'same_word'
    if near[a,x] or near[b,y] or near[a,y] or near[b,x]:return 'near'
    return 'usable'

def tests():
    rng=np.random.default_rng(107)
    n=20
    for _ in range(100):
        w=rng.integers(0,11,size=5*n)
        v=[0,-1,*rng.integers(1,6,size=9).tolist()]
        e=[(i*2+1,int(rng.integers(0,5)),np.flatnonzero(rng.integers(0,2,size=4))+i*5) for i in range(n)]
        assert assigns(e,w,v)==slow(e,w,v)
    a=np.zeros((4,5),bool)
    assert why((1,2),(2,3),a)=='usable'
    a[1,3]=True
    assert why((1,2),(2,3),a)==why((1,3),(2,2),a)=='near'

def main(raw,tmp,out):
    pars,data=read(tmp)
    v,_=alphabet(raw)
    tallies=defaultdict(Counter)
    works=defaultdict(set);with_four=defaultdict(set);full=defaultdict(set)
    for pin,side,l,events in streams(pars,data):
        if side==0 or len(events)<2:continue
        for n,chain in assigns(events,data['w'],v).items():
            reasons=[why(a,b,data['near'])for a,b in zip(chain[::2],chain[1::2])]
            extended=any(a==b=='usable' for a,b in zip(reasons,reasons[1:]))
            for panel,tag in ((pin[:2],LANG[l]),('all',LANG[l]),('all','both'),(pin[:2],'both')):
                q=(SIDES[side],panel,tag,n)
                r=tallies[q]
                r.update(links=len(chain),pairs=len(reasons))
                r.update(reasons)
                if 'usable'in reasons:works[q].add(pin)
                if len(chain)>=4:with_four[q].add(pin)
                if extended:full[q].add(pin)
    rows=[]
    for (s,p,l,n),c in sorted(tallies.items()):
        q=(s,p,l,n)
        assert c['pairs']==c['same_class']+c['same_word']+c['near']+c['usable']
        rows.append(dict(side=s,panel=p,language=l,value=n,
           **{w:c[w]for w in ('links','pairs','same_class','same_word','near','usable')},
           usable_works=len(works[q]),four_raw=len(with_four[q]),four_retained=len(full[q])))
    save(out/'availability.csv',rows)
    heads=[]
    for (s,p,l),g in groupby(rows,lambda r:(r['side'],r['panel'],r['language'])):
        z=list(g)
        heads.append(dict(side=s,panel=p,language=l,values=len(z),any_swaps=sum(r['usable']>0 for r in z),
            available=sum(r['usable']>=144 and r['four_retained']>=60 for r in z),
            **{'max_'+h:max(r[h]for r in z)for h in ('pairs','usable','usable_works','four_raw','four_retained')},
            max_different=max(r['pairs']-r['same_class']-r['same_word']for r in z)))
    save(out/'bounds.csv',heads)
    for r in heads:
        if r['language']=='both'and r['panel']=='all':print(r)
if __name__=='__main__':
    tests();main(*map(Path,sys.argv[1:]))
