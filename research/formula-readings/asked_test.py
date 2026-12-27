"""Single openings and later words. Keep first-screen ranks separate from extended ranks.
python3 -B asked_test.py RAW AQDAS_XHTML OUT LOCAL
"""
from asked_links import (Model,method,chosen,write,markers,link,edges,all_pairs,joins,scramble,
                         strata,whole_shuffle,local_checks,Counter,random,defaultdict,sys,
                         Path,np,digest,rng)
from math import factorial,prod
import os

def cuts(ix):
    k=len(ix)
    take=[i for i in range(6,k-5)if ix[i]>ix[i-1]+1 and
          min(len(edges(ix[:i])[0]),len(edges(ix[i:])[0]))>=2]
    return min(take,key=lambda i:(abs(5*i-3*k),i)) if take else 0


def ways(words,seq):
    if not len(seq):return 0
    a,b=edges(seq)
    blocks=[tuple(words[j:k+1])for j,k in zip(a,b)]
    if len(blocks)>=18 and len(set(blocks))>=12:return 1000000
    return min(1000000,factorial(len(a))//prod(factorial(t)for t in Counter(blocks).values()))


def sample(typ,a,v,ix,z,r,n):
    if typ=='runs':return scramble(a,v,ix,r,n)
    if typ=='markers':return joins(a,v,markers(r,z,n))
    if typ=='words':return whole_shuffle(a,v,ix,r,n)
    raise ValueError(typ)


def assess(tag,w,a,v,groups,seq,bounds,tail,enabled):
    paths=('runs','markers','words')
    label='last'if tail else 'first'
    enough=100 if tail else 30000
    rank_size=10000 if tail else 100000
    obs=link(a,v,seq)
    entire=all_pairs(a,v,seq)
    count=ways(w,seq)
    z=strata(groups,seq,bounds)
    q=dict(runs=len(edges(seq)[0]),orders=count,join=round(obs/1e6,8),all=round(entire/1e6,8))
    hits={};rs={}
    for ty in paths:
        r=rng(tag+'.'+label+'.'+ty)
        ref=entire if ty=='words'else obs
        hits[ty]=int((sample(ty,a,v,seq,z,r,999)>=ref-1e-7).sum())
        rs[ty]=r
        q[ty+'_screen']=(1+hits[ty])/1000
    # No extensions once the minimum possible rank already fails.
    extended=enabled and count>=enough and enough*(1+max(hits.values()))<=rank_size
    if extended:
        for ty in paths:
            ref=entire if ty=='words'else obs
            for j in range(1000,rank_size,2000):
                n=min(2000,rank_size-j)
                hits[ty]+=int((sample(ty,a,v,seq,z,rs[ty],n)>=ref-1e-7).sum())
    for ty in paths:q[ty+'_rank']=(1+hits[ty])/rank_size if extended else ''
    q['extended']=int(extended)
    q['pass']=int(extended and enough*(1+max(hits.values()))<=rank_size)
    return {label+'_'+k:v for k,v in q.items()}


def item(tag,panel,arm,qy,ix,w,model,identical,donor='',address=''):
    i=cuts(ix)
    if not i:i=0
    row=dict(tag=tag,panel=panel,arm=arm,stable=identical,n=len(ix),cut=i,
             donor=donor,from_word=address,sha256=digest([w[j]for j in ix]))
    a,v=model.matrix(w)
    groups=method._groups(qy)
    stop=ix[i]if i else 0
    row.update(assess(tag+'.'+arm,w,a,v,groups,ix[:i],range(stop),False,bool(i)))
    row.update(assess(tag+'.'+arm,w,a,v,groups,ix[i:]if i else [],
                      range(stop,len(w)),True,row['first_pass']==1))
    row['power']=int(row['first_orders']>=30000 and row['last_orders']>=100)
    row['both']=row['first_pass']*row['last_pass']
    row['survives']=int(row['both']and (identical or arm in ('positive','half')))
    return row


def insert(tag,model,qy,ix):
    n=len(ix)
    valid=[i for i,(_,_,w)in enumerate(model.held)if len(w)>=n]
    if not valid:return
    r=rng(tag+'.donor')
    h,p,t=model.held[int(r.choice(valid))]
    start=int(r.integers(len(t)-n+1))
    marker=method._groups(qy)
    z=markers(rng(tag+'.half'),strata(marker,ix,range(len(qy))),1)[0]
    natural=[t[start+i]for i in range(n)]
    for arm in ['positive','half']:
        w=[s for s,num in qy]
        for k,j in enumerate(ix):
            w[j]=qy[z[k]][0]if arm=='half'and k%2 else natural[k]
        assert arm!='positive'or [w[j]for j in ix]==natural
        yield arm,w,h+'.'+p,start+1


def run(raw,book,out,local):
    local_checks()
    os.umask(0o077)
    sets=[(t,q,v)for t,q,v in chosen(raw,book,out)if q['one_n']>=12]
    assert len(sets)==1500
    model=Model(raw)
    pick=set()
    for g in ['BH','BH50']:
        tags=sorted([t for t,q,v in sets if q['panel']==g],key=lambda t:digest([t,'control']))
        pick.update(tags[:100])
    print('planned',len(pick),flush=True)
    rows=[];texts=[]
    for k,(tag,q,v)in enumerate(sets,1):
        for arm,(qx,qy,ix,meta)in zip(['observed','zero'],v):
            w=[s for s,n in qy]
            r=item(tag,q['panel'],arm,qy,ix,w,model,q['identical'])
            assert r['sha256']==meta['sha256']
            rows.append(r)
            texts.append(dict(tag=tag,arm=arm,positions=meta['where'],
                    words=' '.join(w[j]for j in ix),cut=r['cut'],sha256=r['sha256']))
            if arm=='observed'and tag in pick:
                for name,copy,doc,start in insert(tag,model,qy,ix):
                    result=item(tag,q['panel'],name,qy,ix,copy,model,q['identical'],doc,start)
                    rows.append(result)
                    texts.append(dict(tag=tag,arm=name,positions=meta['where'],
                        words=' '.join(copy[j]for j in ix),cut=r['cut'],sha256=result['sha256']))
        if k%150==0:print('scored',k,flush=True)
    results=[]
    for g in ['BH','BH50']:
        for arm in ['observed','zero','positive','half']:
            data=[r for r in rows if r['panel']==g and r['arm']==arm]
            s=dict(panel=g,arm=arm,attempts=len(data),cuts=sum(bool(r['cut'])for r in data),
              first_power=sum(r['first_orders']>=30000 for r in data),
              powered=sum(r['power']for r in data),extended=sum(r['first_extended']for r in data),
              openings=sum(r['first_pass']for r in data),continued=sum(r['both']for r in data),
              stable=sum(r['survives']for r in data))
            print(s,flush=True);results.append(s)
    write(out/'asked-test.csv',rows)
    write(out/'asked-test-size.csv',results)
    write(local,texts)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
