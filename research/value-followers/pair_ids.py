"""Enumerate unordered *follower* pairs that require a score, without reading word forms."""
from pathlib import Path
import sys
import numpy as np
from hashlib import sha256

MASK=(1<<18)-1

def slices(tmp):
    data=np.loadtxt(tmp/'offsets.csv',skiprows=1,delimiter=',',dtype=np.int64)
    spans=np.memmap(tmp/'links.u32',dtype='<u4',mode='r').reshape(-1,2)
    assert data[-1,3]+data[-1,4]==len(spans)
    assert np.all(data[1:,3]==data[:-1,3]+data[:-1,4])
    return data,spans

def pairs(base,tmp,out):
    data,spans=slices(tmp)
    w=np.fromfile(base/'word.u32','<u4')
    other=np.memmap(base/'other.u32','<u4','r').reshape(-1,4)
    for lang,name in [(0,'ar'),(2,'fa')]:
        target=(data[:,1]//2==lang//2).repeat(data[:,4])
        assert len(target)==len(spans)
        u=np.zeros(0,'<u8')
        idx=0
        for a in range(0,len(spans),1800000):
            p=spans[a:a+1800000][target[a:a+1800000]]
            if not len(p):continue
            left,right=p.T
            x=np.vstack([w[left+1],w[other[left].T+1]])
            y=np.vstack([w[right+1],w[other[right].T+1]])
            small,large=np.minimum(x,y).astype('<u8'),np.maximum(x,y)
            # Include equal pairs. They must have zero score.
            keys=np.unique(((small<<18)|large).ravel())
            u=np.union1d(u,keys)
            idx+=len(p)
        u.tofile(out/f'unique-{name}.u64')
        print(tmp.name,name,idx,len(u),sha256(u.tobytes()).hexdigest(),flush=True)

if __name__=='__main__':
    root=Path(sys.argv[1])
    for p in (root,root/'fixed'):
        pairs(root,p,p)
    for name in ('ar','fa'):
        a,b=[np.fromfile(folder/f'unique-{name}.u64','<u8') for folder in (root,root/'fixed')]
        u=np.union1d(a,b)
        print(name,'total',len(u))
        u.tofile(root/f'pairs-{name}.u64')
