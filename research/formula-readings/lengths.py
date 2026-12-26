"""Compare two independent length measurements on the known eight runs.
python3 -B lengths.py RAW OUT
"""
import sys,csv
from itertools import permutations,product
from pathlib import Path
import numpy as np
from red import RUNS,inventory,write

PI='ABCDEFGH'
PRINT='GACEBDFH'


def midrank(a):
    # Midranks, including repeated ties. Handles nonunique starts.
    z=np.asarray(a)
    s=np.sort(z)
    return (np.searchsorted(s,z)+np.searchsorted(s,z,side='right')+1)/2


def standard(x):
    a=midrank(x)
    b=a-a.mean()
    norm=np.linalg.norm(b)
    return b/norm if norm>0 else None


def rank(x,y):
    a,b=standard(x),standard(y)
    return None if a is None or b is None else float(a@b)


def rectangles(out):
    rows=[]
    for n in (8,6):
        for a in range(9-n):
            segment=PI[a:a+n]
            for i in range(9-n):
                target=PRINT[i:i+n]
                if set(segment)!=set(target):continue
                for h in range(2,n):
                    if n%h:continue
                    w=n//h
                    for flipcol,fliprow in product([0,1],repeat=2):
                        grid=np.array(list(segment)).reshape(h,w)
                        if fliprow:grid=grid[::-1,:]
                        if flipcol:grid=grid[:,::-1]
                        order=''.join(grid.T.ravel())
                        rows.append(dict(size=n,pi=segment,print=target,h=h,w=w,
                           flip_columns=flipcol,flip_rows=fliprow,order=order,match=int(order==target)))
    write(out/'red-grids.csv',rows)
    print('grids',[(r['pi'],r['order'])for r in rows if r['match']])


def place(values,k):
    best=np.min(values)
    q=values[k]
    return dict(value=round(float(q),7),rank=1+int((values<q-1e-9).sum()),
                ties=int((np.abs(values-q)<1e-9).sum()),first=round(float(best),7))


def whole(pi,pages,out):
    paths=[''.join(p)for p in permutations(PI)]
    rows=[]
    largest=sorted(range(46,310),key=lambda i:(-pi[i-1],i))[:2]
    print('two long units',largest)
    for drop in [False,True]:
        # Exclude units 24-25 of the print from both vectors by identity,
        # even as their block moves. Repeat omitting the longest two.
        skip={147+23,147+24}
        if drop:skip.update(largest)
        blocks={};index={}
        for g,(a,b,m)in RUNS.items():
            blocks[g]=[i for i in range(a,b+1) if i not in skip]
            for i in blocks[g]:index[i]=m+i-a
        indices=[i for g in PRINT for i in blocks[g]]
        target=[pages[index[i]-1]for i in indices]
        assert list(map(lambda r:int(r['red']),target))==sorted(index.values())
        mat=np.array([[i-1 for g in order for i in blocks[g]]for order in paths],np.int16)
        x=pi[mat]
        xrank=np.zeros(len(pi))
        xrank[mat[0]]=standard(x[0])
        for typ in ['body_rows','span']:
            y=np.array([int(q[typ])for q in target])
            for method in ['mean_error','rank_correlation']:
                if method=='mean_error':
                    val=abs(x-50*y).mean(axis=1)
                else:val=-(xrank[mat]@standard(y))
                for p in (PRINT,PI):
                    info=place(val,paths.index(p))
                    if method=='rank_correlation':
                        for k in ('value','first'):info[k]=-info[k]
                    rows.append(dict(drop_long=int(drop),n=x.shape[1],lines=typ,measure=method,
                                order=p,best=paths[np.argmin(val)],**info))
    write(out/'red-order-by-length.csv',rows)
    print('print ranks',[r['rank']for r in rows if r['order']==PRINT])


def independent(pi,pages,out):
    rows=[]
    for g in PRINT:
        first,last,m=RUNS[g];n=last-first+1
        ok=[j for j in range(n) if m+j not in (24,25)]
        for kind in ['body_rows','span']:
            y=np.array([int(pages[m-1+j][kind]) for j in ok])
            among=[]
            for start in range(1,len(pi)-n+2):
                x=pi[start-1:start-1+n][ok]
                err=float(abs(x-50*y).mean())
                rho=rank(x,y)
                among.append((start,err,rho))
            for k,method in enumerate(['mean_error','rank_correlation'],1):
                space=[x for x in among if x[k] is not None]
                if not space:continue
                sign=1 if k==1 else -1
                vals=np.array([sign*z[k]for z in space])
                target=[j for j,r in enumerate(space)if r[0]==first]
                if target:
                    info=place(vals,target[0])
                    if k==2:
                        for field in ['value','first']:info[field]=-info[field]
                else:info=dict(value='',rank='',ties=0,first=float(sign*min(vals)))
                best=space[int(np.argmin(vals))][0]
                rows.append(dict(group=g,n=n,measured=len(y),lines=kind,measure=method,
                            known=first,candidates=len(vals),best=best,**info,
                            best_other=round(float(sign*min(vals[j] for j,t in enumerate(space)if t[0]!=first)),7)))
    write(out/'red-start-by-length.csv',rows)
    print('separate starts',[(r['group'],r['rank'],r['best'])for r in rows
         if r['lines']=='body_rows' and r['measure']=='mean_error'])


def run(raw,out):
    pages=list(csv.DictReader((out/'red-places.csv').open()))
    pi=np.array([len(s) for a,b,s in inventory(raw)])
    rectangles(out)
    whole(pi,pages,out)
    independent(pi,pages,out)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
