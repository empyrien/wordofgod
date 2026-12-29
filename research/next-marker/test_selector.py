"""A deterministic two-work example verifying the walk and the controls."""
import numpy as np
from types import SimpleNamespace as NS
from pathlib import Path
import sys
import selector as m
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nineteen-rivers'))
from equals import value


def test():
    assert [value(t) for t in ('باب','بهاء','واحد','ة','ء','كلشيء')]==[5,9,19,5,1,361]
    # A marker before another marker is not eligible. A paragraph break stops a pair.
    w='باب الف باب بهاء نون واحد نور باب بيت بهاء في واحد نون'.split()
    assert all(value(t) not in m.GROUNDED for t in w[1:2]+w[4::2])
    data=[('BH00001','a','ar',[(1,w),(2,['باب']),(3,['بعد'])]),
          ('BH00002','b','ar',[(1,['باب','بيت','واحد','نور'])])]
    T=m.load(data,value)
    N=m.nodes(T,m.GROUNDED,T.auth==0)
    assert N.p.tolist()==[0,3,5,7,9,11,15,17]
    assert N.first==[0,6]
    # One class selects 9, one selects 19.
    ix={t:i for i,t in enumerate(T.words)}
    cls=np.zeros(m.V,int)
    for w in ['نون','بيت']:cls[T.rid[ix[w]]]=1
    G=NS(cls=cls)
    path,a,b=m.read(T,G,N,N.y,np.array([1,2]))
    assert path.tolist()==[0,1,2,4,6,7],path
    assert a.tolist()==[0,1,2,6] and b.tolist()==[1,2,4,7]
    # Follower words move only between instances of a single spelling within a work.
    r=np.random.default_rng(11)
    for _ in range(20):
        z=N.draw(r)
        assert np.array_equal(np.sort(z),np.arange(N.n))
        assert np.array_equal(N.wk[z],N.wk)
        assert np.array_equal(T.tok[N.p[z]],T.tok[N.p])
    assert list(N.swap(1))==[3,4,5,0,1,2,6,7]
    print('walk, adjacency, word values, rotations and boundaries passed')


if __name__=='__main__':test()
