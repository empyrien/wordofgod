"""Reference comparisons for insertion_eval.cpp and common scoring helpers."""
from collections import Counter,defaultdict
from functools import cache
import numpy as np
from page_words import Path,sys,write,read,letters,subprocess
from insertions import train
from insertion_roles import role


def inputs(raw,out):
    all_rows=read(out/'insertion-sites.csv')
    work={r['pin']:r for r in read(raw/'records.csv')}
    banned={work[r[k]]['family']for r in all_rows for k in ('long','short')}|{'BH08436','BH02402'}
    meta={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    allowed={}
    for h,r in sorted(work.items()):
        f=r['family']
        if f in banned or not h.startswith('BH') or r['lang']!='ar' or meta[h]!='Ara':continue
        allowed.setdefault(f,h)
    selected=set(allowed.values())
    norm=cache(letters)
    texts=defaultdict(list)
    for s in (raw/'forms.tsv').open():
        if s[:7]not in selected:continue
        h,p,*w=s.split()
        texts[h].extend(a for word in w if(a:=norm(word)))
    fit=[];donor=[]
    for h,x in sorted(texts.items()):
        if x:(fit if len(x)<700 else donor).append(x)
    print('training, donor',len(fit),sum(map(len,fit)),len(donor),sum(map(len,donor)),flush=True)
    return all_rows,fit,donor


def positions(rows,arm):
    z=[r for r in rows if r['lang']=='Ara' and r['order']==arm and r['linked']=='1' and r['reserved']=='0']
    assert len(z)=={'short':572,'long':492}[arm]
    return z,[(i,i+1)for i in range(len(z)-1)if z[i]['volume']==z[i+1]['volume']]


def encode(x):
    return str(len(x))+' '+' '.join(map(str,x))+'\n'


def pools(keys):
    groups=defaultdict(list)
    for i,k in enumerate(keys):groups[k].append(i)
    return [np.array(z,dtype=np.int32)for z in groups.values()]


class Eval:
    def __init__(self,prog,fit,extra,exclude=100):
        counter=Counter(w for x in fit for w in x)
        self.lookup={w:i for i,(w,_)in enumerate(counter.most_common())}
        for x in extra:
            for w in x:self.lookup.setdefault(w,len(self.lookup))
        pp=subprocess.Popen([str(prog.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.pp=pp
        pp.stdin.write(f'{len(self.lookup)} {len(fit)} {exclude}\n')
        for x in fit:pp.stdin.write(encode([self.lookup[w]for w in x]))

    def send(self,x,d,seams,perm,flips):
        n=len(x);draws=len(perm)
        assert perm.shape==flips.shape==(draws,n) and n==len(d)
        text=[f'{n} {len(seams)} {draws}\n']
        for a in (x,d):text.extend(encode(k)for k in a)
        text.extend(f'{i} {j}\n'for i,j in seams)
        stream=self.pp.stdin
        stream.writelines(text)
        # Short lines and plain integers keep the comparison binary portable.
        batch=np.stack([perm,flips],axis=1).reshape(-1,n)
        for k in range(0,len(batch),500):
            stream.write(' '.join(map(str,batch[k:k+500].ravel().tolist()))+'\n')
        stream.flush()
        line=self.pp.stdout.readline().split()
        assert len(line)==4+2*len(seams)
        a,b=map(float,line[:2]);u,v=map(int,line[2:4])
        single=np.array(line[4:],float).reshape(-1,2)
        assert np.allclose(single.sum(axis=0),[a,b])
        return (a,b,u,v),single

    def close(self):
        self.pp.stdin.close()
        assert not self.pp.wait()
        self.pp.stdout.close()


def draws(groups,n,rng,k):
    order=np.empty((k,n),dtype=np.int32)
    for pool in groups:
        order[:,pool]=rng.permuted(np.broadcast_to(pool,(k,len(pool))),axis=1)
    flip=rng.integers(0,2,(k,n),dtype=np.int32)
    return order,flip


def test(prog,fit,donor):
    # Compare a small, real, disjoint training subset with the original formula.
    part=fit[:53]
    ref=train(part)
    ev=Eval(prog,part,donor[:1])
    u=donor[0]
    x=[tuple(u[k:k+19])for k in range(0,190,19)]
    y=[tuple(u[k:k+19])for k in range(190,380,19)]
    paths=list(zip(range(9),range(1,10)))
    seq,swap=draws(pools([i%2 for i in range(10)]),10,np.random.default_rng(98235),39)
    encode_all=lambda z:[[ev.lookup[w]for w in a]for a in z]
    (a,b,h,j),check=ev.send(encode_all(x),encode_all(y),paths,seq,swap)
    ev.close()
    orig=lambda t:sum(ref(t[i],t[l])for i,l in paths)
    aa,bb=orig(x),orig(y)
    assert np.max(abs(check-np.array([[ref(x[i],x[l]),ref(y[i],y[l])]for i,l in paths])))<1e-10
    assert max(abs(a-aa),abs(b-bb))<1e-10
    assert sum(orig([x[k]for k in q])>=aa-1e-9 for q in seq)==h
    refcount=0
    for q in swap:
        z,w=zip(*[(t,s)if r else (s,t)for s,t,r in zip(x,y,q)])
        refcount+=orig(z)-orig(w)>=aa-bb-1e-9
    assert refcount==j
