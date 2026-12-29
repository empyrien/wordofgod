"""Fixed-length follow-up. python3 -B length_call.py RAW OUT"""
from calibrate_call import (c, np, raw_sets, t, dump, log2, partial, plant,
                            permutations, sys, Path)
from collections import defaultdict

PI=(6,41,11,110)
N=64
REPS=40
BANK=199

def scan(F,pi,lift,n=N):
    """All successor edges point to later rows. Row-label tuples break ties."""
    keys=[(u,l)for u,row in enumerate(F)for l in row]
    k=len(keys)
    if k<n:return -np.inf,[]
    nxt=np.full(k+1,k,np.intp)
    gain=np.full(k+1,-np.inf)
    recent={}
    i=k
    for u in reversed(range(len(F))):
        i-=len(F[u])
        for o,(l,w) in enumerate(F[u].items()):
            go=recent.get(pi[c.state(w)])
            if go is None:continue
            nxt[i+o]=go
            gain[i+o]=0. if keys[go][1]==c.value(w) else c.bits(F,*keys[go],partial(lift,w))
        recent.update({l:i+o for o,l in enumerate(F[u])})
    d=np.zeros(k+1)
    d[k]=-np.inf
    for j in range(n-1):
        d=gain+d[nxt]
    idx=int(np.argmax(d))
    s=float(d[idx])
    if not np.isfinite(s):return -np.inf,[]
    path=[]
    for j in range(n):
        path.append(keys[idx])
        idx=nxt[idx]
    return s,path


def brute(F,pi,lift,n):
    best=(-np.inf,[])
    for i,row in enumerate(F):
        for l,w in row.items():
            path=[(i,l)]
            x=0.
            for j in range(i+1,len(F)):
                if len(path)==n:break
                v=pi[c.state(w)]
                if v not in F[j]:continue
                if v!=c.value(w):x+=c.bits(F,j,v,partial(lift,w))
                w=F[j][v]
                path.append((j,v))
            if len(path)==n and x>best[0]+1e-10:best=x,path
    return best


def check(F,lift,n):
    a,p=scan(F,PI,lift,n)
    b,q=brute(F,PI,lift,n)
    assert a==b or abs(a-b)<1e-8,(n,a,b,p,q)
    assert len(p)==len(q) and (not p or len(p)==n)
    if p:
        for (i,l),(j,v) in zip(p,p[1:]):
            assert PI[c.state(F[i][l])]==v and i<j and all(v not in F[h]for h in range(i+1,j))


def choose(host,donor,meta,labels,exclude=(),seed=27411,reps=REPS):
    allwords=[(f,w)for tab,(_,f,_) in zip(donor,meta,strict=True)for w in tab[10:]]
    used=set(exclude)
    for n in (16,32,64):
        r=np.random.default_rng(1)
        for j in range(20):
            i=int(r.integers(len(allwords)-n))
            start=int(r.integers(max(1,len(host)-2*n)))
            letters=allwords[i:i+n]
            used.update(f for f,_ in letters)
            z,marks=plant(host,[w for _,w in letters],PI,start,r)
            D=c.table(z,labels)
            c.reorder(D,r);c.relabel(D,r)
            assert len(marks)==n
    good=defaultdict(list)
    for h,f,ps in meta:
        if f in used:continue
        for p,w in ps:
            if len(w)>=84:good[f].append((h,p,[t.fold(k)for k in w]))
    r=np.random.default_rng(seed)
    families=list(good)
    pending=r.choice(len(families),size=reps,replace=False)
    print('excluded families, available families, paragraphs',len(used),len(good),sum(map(len,good.values())),flush=True)
    for rep,idx in enumerate(pending,1):
        f=families[idx]
        h,p,field=good[f][r.integers(len(good[f]))]
        i=int(r.integers(10,len(field)-N+1))
        start=int(r.integers(max(1,len(host)-2*N)))
        info=dict(rep=rep,work=h,family=f,paragraph=p,word=i+1,start=start+1,
                  excluded=len(used),available=len(good),paragraphs=sum(map(len,good.values())))
        yield info,field[i:i+N],start


