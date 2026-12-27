"""Match alternative values to word types or to letters. No follower scoring.
python3 -B maps.py RAW PRIVATE OUT
"""
import sys,csv,random,math
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import numpy as np
from scope import alphabet,save
from assign import ALPHA,ALIAS,WEIGHTS

COUNT=2000

def read(raw,tmp):
    a=np.load(tmp/'corpus.npz')
    with (tmp/'catalogue.csv').open()as file:
        d=[(r['pin'],r['side'],r['family'],r['language'],int(r['s']),int(r['t']))for r in csv.DictReader(file)]
    v,f=alphabet(raw)
    return v,f,a['w'],a['b'],a['end'],d

def make_blocks(f,v,w,end,d):
    bits=np.zeros(len(w),dtype='i1')
    for pin,side,k,lang,s,t in d:
        if side=='BH':bits[s:t]=1
        if side=='train':bits[s:t]=2
    occ=np.bincount(w[bits==1],minlength=len(f))
    z=np.flatnonzero((bits==2)&~end)
    article=np.array([x.startswith('ال')for x in f],dtype='i1')
    conjunction=np.array([x.startswith(('و','ف'))for x in f],dtype='i1')
    def freq(flag):
        return np.bincount(w[z],weights=flag[w[z+1]],minlength=len(f)).astype('i8')
    left=np.bincount(w[z],minlength=len(f))
    art=freq(article);con=freq(conjunction)
    classes=defaultdict(list)
    for i,x in enumerate(f):
        if v[i]>0:classes[''.join(sorted(x.translate(ALIAS)))].append(i)
    bins=defaultdict(list)
    for form,ids in classes.items():
        count=int(occ[ids].sum())
        if not count:continue
        assert len(set(v[i]for i in ids))==1
        denom=max(1,int(left[ids].sum()))
        bins[min(9,len(form))].append((count.bit_length()-1,art[ids].sum()/denom,
                                      con[ids].sum()/denom,form))
    blocks=[];size=[]
    for m in sorted(bins):
        names=[r[-1]for r in sorted(bins[m])]
        sub=[names[i:i+24]for i in range(0,len(names),24)]
        if len(sub)>1 and len(sub[-1])<12:sub[-2:]=[sub[-2]+sub[-1]]
        for names in sub:
            ch=[classes[n] for n in names]
            blocks.append(ch)
        size.append(dict(length=m,bags=len(bins[m]),blocks=len(sub),
                         smallest=min(map(len,sub)),largest=max(map(len,sub))))
    return blocks,size

def type_maps(v,f,w,end,d,out):
    blocks,report=make_blocks(f,v,w,end,d)
    save(out/'blocks.csv',report)
    gid=np.full(len(f),-1,'i')
    original=[]
    batches=defaultdict(list)
    for block in blocks:
        a=len(original)
        for ids in block:
            gid[ids]=len(original)
            original.append(v[ids[0]])
        batches[len(block)].append(a)
    weight=np.asarray(original+[0],dtype='<u2')
    ix=[np.array(pos)[:,None]+np.arange(length) for length,pos in sorted(batches.items())]
    rng=np.random.Generator(np.random.PCG64(2708183))
    seen=set()
    while len(seen)<COUNT:
        x=weight.copy()
        if seen:
            for a in ix:x[a]=rng.permuted(weight[a],axis=1)
        key=sha256(x.tobytes()).digest()
        if key in seen:continue
        seen.add(key)
        yield x[gid]

def fixed_codes():
    info=list(csv.DictReader((Path(__file__).resolve().parents[1]/'value-followers'/'data'/'assignment-groups.csv').open()))
    top={r['letter']for r in sorted(info,key=lambda r:-int(r['count']))[:8]}
    ix=[i for i,c in enumerate(ALPHA)if c not in top and WEIGHTS[i]<=361]
    sets=[[i for i in ix if WEIGHTS[i]<10],[i for i in ix if WEIGHTS[i]>=10]]
    assert math.prod(math.factorial(len(s))for s in sets)>=COUNT
    rng=random.Random(27184409)
    seen=set()
    while len(seen)<COUNT:
        x=WEIGHTS.copy()
        if seen:
            for group in sets:
                for i,j in zip(group,rng.sample(group,len(group))):x[i]=WEIGHTS[j]
        if tuple(x) in seen:continue
        seen.add(tuple(x))
        yield x

def letter_maps(v,f):
    loc={c:i for i,c in enumerate(ALPHA)}
    valid=np.flatnonzero(np.array(v)>0)
    assert max(map(len,f))*1000<65536
    letters=np.zeros((len(f),len(ALPHA)),dtype='<u2')
    for a in valid:
        for c in f[a].translate(ALIAS):letters[a,loc[c]]+=1
    for weights in fixed_codes():
        yield letters@np.array(weights,dtype='<u2')

def main(raw,tmp,out):
    v,f,w,b,end,d=read(raw,tmp)
    # An admissible window must have at least 12 gaps >=30, 11 other gaps >=1
    # plus the first marker and the final follower.
    works=[(j,s,t)for j,(p,side,k,lang,s,t)in enumerate(d)if side=='BH'and t-s>=373]
    assert len(works)>0
    selected=np.unique(np.concatenate([w[s:t]for j,s,t in works]))
    labels=[]
    with (tmp/'dimensions.txt').open('w')as meta:
        print(len(f),len(w),len(works),COUNT,file=meta)
        for item in works:print(*item,file=meta)
    w.astype('<u4').tofile(tmp/'source.u32')
    end.astype('u1').tofile(tmp/'end.u8')
    for kind,recipe in [('words',type_maps(v,f,w,end,d,out)),('letters',letter_maps(v,f))]:
        seen=set()
        with (tmp/f'{kind}.u16').open('wb')as output:
            for k,a in enumerate(recipe):
                if k==0:assert np.array_equal(a[selected],np.maximum(0,np.array(v)[selected]))
                digest=sha256(a[selected].tobytes()).hexdigest()
                assert digest not in seen
                seen.add(digest)
                labels.append(dict(family=kind,map=k,sha256=digest))
                output.write(a.tobytes())
                if (k+1)%500==0:print(kind,k+1,flush=True)
    assert len(labels)==COUNT*2 and labels[0]['sha256']==labels[COUNT]['sha256']
    save(out/'maps.csv',labels)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
