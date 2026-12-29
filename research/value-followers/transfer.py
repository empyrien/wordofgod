"""Nominate on one side, score on the other. No optimization in the test group."""
from pathlib import Path
import numpy as np
import sys
from coverage import save, GROUPS

FIELDS='key side value offset links pairs works raw expected mean statistic drop_min'.split()
def tables(tmp):
    data=np.loadtxt(tmp/'tested.csv',skiprows=1,delimiter=',',dtype=np.float64)
    assert data.shape[1]==len(FIELDS)
    assert np.allclose(data[:,7]-data[:,8],data[:,9],atol=1e-12)
    assert np.allclose(data[:,9]*np.sqrt(data[:,5]),data[:,10],atol=1e-12)
    return data

def stats(data,g):
    begin=data[data[:,1]==g];end=data[data[:,1]==g+1]
    assert np.array_equal(begin[:,[0,2]],end[:,[0,2]])
    for k in range(1000):
        lo,hi=np.searchsorted(begin[:,0],[k,k+1])
        if hi<=lo:raise AssertionError(f'map {k} has no eligible candidate')
        yield k,begin[lo:hi],end[lo:hi]

def results(base):
    nominated=[];summary=[];kept=[]
    for group,name in ((0,'ar'),(2,'fa')):
        for family,t in (('grouped',base),('fixed',base/'fixed')):
            data=tables(t)
            scores=[]
            for k,src,dst in stats(data,group):
                best=np.argmax(src[:,10])
                a,b=src[best],dst[best]
                if k==0:
                    for r in (a,b):
                        kept.append(dict(language=name,side=GROUPS[int(r[1])],condition=family,
                                         **{FIELDS[i]:(int(r[i]) if i<7 else round(float(r[i]),9))
                                            for i in (2,4,5,6,7,8,9,10,11)}))
                scores.append(dict(assignment=k,condition=family,language=name,
                    values=len(src),chosen=int(a[2]),discover=float(a[10]),
                    transfer=float(b[10]),min_after_drop=float(b[11])))
            live=scores[0]
            tail=sum(r['transfer']>=live['transfer']for r in scores)
            n=len(scores)
            summary.append(dict(condition=family,language=name,
                eligible=live['values'],median_count=np.median([r['values']for r in scores]),
                coverage_rank=sum(r['values']>=live['values'] for r in scores),
                number=live['chosen'],discover=live['discover'],transfer=live['transfer'],
                min_after_drop=live['min_after_drop'],rank=tail,out_of=n,p=tail/n,
                passes_rank_and_sign=int(tail/n<=.005 and min(live['discover'],live['transfer'],live['min_after_drop'])>0)))
            nominated.extend(scores)
    return summary,nominated,kept

def main(tmp,out):
    summary,nominated,kept=results(tmp)
    for i in (0,2):
        assert all(summary[i][k]==summary[i+1][k] for k in ('number','discover','transfer','min_after_drop'))
    for name,rows in [('nominated',nominated),('detail',kept),('transfer',summary)]:
        save(out/(name+'.csv'),rows)
    print(*summary,sep='\n')

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
