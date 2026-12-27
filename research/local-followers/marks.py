"""Check exact position stability. python3 -B marks.py RAW OUT"""
from pathlib import Path
import csv,sys
from collections import Counter
from itertools import pairwise
import numpy as np
from scope import alphabet,assemble,intervals,save

def windows(v,w,meta,end):
    ans={}
    for pin,side,k,l,s,t in meta:
        if side!='BH':continue
        for n,z in intervals(v,w,s,t,end):
            if len(z)<24:continue
            ok=[bool(j-i>=30 and w[i]!=w[j])for i,j in pairwise(z)]
            for j in range(len(z)-23):
                if sum(ok[j:j+15])<12:continue
                hits=tuple(i-s+1 for i in z[j:j+24])
                assert (pin,hits) not in ans
                ans[pin,hits]=int(n)
    return ans

def main(raw,out):
    meta,w,b=assemble(raw)
    v,f=alphabet(raw)
    end=np.zeros(len(w),bool);end[b-1]=True
    omit=np.array([s.count(chr(0x674))for s in f],dtype='i')
    strict=windows(v,w,meta,end)
    other=windows(np.asarray(v,dtype='i')-omit,w,meta,end)
    assert len(strict)==3014
    nwords=sum(int((omit[w[s:t]]>0).sum())for p,q,k,l,s,t in meta if q=='BH')
    def group(d,n,num):
        return Counter((p,z[:n],x if num else 0)for (p,z),x in d.items())
    rows=[]
    for n in [16,24]:
        for num in [False,True]:
            a=group(strict,n,num);c=group(other,n,num)
            assert max(a.values())==max(c.values())==1
            common=len(set(a)&set(c))
            rows.append(dict(length=n,same_number=int(num),affected_tokens=nwords,
                       original=len(a),alternate=len(c),shared=common,lost=len(a)-common,gained=len(c)-common))
    save(out/'marks.csv',rows)
    table=[]
    for r in csv.DictReader((out/'primary'/'selected.csv').open()):
        if r['map']!='0':continue
        p,i,val=r['work'],int(r['start']),int(r['number'])
        [(pin,z)]=[k for k,v in strict.items()if v==val and k[0]==p and k[1][0]==i]
        cand=[(x,m)for (q,x),m in other.items()if q==p and x[0]==i]
        assert len(cand)<=1
        x,m=cand[0] if cand else ((),0)
        common=next((i for i,(a,b) in enumerate(zip(z,x))if a!=b),len(x))
        table.append(dict(rank=r['rank'],work=p,start=i,number=val,remaining=int(bool(x)),
                     new_number=m or '',initial_same=common,positions=' '.join(map(str,z)),
                     after=' '.join(map(str,x))))
    assert len(table)==5
    save(out/'marks-leaders.csv',table)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
