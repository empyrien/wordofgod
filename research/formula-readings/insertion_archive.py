"""Evaluate the two qualified orders, with raw scores, controls and sensitivity.
python3 -B insertion_archive.py RAW /tmp/insert-eval OUT
"""
from collections import defaultdict,Counter
from insertion_eval import (Path,sys,read,write,np,Eval,inputs,positions,
                            role,test,draws,pools,letters)


def retrieve(raw,items):
    need={k for r in items for k in (r['short'],r['long'])}
    text={}
    for s in (raw/'forms.tsv').open():
        if s[:7]not in need:continue
        h,p,*w=s.split()
        text[h,int(p)]=tuple(z for k in w if(z:=letters(k)))
    out=[]
    for r in items:
        s,t=r['short'],r['long']
        i,a,b,n,l,v,ps,pl,po=[int(r[k])for k in
             ('cut','word','other_word','n','left','right','ps','pl','other_p')]
        a-=1;b-=1
        m=text[s,ps];y=text[t,pl]
        assert m[i-l:i+v]==y[a-l:a]+y[a+n:a+n+v]
        x=y[a:a+n];d=text[t,po][b:b+n]
        assert len(x)==len(d)==n and x!=d
        assert pl!=po or a+n<=b or b+n<=a
        for z in (x,d):
            assert role('Ara',z[0])==int(r['opening']) and role('Ara',z[-1])==int(r['closing'])
        out.append((r,x,d))
    return out


def run(raw,prog,out):
    census,fit,donor=inputs(raw,out)
    audit=read(out/'insertion-within.csv')
    eligible=[arm for arm in ('short','long')if
        {r['kind'] for r in audit if r['order']==arm and int(r['passed'])}
              =={'plant','eights','topic','shuffle'}]
    assert eligible==['short','long']
    affected={r['id']for r in read(out/'apparatus-exposure.csv')
                if r['test']=='insertion'and r['direct']=='1'}
    banks={k:retrieve(raw,positions(census,k)[0])for k in eligible}
    ev=Eval(prog,fit,[q for bank in banks.values()for _,x,d in bank for q in (x,d)])
    result=[];detail=[]
    try:
        for arm,bank in banks.items():
            for j,case in enumerate(('primary','no51','unmarked')):
                rows=[(r,x,d)for r,x,d in bank if (case!='no51'or r['volume']!='INBA51')
                          and (case!='unmarked'or r['short']+'-'+r['long']not in affected)]
                counts=Counter(r['volume']for r,x,d in rows)
                rows=[t for t in rows if counts[t[0]['volume']]>1]
                names=[r['volume']for r,x,d in rows]
                seams=[(i,i+1)for i in range(len(rows)-1)if names[i]==names[i+1]]
                seed={'short':271013,'long':271014}[arm]+j*100
                rng=np.random.default_rng(seed)
                groups=pools([(r['opening'],r['closing'],r['bin'])for r,x,d in rows])
                ids=lambda f:[[ev.lookup[w]for w in s[f]]for s in rows]
                x=ids(1);d=ids(2)
                high=swap=0
                # Limit memory by sending the draw bank in batches.
                for k in range(0,9999,2000):
                    perm,flip=draws(groups,len(rows),rng,min(2000,9999-k))
                    (a,b,h,h2),single=ev.send(x,d,seams,perm,flip)
                    high+=h;swap+=h2
                info=dict(arm=arm,test=case,seed=seed,sites=len(rows),joins=len(seams),
                         books=len(set(names)),words=sum(map(len,x)),score=round(a,9),
                         other=round(b,9),contrast=round(a-b,9),order_ge=high,swap_ge=swap,
                         order_p=(high+1)/10000,swap_p=(swap+1)/10000,
                         qualifies=int(case=='primary'and max(high,swap)<125))
                result.append(info);print(info,flush=True)
                for volume in sorted(set(names)):
                    idx=[i for i,(p,q)in enumerate(seams)if names[p]==volume]
                    A,B=single[idx].sum(0)
                    detail.append(dict(arm=arm,test=case,volume=volume,
                             joins=len(idx),score=round(A,9),other=round(B,9),contrast=round(A-B,9)))
    finally:ev.close()
    write(out/'insertion-archive.csv',result)
    write(out/'insertion-volumes.csv',detail)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
