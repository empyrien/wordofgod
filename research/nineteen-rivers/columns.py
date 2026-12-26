"""Test the two nineteen-column readings at the stated division in BH00076.

python3 -B columns.py RAW PREP OUTPUT [PRIVATE]
The optional PRIVATE directory receives complete strings and a masked test,
never required to check any of the reported statistics. Coordinates in public
output start at one. Short-window totals are in millionths of a bit per sum.
"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_right
from hashlib import sha256
from itertools import product
from math import log2
from functools import lru_cache
import random,sys
import numpy as np
from springs import read,write,fold
from descriptions import records
from refrains import private_text

PIN='BH00076'
K=19
BLOCK=5*K
M=10**6
N=10000
WIDTH={'word':12,'letter':40}
SEED=761943
Q=.005/4
LETTERS=tuple('ءابتثجحخدذرزسشصضطظعغفقكلمنهويپچژگة')
LUT={t:i for i,t in enumerate(LETTERS)}
START=5298
BREAK=9339
FINISH=9991


def layout(words,cut,kind):
    # Each index is in the original unbroken string, even in the second part.
    loc=0
    bins=[[[] for j in range(K)] for i in range(2)]
    for i,t in enumerate(words,1):
        side=int(i>cut)
        assert t
        for off,c in enumerate(t):
            if kind=='letter' or off==len(t)-1:
                bins[side][loc%K].append((loc,i,c if kind=='letter' else t))
            loc+=1
    for side in bins:
        for ch,stream in enumerate(side):
            assert all(j%K==ch for j,_,_ in stream)
    return bins


def sample(raw,prep):
    truth=next(line for h,line in records(raw) if h==PIN)
    words=[w for p,i,w in truth]
    cut=next(j for j,(p,i,t) in enumerate(truth,1) if p==43 and i==73)
    assert words[cut-2:cut+3]==['و','استسقي','و','اذا','اتممنا']
    doc=next(t.split('\t')[-1] for t in (prep/'witnesses.tsv').open() if t.startswith('83\t'))
    ref=private_text(doc).split()
    visible=list(map(fold,ref[START-1:FINISH]))
    b=BREAK-START+1
    assert visible[b-1:b+3]==['واستسقي','و','اذا','اتممنا'], visible[b-1:b+3]
    assert words[:5]==visible[:5] and words[-1]==visible[-1]=='مستطاب'
    for w,i,p,q in [(words,cut,15671,2536),(visible,b,15509,2537)]:
        assert len(''.join(w[:i]))==p and len(''.join(w[i:]))==q
    return {'PI':(words,cut),'83':(visible,b)}


def logscore(pair,out,nxt,total,k):
    p=(nxt+1)/(total+k)
    return round(M*max(-5,min(5,log2((pair+50*p)/(out+50)/p))))


class Models:
    def __init__(self,raw):
        v=set()
        unigram=Counter()
        out=Counter()
        pair=Counter()
        char=Counter()
        co=Counter()
        tri=Counter()
        for h,line in records(raw):
            w=[t for p,i,t in line]
            v.update(w)
            if not h.startswith('AB'):continue
            unigram.update(w)
            out.update(w[:-1])
            pair.update(zip(w,w[1:]))
            s=''.join(w)
            char.update(s)
            co.update(zip(s[:-2],s[1:-1]))
            tri.update(zip(s,s[1:],s[2:]))
        print('training',sum(unigram.values()),sum(char.values()),len(v),len(char),flush=True)
        # The isolated high hamza U+0674 in the index folds to the empty
        # string. Retain its vocabulary slot. It never contributes a letter.
        assert len(v)==168603 and sum(unigram.values())==2104133
        assert set(char)<=set(LETTERS),set(char)-set(LETTERS)
        num=sum(char.values())
        mat=[logscore(tri[x,y,z],co[x,y],char[z],num,len(LETTERS)) for x,y,z in product(LETTERS,repeat=3)]
        self.matrix=np.array(mat,dtype=np.int32).reshape([len(LETTERS)]*3)
        self.v=len(v)
        self.num=sum(unigram.values())
        self.pair,self.out,self.uni=pair,out,unigram

    @lru_cache(500000)
    def score(self,x,y):
        return logscore(self.pair[x,y],self.out[x],self.uni[y],self.num,self.v)

    def direct(self,kind,s):
        if kind=='letter':
            a=np.array([LUT[t] for t in s])
            return self.matrix[a[:-2],a[1:-1],a[2:]]
        return np.array([self.score(x,y) for x,y in zip(s,s[1:])],dtype=np.int32)

    def scorer(self,kind,s):
        if kind=='word':
            m=np.array([[self.score(x,y) for y in s] for x in s],dtype=np.int32)
            return lambda t:m[t[:,:-1],t[:,1:]]
        v=np.array([LUT[c] for c in s],dtype=np.int16)
        def inner(t):
            a=v[t]
            return self.matrix[a[:,:-2],a[:,1:-1],a[:,2:]]
        return inner


def sums(w,span,context):
    # The last selected start must leave another full span. No join
    # across the boundary contributes to the second span.
    m,n=w.shape
    stop=n+context-2*span+1
    if stop<1:raise ValueError((n+context,span))
    t=np.empty((m,n+1),dtype=np.int64)
    t[:,0]=0
    np.cumsum(w,axis=1,dtype=np.int64,out=t[:,1:])
    scores=t[:,span-context:span-context+stop]-t[:,:stop]
    best=scores.argmax(axis=1)
    q=np.arange(m)
    return t[:,-1],scores[q,best],best,t[q,best+2*span-context]-t[q,best+span]


def seed(kind,rule,part):
    return SEED+100*(kind=='word')+10*(rule=='blocks')+part


def block_keys(channels,rng):
    offsets=sorted({k//BLOCK for col in channels for k,_,_ in col})
    a=np.arange(len(offsets),dtype=np.int16)
    key=rng.permuted(np.broadcast_to(a,(N,len(a))),axis=1)
    key[0]=a
    return key,{b:i for i,b in enumerate(offsets)}


def orders(kind,rule,part,channels,nmax=N):
    rng=np.random.default_rng(seed(kind,rule,part))
    if rule=='blocks':
        keys,offsets=block_keys(channels,rng)
        for x in channels:
            gx=[offsets[j//BLOCK] for j,_,_ in x]
            yield np.argsort(keys[:nmax,gx],axis=1,kind='stable').astype(np.int16)
    else:
        for x in channels:
            t=np.arange(len(x),dtype=np.int16)
            o=rng.permuted(np.broadcast_to(t,(N,len(x))),axis=1)
            o[0]=t
            yield o[:nmax]


def test(models,kind,part,rule,streams,witness,detail,agg):
    size=WIDTH[kind]
    d=2 if kind=='letter' else 1
    whole=np.zeros((N,K))
    loc=np.zeros((N,K),dtype=np.int64)
    start=np.zeros((N,K),dtype=np.int64)
    rest=np.zeros((N,K),dtype=np.int64)
    by=[]
    base=dict(copy=witness,read=kind,portion=('body','return')[part],null=rule)
    for j,perm in enumerate(orders(kind,rule,part,streams)):
        x=streams[j]
        v=[t for _,_,t in x]
        n=len(v)
        assert np.array_equal(perm[0],np.arange(n))
        score=models.scorer(kind,v)
        raw=models.direct(kind,v)
        assert np.array_equal(score(perm[:1])[0],raw)
        same=[i for i in range(n-1) if x[i+1][1]-x[i][1]==1] if d==1 else []
        for a in range(0,N,500):
            s=slice(a,a+500)
            z=score(perm[s])
            if part==0:
                w,f,u,c=sums(z,size,d)
                whole[s,j]=w/((n-d)*M)
                loc[s,j]=f
                start[s,j]=u
                rest[s,j]=c
            else:whole[s,j]=z.mean(axis=1)/M
        by.append(dict(**base,channel=j+1,units=n,adjacent=len(same) if d==1 else '',
                       apart_mean=round(float(np.delete(raw,same).mean()/M),8) if d==1 else '',
                       mean=round(float(whole[0,j]),8),null_mean=round(float(whole[1:,j].mean()),8),
                       p=float((whole[:,j]>=whole[0,j]).mean()),
                       best=int(loc[0,j]) if part==0 else '',begin=int(start[0,j]+1) if part==0 else '',
                       follow=int(rest[0,j]) if part==0 else ''))
    mu=whole.mean(axis=0)
    sd=whole.std(axis=0)
    z=(whole-mu)/np.where(sd>1e-12,sd,1)
    z[:,sd<=1e-12]=0
    q=np.arange(N)
    high=z.max(axis=1)
    for j,row in enumerate(by):
        row.update(z=round(float(z[0,j]),7),p19=float((high>=z[0,j]).mean()))
    detail.extend(by)
    best=int(z[0].argmax())
    agg.append(dict(**base,test='whole',win=best+1,begin='',score=round(float(high[0]),7),
                    tail=float((high>=high[0]).mean()),following='',tail_follow=''))
    if part:return by,None
    arg=loc.argmax(axis=1)
    m=loc[q,arg]
    j=int(arg[0])
    nxt=rest[q,arg]
    agg.append(dict(**base,test='local',win=j+1,begin=int(start[0,j]+1),score=int(m[0]),
                    tail=float((m>=m[0]).mean()),following=int(nxt[0]),
                    tail_follow=float((nxt>=nxt[0]).mean())))
    return by,dict(maxima=m,top=arg,starts=start[q,arg],local=loc[0].copy(),whole=best)


def plants(raw):
    winners={}
    for r in read(raw/'records.csv'):
        if r['panel']!='BH' or r['family']==PIN:continue
        key=r['family']
        t=(-int(r['words']),r['pin'],r['lang'])
        winners[key]=min(t,winners.get(key,t))
    rng=random.Random(SEED)
    selected={}
    for lg in ['ar','fa']:
        options=sorted(h for n,h,l in winners.values() if l==lg and n<=-60)
        for h in rng.sample(options,50):selected[h]=lg
    corpus=defaultdict(list)
    for l in (raw/'forms.tsv').open():
        if l[:7] in selected:
            h,_,*w=l.split()
            corpus[h].extend(map(fold,w))
    assert len(corpus)==100
    return [(h,lg,corpus[h]) for h,lg in sorted(selected.items())]


def insertion(kind,streams,probes,models,trials,out):
    n=WIDTH[kind]
    d=1+(kind=='letter')
    rng=random.Random(seed(kind,'free',5))
    for h,lg,w in probes:
        source=w if kind=='word' else ''.join(w)
        j=rng.randrange(K)
        a=rng.randrange(len(source)-n*2+1)
        v=[t for k,i,t in streams[j]]
        i=rng.randrange(len(v)-n*2+1)
        v[i:i+2*n]=source[a:a+2*n]
        assert list(source[a:a+2*n])==v[i:i+2*n]
        raw=models.direct(kind,v)
        _,peak,at,_=sums(raw[None,:],n,d)
        val=int(peak[0])
        scor=trials['free']['local'].copy()
        scor[j]=val
        which=int(scor.argmax())
        k=int(at[0])
        touch=max(0,min(k+n,i+2*n)-max(i,k)) if which==j else 0
        tails={key:float((1+sum(r['maxima'][1:]>=scor[which]))/N) for key,r in trials.items()}
        found=int(2*touch>=n)
        out.append(dict(read=kind,lang=lg,id=h,source_start=a+1,channel=j+1,start=i+1,
                        best_channel=which+1,best_within=k+1,covered=touch,found=found,
                        p_free=tails['free'],p_blocks=tails['blocks'],
                        significant=int(max(tails.values())<=Q),both=int(found and max(tails.values())<=Q)))


def fixtures():
    t,more=layout(['العلم','سبب','رقي','العالم','يا','رب','العالمين'],5,'letter')
    assert ''.join(x[2] for s in (t,more) for x in sorted(sum(s,[])))=='العلمسببرقيالعالمياربالعالمين'
    x,y=layout(['ا'*18,'ب','ج'*18,'د','ه'],3,'word')
    assert x[18][0]==(18,2,'ب') and y[18][0]==(37,4,'د') and y[0][0]==(38,5,'ه')
    for d in (1,2):
        a=np.array([[1,2,3,4,5,6,7,8,9][:10-d]],dtype=int)
        u,v,w,z=sums(a,4,d)
        assert w[0]==2 and v[0]==sum(a[0,2:6-d]) and z[0]==sum(a[0,6:10-d])
    y=layout(['ه']*197,196,'word')[0]
    t=next(orders('word','blocks',0,y,2))
    assert sorted(t[1])==list(range(11))
    for i in range(2):assert list(t[i][(t[i]//5)==1])==list(range(5,10))


def diagnostics(witness,words,cut,stats):
    for a,b in [('body',words[:cut]),('return',words[cut:])]:
        start=0 if a=='body' else len(''.join(words[:cut]))
        n=len(''.join(b))
        skip=sum(map(len,words[:5]))
        q=sum(t.startswith('و') and len(t)>1 for t in b)
        same=sum(len(t)==1 or not t.startswith('و') for t in b)
        stats.append(dict(copy=witness,part=a,n=len(b),letters=n,
                          start_column=start%K+1,end_column=(start+n-1)%K+1,
                          skip_invocation=skip,skipped_start=(start-skip)%K+1 if a=='return' else 1,
                          split_initial_waw=q,words_after_split=len(b)+q,same_words=same))


def main(raw,prep,out,private=None):
    fixtures()
    src=sample(raw,prep)
    models=Models(raw)
    probes=plants(raw)
    stats=[]
    detail=[]
    agg=[]
    adds=[]
    checks=[]
    for w,(words,cut) in src.items():
        diagnostics(w,words,cut,stats)
        for kind in WIDTH:
            bodies=layout(words,cut,kind)
            trials={}
            for part,bins in enumerate(bodies):
                if private:save_streams(private,w,kind,part,bins)
                for rule in ('free','blocks'):
                    result,t=test(models,kind,part,rule,bins,w,detail,agg)
                    if not part:
                        trials[rule]=t
                        print(w,kind,rule,agg[-2]['tail'],agg[-1]['tail'],flush=True)
                    else:
                        trial=trials[rule]
                        for scope,col in (('local',int(trial['top'][0])),('whole',trial['whole'])):
                            checks.append(dict(copy=w,read=kind,null=rule,test=scope,channel=col+1,
                                               tail=result[col]['p'],p19=result[col]['p19']))
            assert np.array_equal(trials['free']['local'],trials['blocks']['local'])
            if w=='PI':
                insertion(kind,bodies[0],probes,models,trials,adds)
                if private:save_choices(private,kind,bodies,trials)
    out.mkdir(exist_ok=True,parents=True)
    for file,table in [('scale',stats),('streams',detail),('tests',agg),('plants',adds),('return',checks)]:
        write(out/(file+'.csv'),' '.join(table[0]),table)


def display(kind,units):
    return (' ' if kind=='word' else '').join(units)


def save_streams(private,w,kind,p,bins):
    private.mkdir(parents=True,exist_ok=True)
    f=private/f'{w}-{kind}-{p}.txt'
    with f.open('w') as r:
        for i,b in enumerate(bins,1):
            print(i,display(kind,[u for _,_,u in b]),file=r)


def save_choices(private,kind,bodies,trials):
    # Fixed controls one and two. Rank only the left part and preserve the rest.
    n=WIDTH[kind]
    with (private/f'choices-{kind}.txt').open('w') as r:
        for rule,t in trials.items():
            got=list(orders(kind,rule,0,bodies[0],3))
            for b in range(3):
                channel=int(t['top'][b])
                a=int(t['starts'][b])
                u=[bodies[0][channel][i][2] for i in got[channel][b]]
                print(rule,b,channel+1,a+1,display(kind,u[a:a+n]),'|',display(kind,u[a+n:a+2*n]),file=r)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
