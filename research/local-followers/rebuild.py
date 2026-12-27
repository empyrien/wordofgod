"""Check the search and prepare pair frequencies without opening any ranked result."""
import numpy as np
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import sys,csv
from maps import read,COUNT,save

LANG=['ar','fa']
FAMILIES=['words','letters']
SHIFTS=np.arange(14,-1,-1,dtype='<u4')
def index(tmp,which):
    with (tmp/f'{which}-counts.csv').open()as file:
        x=[(int(r['map']),int(r['offset']),int(r['windows']),int(r['works']))
           for r in csv.DictReader(file)]
    a=np.memmap(tmp/f'{which}.loc',dtype='<u4',mode='r').reshape(-1,27)
    assert len(x)==COUNT and all(i==j for j,(i,*_)in enumerate(x))
    assert [o+n for _,o,n,_ in x]==[o for _,o,_,_ in x[1:]]+[len(a)]
    return x,a

def check(tmp,k,records,d,vals,w,end):
    ref=[]
    for m,(pin,side,f,lang,s,t) in enumerate(d):
        if side!='BH':continue
        pieces=defaultdict(list)
        # The end of a paragraph closes the run for the current value only.
        for i,x in enumerate(w[s:t].tolist(),s):
            v=vals[x]
            if not v:continue
            q=pieces[v]
            if end[i]:
                q.clear();continue
            q.append(i)
            if len(q)<24:continue
            if q[-9]-q[-24]<12*30+3:continue
            bits=0
            for a,b in zip(q[-24:-9],q[-23:-8]):
                bits=bits*2+int(b-a>=30 and w[a]!=w[b])
            if bits.bit_count()>=12:ref.append([m,v,bits,*q[-24:]])
    assert np.array_equal(np.asarray(ref),records)
    print('rebuild',k,len(records),flush=True)

def pack(r,w):
    z=w[r[:,3:19]+1]
    key=(z[:,:-1].astype('<u8')<<18)|z[:,1:].astype('<u8')
    valid=((r[:,2,None]>>SHIFTS)&1).astype(bool)
    return key,valid

def main(raw,tmp,out):
    v,f,w,b,end,d=read(raw,tmp)
    groups=[];u=np.zeros(0,'<u8');baseline=None
    for which in FAMILIES:
        x,a=index(tmp,which)
        roots=np.memmap(tmp/f'{which}.u16',dtype='<u2',mode='r').reshape(COUNT,len(v))
        for k in (0,37,1441):
            _,off,n,p=x[k]
            rows=a[off:off+n]
            if k==0:
                if baseline is None:baseline=rows.copy()
                assert np.array_equal(rows,baseline)
                assert n==3014 and p==len(np.unique(rows[:,0]))==114
            check(tmp,k,rows,d,roots[k].tolist(),w,end)
        for i in range(0,len(a),300000):
            r=a[i:i+300000]
            key,valid=pack(r,w)
            assert valid.sum(axis=1).min()>=12
            assert not end[r[:,3:]].any()
            sub=np.unique(key[valid])
            u=np.union1d(u,sub)
        sizes=[q[2]for q in x]
        groups.append(dict(comparison=which,reference=len(x),observed=sizes[0],
                           low=min(sizes),middle=np.median(sizes),high=max(sizes),
                           larger_or_equal=sum(z>=sizes[0]for z in sizes),
                           windows=sum(sizes),works=x[0][-1]))
    u.tofile(tmp/'pairs.u64')
    print('pairs',len(u),sha256(u.tobytes()).hexdigest(),flush=True)
    save(out/'exposures.csv',groups)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
