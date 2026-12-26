"""External numerical support for all ambiguous four-word joins.
python3 -B four_values.py RAW OUT EXECUTABLE
Compile the accompanying four_counts.cpp with c++ -std=c++17 -O3.
"""
import csv,sys,subprocess
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import four_bridge as trial
from missing import allowed,primary,B,chapters,write
from equals import value,WEIGHTS,fold

GROUPS=['BH','BB','AB']


def ready(raw,out):
    rows=defaultdict(list)
    for r in csv.DictReader((out/'bridge-options.csv').open()):
        if r['split']=='test' and int(r['options'])>1:rows[r['work']].append(r)
    families=allowed(raw)
    sources=[[],[]]
    vocab={}
    def encode(w):
        return tuple(vocab.setdefault(u,len(vocab))for u in w)
    query={}
    opts=[]
    details=[]
    for h,f,lang,ps in primary(raw):
        if h not in families:continue
        group=GROUPS.index(h[:2])
        if group<2:
            # Ordinary paragraph boundaries in the outside works, including
            # the standalone opening formula where present.
            lane=sources[group]
            for pn,w in ps:
                v=encode(w)
                if len(v)>3:lane.append(np.array(v,dtype=np.int32))
        if h not in rows:continue
        if h==B:ps=chapters(ps)
        numbers={pn:i for i,(pn,_) in enumerate(ps)}
        index=trial.build([w for p,w in ps])
        for r in rows[h]:
            pn=int(r['p']);i=int(r['j'])-1
            p=numbers[pn]
            w=ps[p][1]
            left=w[max(0,i-10):i];right=w[i+4:i+14]
            x=tuple(w[i:i+4])
            proposals=trial.joins(index,p,left,right)
            rank=sorted(proposals,key=lambda z:(len(proposals[z][0])*len(proposals[z][1]),z),reverse=True)
            assert len(rank)==int(r['options']) and int(x in rank)==int(r['feasible'])
            for u in rank:opts.append(query.setdefault(encode(u),len(query)))
            details.append(dict(work=h,group=group,p=pn,j=i+1,options=len(rank),extra=int(r['answer']),
                    truth=rank.index(x) if x in rank else -1))
    assert len(details)==9783
    src=[np.concatenate([np.lib.stride_tricks.sliding_window_view(w,4) for w in arr]) for arr in sources]
    q=np.array(list(query),dtype=np.int32)
    print('Donors',*[len(s) for s in src],'Words',len(vocab),'Choices',len(opts),'Unique',len(q),flush=True)
    return list(vocab),src,q,np.array(opts),details


def alphabet(vocab):
    az='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
    native=np.array([WEIGHTS[x] for x in az],np.int32)
    translate=str.maketrans('پچژگةء','بجزكها')
    a=np.zeros((len(vocab),len(az)),np.int32)
    for i,w in enumerate(vocab):
        for c,n in Counter(fold(w).translate(translate)).items():a[i,az.index(c)]=n
    assert np.all(a@native==np.array(list(map(value,vocab))))
    return a,native


def literal(src,q):
    lookup={tuple(z):i for i,z in enumerate(q.tolist())}
    counts=np.zeros((len(q),2),np.int32)
    for g,bank in enumerate(src):
        for k in range(0,len(bank),10000):
            for z in bank[k:k+10000].tolist():
                idx=lookup.get(tuple(z))
                if idx is not None:counts[idx,g]+=1
    return counts


