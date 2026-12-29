"""Run the fixed grammatical selector, all lengths. Nothing is segmented or completed.
python3 -B parallel_read.py RAW OUT PRIVATE
"""
from unspaced import books,clean,digest,read,write,rng,Model,score,np,encoded,N,Path
import sys,random,math,csv
from functools import lru_cache
from collections import Counter,defaultdict
from itertools import groupby
import parallel_carrier as pc


def vocab(raw):
    best={}
    for r in read(raw/'records.csv'):
        h=r['pin']
        if h[:2]not in ('BH','BB'):continue
        k=(h[:2],r['family'])
        x=-int(r['words']),h
        best[k]=min(best.get(k,x),x)
    return {h for n,h in best.values()}


def positions(raw,c):
    take=vocab(raw)
    for l in (raw/'forms.tsv').open():
        if l[:7]not in take:continue
        h,p,*w=l.split()
        row=c[h[:2]];row['paragraphs']+=1;row['words']+=len(w)
        if len(w)<pc.MIN_RUN:
            row['short']+=1;continue
        words=[normalize(z)for z in w]
        if not all(words):
            row['blocked']+=1;continue
        row['read']+=1
        yield h,int(p),[words]


normalize=lru_cache(maxsize=200000)(clean)


def groups(raw,c):
    for h,p,pp in positions(raw,c):
        for arm,k in [('actual',None),('shuffled',0),('same_tail',2)]:
            u=f'{h}.{p}.{arm}'
            if k is None:para=pp
            else:
                key=lambda p,i,w:w[-k:]if k else 0
                para=pc.permute(pp,random.Random(u),key)
            w=para[0]
            for t,(label,run)in enumerate(pc.carrier(para),1):
                z=''.join(w[i][j]for a,i,j in run)
                rh=''.join(w[i][-1]for a,i,j in run)
                assert all(a==0 and j<len(w[i])for a,i,j in run)
                x=w.copy()
                for a,i,j in run:x[i]=x[i][:j]+'ص'+x[i][j+1:]
                kept=int((label,run)in list(pc.carrier([x])))
                r=dict(pin=h,p=p,tag=f'{u}.{t}',arm=arm,rule=label,n=len(z),
                       start=run[0][1]+1,end=run[-1][1]+1,masked=kept,sha256=digest(z),
                       positions=' '.join(f'{i+1}.{j+1}'for a,i,j in run))
                yield r,z,rh


def conditional(model,z,endings,tag):
    # Reassign the complete words to slots with the same last letter. This leaves
    # the list of initials permuted over exactly those slots with no other change.
    # It conditions on the selected sites and does not rerun the selection.
    idx=defaultdict(list)
    for i,k in enumerate(endings):idx[k].append(i)
    keys=[v for v in idx.values()if len(v)>1]
    x=encoded(z)
    obs=max(model.reference(z));hit=0
    ways=1
    for v in keys:
        ways*=math.factorial(len(v))//math.prod(math.factorial(t)for t in Counter(z[i]for i in v).values())
    rand=rng(tag)
    for start in range(0,N,4096):
        orders=np.tile(x,(min(4096,N-start),1))
        for ix in keys:orders[:,ix]=rand.permuted(orders[:,ix],axis=1)
        hit+=int((model.evaluate(orders).max(axis=0)>=obs).sum())
    return (1+hit)/(N+1),ways


def main(raw,out,private):
    # Cache pure functions only, leaving the proposal's iteration order intact.
    pc.test_positive();pc.test_negative()
    pc.tag=lru_cache(maxsize=200000)(pc.tag)
    pc.slots=lru_cache(maxsize=200000)(pc.slots)
    pc.test_positive();pc.test_negative()
    c=defaultdict(Counter)
    rows=list(groups(raw,c))
    write(out/'parallel-size.csv',[dict(panel=k,**{a:r[a]for a in ('paragraphs','words','short','read','blocked')})for k,r in sorted(c.items())])
    write(out/'parallel-positions.csv',[r for r,z,b in rows])
    write(private,[dict(**r,string=z,finals=b)for r,z,b in rows])
    lengths=Counter((r['pin'][:2],r['arm'],r['n'])for r,z,b in rows)
    write(out/'parallel-length.csv',[dict(panel=k,arm=a,n=n,runs=v)for(k,a,n),v in sorted(lengths.items())])
    print(c,flush=True)
    for arm in ('actual','shuffled','same_tail'):
        print(arm,Counter((r['pin'][:2],r['masked'])for r,z,b in rows if r['arm']==arm),
              sorted([len(z)for r,z,b in rows if r['arm']==arm],reverse=True)[:30],flush=True)
    cases=[(r,z,b)for r,z,b in rows if r['arm']=='actual'and len(z)>=19]
    if not cases:return
    data,_=books(raw);model=Model(data);scores=[]
    for r,z,b in cases:
        a=score(model,'actual',r['tag'],'unknown',z,len(cases))
        i=a['cut']
        for label,t,f in [('start',z[:i],b[:i]),('last',z[i:],b[i:])]:
            p,ways=conditional(model,t,f,r['tag']+label)
            a[label+'_conditional']=p;a[label+'_orders']=ways
        a['powered']=int(a['start_orders']>=20*len(cases) and a['last_orders']>=100)
        a['passed']=int(a['pass_both']and a['powered']and a['start_conditional']<=.05/len(cases)
                        and a['last_conditional']<=.01)
        scores.append(a)
    write(out/'parallel-scores.csv',scores)
    print('long',len(scores),Counter((r['head'],r['pass_both'],r['powered'],r['passed'])for r in scores))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
