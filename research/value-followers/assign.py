"""Prepare grouped random letter values and fully matched comparison sites.
python3 -B assign.py RAW PRIVATE OUT
"""
import sys, csv
from pathlib import Path
from collections import Counter
from itertools import accumulate
from random import Random
import numpy as np
from coverage import digest, save, GROUPS
from long import dataset

ALPHA='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
ALIAS=str.maketrans('ءةپچژگؤئٴ','اهبجزكويا')
WEIGHTS=[(i%9+1)*10**(i//9)for i in range(28)]

def held(family):
    return int(digest(family)[:2],16)<51

def make_groups(f,w,info):
    counts=np.zeros(len(f),np.int64)
    for g,p,h,s,t in info:
        if g.startswith('AB') and not held(h):
            np.add.at(counts,w[s:t],1)
    freq=Counter()
    ends=Counter()
    for x in np.flatnonzero(counts):
        word=f[x].translate(ALIAS)
        for i,c in enumerate(word):
            freq[c]+=int(counts[x])
            if i in (0,len(word)-1):
                ends[c]+=int(counts[x])
    order=sorted(range(28),key=lambda i:(-freq[ALPHA[i]],i))
    panels=[]
    for part in (order[:14],order[14:]):
        part.sort(key=lambda i:(ends[ALPHA[i]]/freq[ALPHA[i]],i))
        panels.extend([part[:4],part[4:8],part[8:11],part[11:14]])
    assert sorted(i for p in panels for i in p)==list(range(28))
    rows=[dict(group=k+1,letter=ALPHA[i],count=freq[ALPHA[i]],ends=ends[ALPHA[i]],
               usual=WEIGHTS[i]) for k,p in enumerate(panels) for i in p]
    return panels,rows

def make_assignments(panels):
    keys=[tuple(WEIGHTS)]
    seen=set(keys)
    rng=Random(27047169)
    while len(keys)<1000:
        trial=list(WEIGHTS)
        for idx in panels:
            perm=idx.copy()
            rng.shuffle(perm)
            for a,b in zip(idx,perm):
                trial[a]=WEIGHTS[b]
        key=tuple(trial)
        if key not in seen:
            seen.add(key)
            keys.append(key)
    return np.array(keys,dtype='<u4')

def comparison(w,info,site):
    rng=np.random.Generator(np.random.PCG64(27100607))
    m=np.zeros((len(w),4),dtype='<u4')
    pin=np.zeros(len(w),np.int32)
    side=np.full(len(w),-1,np.int32)
    for j,(g,_,_,s,t) in enumerate(info):
        pin[s:t]=j
        if g in GROUPS:
            side[s:t]=GROUPS.index(g)
    for k,g in enumerate(GROUPS):
        # Stable sort makes the sites in a work a connected interval within a spelling.
        ix=np.flatnonzero((side==k)&site)
        ix=ix[np.argsort(w[ix],kind='stable')]
        def bounds(a):
            s=np.r_[0,np.flatnonzero(a[1:]!=a[:-1])+1,len(a)]
            widths=np.diff(s)
            return np.repeat(s[:-1],widths),np.repeat(s[1:],widths)
        lo,hi=bounds(w[ix])
        l,r=bounds(w[ix].astype(np.int64)*len(info)+pin[ix])
        u=rng.integers(0,(hi-lo-r+l)[:,None],size=(len(ix),4))
        u+=lo[:,None]
        u+=np.where(u>=l[:,None],(r-l)[:,None],0)
        y=ix[u]
        assert np.all(w[y]==w[ix,None])
        assert np.all(pin[y]!=pin[ix,None])
        assert np.all(side[y]==k) and np.all(site[y])
        m[ix]=y
    return m

def make(raw,tmp,out):
    vals,f,w,info,site,b=dataset(raw,tmp)
    panels,rows=make_groups(f,w,info)
    save(out/'assignment-groups.csv',rows)
    keys=make_assignments(panels)
    keys.tofile(tmp/'assign.u32')
    print('assignments',keys.shape,digest(keys.tobytes().hex()),flush=True)
    comparison(w,info,site).tofile(tmp/'other.u32')
    forms=[]
    chars={x:i+1 for i,x in enumerate(sorted(set(''.join(f))))}
    for n,t in enumerate(f):
        a=[ALPHA.find(c)for c in t.translate(ALIAS)]
        if vals[n]<0:a=[]
        else:
            assert min(a)>=0
            assert vals[n]==sum(WEIGHTS[j]for j in a)
        z=sorted(chars[c]for c in t)
        forms.append(' '.join(map(str,[len(z),*z,len(a),*a])))
    (tmp/'encoded-forms.txt').write_text(str(len(f))+'\n'+'\n'.join(forms)+'\n')
    w.astype('<u4').tofile(tmp/'word.u32')
    site.astype('u1').tofile(tmp/'site.u8')
    lines=[f'{GROUPS.index(g)} {s} {t}'for g,_,_,s,t in info if g in GROUPS]
    (tmp/'docs.txt').write_text(str(len(w))+' '+str(len(lines))+'\n'+'\n'.join(lines)+'\n')

if __name__=='__main__':
    make(*map(Path,sys.argv[1:]))