def transmit(exe,src,q,tables,count):
    # Stream one assignment at a time to keep memory usage bounded.
    with subprocess.Popen([str(exe.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as proc:
        def send(x):
            proc.stdin.write(np.ascontiguousarray(x,dtype=np.int32).tobytes())
        for z,t in enumerate(tables):
            if z==0:
                send([len(t),len(q),len(src[0]),len(src[1]),count])
                for a in (q,*src):send(a)
            send(t)
            proc.stdin.flush()
            data=proc.stdout.read(16*len(q))
            if len(data)!=16*len(q):raise ValueError("short result")
            ans=np.frombuffer(data,dtype=np.int32).reshape(-1,4)
            yield ans
        assert z+1==count
        proc.stdin.close()
        assert proc.wait()==0


def audit(src,q,reader,vocab,out):
    # Recount exact matches literally, retaining the number of identical
    # positions in each one. One vote per distinct candidate and donor
    # position within each outside bank, even for a repeated prompt.
    n=np.array([value(w)for w in vocab])
    summary=[]
    for k,bank in enumerate(src):
        ids=set(reader.opts[reader.source!=k].tolist())
        words=defaultdict(list)
        for i in ids:words[tuple(n[q[i]].tolist())].append(q[i])
        ct=Counter()
        for p in range(0,len(bank),40000):
            for j,row in enumerate(n[bank[p:p+40000]].tolist(),p):
                for match in words.get(tuple(row),()):
                    ct[int((match==bank[j]).sum())]+=1
        summary.extend(dict(donor=GROUPS[k],same=i,pairs=ct[i])for i in range(5))
    write(out/'bridge-audit.csv',summary)
    return sum(r['pairs']for r in summary if not r['same'])


def check(exe):
    rand=np.random.default_rng(4043)
    q=rand.integers(0,15,size=(80,4),dtype=np.int32)
    ds=[rand.integers(0,15,size=(n,4),dtype=np.int32)for n in (599,711)]
    ts=[rand.integers(0,6,size=15,dtype=np.int32)*19 for i in range(5)]
    ts+=[np.arange(15,dtype=np.int32)%3,rand.integers(0,5,size=15,dtype=np.int32)]
    for val,z in zip(ts,transmit(exe,ds,q,ts,len(ts)),strict=True):
        for lane,source in enumerate(ds):
            eligible=(q[:,None,:]!=source[None,:,:]).all(axis=2)
            for k,v in enumerate([val,val%19]):
                same=(v[q][:,None,:]==v[source][None,:,:]).all(axis=2)
                assert np.all(z[:,lane+2*k]==(same&eligible).sum(axis=1))


class Vote:
    def __init__(self,opts,details):
        self.truth=np.array([r['truth']for r in details])
        self.group=np.array([r['group']for r in details])
        self.extra=np.array([bool(r['extra'])for r in details])
        counts=np.array([r['options']for r in details])
        self.indices=np.repeat(np.arange(len(details)),counts)
        self.starts=counts.cumsum()-counts
        self.source=self.group[self.indices]
        self.opts=opts
        self.rank=np.arange(len(opts))-self.starts[self.indices]
        self.first=(self.truth==0)
        self.take=self.truth>=0
        self.partial=self.take[self.indices]

    def vote(self,tally):
        # Each query uses the other author's text. The third group uses both.
        votes=tally[self.opts]
        counts=(votes[:,0]*(self.source!=0)+votes[:,1]*(self.source!=1))
        top=np.maximum.reduceat(counts,self.starts)
        chosen=np.minimum.reduceat(np.where(counts==top[self.indices],self.rank,len(counts)),self.starts)
        return chosen,top,np.add.reduceat((counts==top[self.indices]).astype(int),self.starts)


def reassign(a,n,count):
    rng=np.random.default_rng(261214)
    for draw in range(count):
        w=np.concatenate([rng.permutation(v)for v in [n[:9],n[9:18],n[18:]]])
        yield a@w


def intervals(rows,works,draws,method,g):
    x=[r for r in rows if r['group']==g]
    valid=[r for r in x if r['truth']>=0]
    grp=GROUPS[g]
    hist=Counter()
    won=lost=0
    for r in x:
        truth=r['truth']
        gain=int(r[method]==truth)-int(truth==0)
        hist[r['work']]+=gain
        won+=gain>0;lost+=gain<0
    support=np.array([hist[k] for k in works if k.startswith(grp)])
    assert len(support)==[300,72,28][g]
    rng=np.random.default_rng(261214+g)
    d=np.concatenate([support[rng.integers(len(support),size=(500,len(support)))].sum(axis=1)for _ in range(40)])
    low,high=np.percentile(d,[2.5,97.5])
    gain=won-lost
    tail=(1+int(np.count_nonzero(draws>=gain)))/(1+len(draws))
    def exact(n):return sum(r[n]==r['truth']for r in x)
    return dict(group=grp,method=method,n=len(x),eligible=len(valid),rival=sum(r['truth']==0 for r in x),
                proposed=exact(method),reverse=exact(method+'_reverse'),length=exact('length'),
                literal=exact('literal'),any_support=sum(r[method+'_top']>0 for r in x),
                one_leader=sum(r[method+'_tied']==1 for r in x),
                changed=sum(r[method]!=0 for r in x),won=won,lost=lost,delta=gain,
                family_win=sum(support>0),family_loss=sum(support<0),lower=low,upper=high,
                null_mean=round(np.mean(draws),4),p=tail,adjusted=min(1.,6*tail),
                earlier=sum(r['extra']for r in x),
                earlier_right=sum(r['extra'] and r['truth']==r[method]for r in x))


def run(raw,out,exe):
    check(exe)
    vocab,src,q,opts,details=ready(raw,out)
    a,n=alphabet(vocab)
    reader=Vote(opts,details)
    def store(method,counts):
        chosen,top,tied=reader.vote(counts)
        for r,i,t,u in zip(details,chosen,top,tied,strict=True):
            r[method]=int(i)
            r[method+'_top']=int(t)
            r[method+'_tied']=int(u)
    store('literal',literal(src,q))
    actual,length=transmit(exe,src,q,[a@n,a.sum(axis=1)],2)
    assert audit(src,q,reader,vocab,out)==sum(int(actual[np.unique(opts[reader.source!=k]),k].sum())for k in [0,1])
    store('length',length[:,:2])
    reverse,=transmit(exe,src,q[:,::-1],[a@n],1)
    methods=['exact','mod19']
    for k,name in enumerate(methods):
        store(name,actual[:,2*k:2*k+2])
        store(name+'_reverse',reverse[:,2*k:2*k+2])
    # Correctness is identically zero on every candidate list missing
    # the answer. Random tables need only score the remaining positions.
    live=[r for r in details if r['truth']>=0]
    choice,ids=np.unique(opts[reader.partial],return_inverse=True)
    test=Vote(ids,live)
    for k,m in enumerate(methods):
        assert test.vote(actual[choice,2*k:2*k+2])[0].tolist()==[r[m]for r in live]
    nrun=999
    effects=[]
    print('Testable options',len(choice),'for',len(live),'positions',flush=True)
    for i,draw in enumerate(transmit(exe,src,q[choice],reassign(a,n,nrun),nrun),1):
        effect=dict(draw=i)
        for k,name in enumerate(methods):
            vote=test.vote(draw[:,2*k:2*k+2])[0]
            diff=(vote==test.truth).astype(int)-test.first
            for g,label in enumerate(GROUPS):
                effect[name+'_'+label]=int(diff[test.group==g].sum())
        effects.append(effect)
        if i%250==0:print(i,flush=True)
    works=[r['work'] for r in csv.DictReader((out/'bridge-work.csv').open())if r['split']=='test']
    summary=[]
    for m in methods:
        for g,label in enumerate(GROUPS):
            dist=np.array([r[m+'_'+label]for r in effects])
            summary.append(intervals(details,works,dist,m,g))
    for r in details:r['group']=GROUPS[r['group']]
    write(out/'bridge-numbers.csv',summary)
    write(out/'bridge-votes.csv',details)
    write(out/'bridge-random.csv',effects)
    for r in summary:print(*[r[k]for k in ['group','method','rival','proposed','p','adjusted']])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