def write(host,msg,start,keep,labels):
    tabs=list(host)
    q=PI[0]
    goal=set()
    u=start
    fit=0
    for i,w in enumerate(msg):
        while u<len(tabs) and q not in c.firsts(tabs[u]):u+=1
        if u==len(tabs):break
        fit+=1
        if keep[i]:
            j=next(j+1 for j,a in enumerate(tabs[u][:-1])if c.value(a)==q)
            tabs[u]=list(tabs[u])
            tabs[u][j]=w
            goal.add((u,q))
        u+=1
        q=PI[c.state(w)]
    return c.table(tabs,labels),goal,fit


def assess(F,target,lift,skip,rng,main):
    s,path=scan(F,PI,lift)
    adj=s-log2(max(1,sum(map(len,F))))
    hits=[-1,-1]
    if adj>=10:
        hits=[sum(scan(fn(F,rng),PI,lift)[0]>=s-1e-10 for _ in range(BANK))
              for fn in (c.reorder,c.relabel)]
    strong=int(adj>=10 and not any(hits))
    rank=lag=loc=win=''
    if main:
        words=[F[t][l]for t,l in path]
        rank=sum(scan(F,q,lift)[0]>=s-1e-10 for q in permutations(PI))
        lag=round(sum(c.bits(F,u,l,partial(skip,a),partial(lift,b))
                      for (u,l),a,b in zip(path[2:],words,words[1:])),7)
        loc=len(set(path)&target)
        win=int(strong and loc>=N//2)
    return dict(net=round(adj,7) if path else '',eligible=int(bool(path)),order_ge=hits[0],label_ge=hits[1],
                detected=strong,reached=loc,both=win,rank=rank,lag=lag)


def run(raw,out):
    fit,host,donor,meta=raw_sets(raw,True)
    labels=c.choose_labels(fit)
    assert set(labels)==set(PI)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    rows=[]
    for info,msg,start in choose(host,donor,meta,labels):
        rep=info['rep']
        r=np.random.default_rng([27412,rep])
        random=r.permutation(msg).tolist()
        paired=[msg[j]for i in r.permutation(N//2)for j in [2*i,2*i+1]]
        mask=r.random(N)>=.05
        for cond,keep in [('intact',np.ones(N,dtype=bool)),('loss',mask)]:
            D,target,count=write(host,msg,start,keep,labels)
            if rep==1 and cond=='intact':
                for n in (1,2,4,7,12):check(D[:9],lift,n)
                check(D,lift,N)
                assert D==c.table(c.plant(host,msg,PI,start,0.,r),labels)
            samples=[('prose',D,count),('order',c.reorder(D,r),count),('labels',c.relabel(D,r),count)]
            for kind,m in [('words',random),('pairs',paired)]:
                control,_,n=write(host,m,start,keep,labels)
                samples.append((kind,control,n))
            for k,(kind,F,n) in enumerate(samples):
                rng=np.random.default_rng([27413,rep,int(cond=='loss'),k])
                stats=assess(F,target,lift,skip,rng,not k)
                rows.append(dict(**info,condition=cond,kind=kind,fit=n,placed=sum(keep[:n]),**stats))
        if rep%5==0:
            dump(out/'call-length-trials.csv',rows)
            print('finished',rep,flush=True)
    summary=[]
    for cond in ['intact','loss']:
        for k in ('prose','order','labels','words','pairs'):
            group=[v for v in rows if v['condition']==cond and v['kind']==k]
            assert len(group)==REPS
            take=lambda f:sum(f(v)for v in group)if k=='prose'else ''
            s=dict(condition=cond,kind=k,trials=len(group),complete=sum(v['fit']==N for v in group),
                 eligible=sum(v['eligible']for v in group),detected=sum(v['detected']for v in group),
                 half=take(lambda v:v['reached']>=32),both=take(lambda v:v['both']),
                 first=take(lambda v:v['rank']==1),lag=take(lambda v:v['lag']>=4.3))
            summary.append(s);print(s,flush=True)
        print(cond,'qualifies',summary[-5]['both']>=32 and all(v['detected']<=2 for v in summary[-4:]))
    dump(out/'call-length.csv',summary)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
