"""Nearest examples, without proposing any changes to the sources."""
from pathlib import Path
from collections import Counter
from itertools import product
import subprocess,sys
from reverse import rawbook,coord,load,save,string,PAIRFILE,picks,wanted


def lev(a,b):
    prev=list(range(len(a)+1))
    for i,y in enumerate(b,1):
        zs=[i]
        for j,x in enumerate(a):
            zs.append(min(prev[j]+int(x!=y),prev[j+1]+1,zs[-1]+1))
        prev=zs
    return prev[-1]


def compare(texts,patterns,engine,work,jobs):
    for name,db in (("source",texts),("pattern",patterns)):
        with (work/name).open("w")as f:
            for k in sorted(db):print(k,*db[k],file=f)
    subprocess.run([engine,work/"source",work/"pattern",work/"out",str(jobs)],check=True)
    return load(work/"out")


def test(engine,work):
    checks=0
    for n in range(1,5):
        patterns={str(i):p for i,p in enumerate(product((1,2,3),repeat=n))}
        # Include two collections with many repeated windows, and one where all values differ.
        for db in (dict(aa=[1,1,0,2,2,1,3,1,2],bb=[2,3,1,1,2],cc=[0,1,1,0,0]),
                   dict(aa=[2,1,1,2,2,1,2,3,2],bb=[1,2,3,1,2,3]),
                   dict(aa=[8,8,8,8,8,8],bb=[8,8,8,8])):
            rows=compare(db,patterns,engine,work,3)
            assert rows==compare(db,patterns,engine,work,1)
            for row in rows:
                p=patterns[row["label"]]
                possibilities=[]
                for k,v in sorted(db.items()):
                    for i in range(1,len(v)+1):
                        opts=[]
                        for j in range(i):
                            q=v[j:i]
                            if 0 in q:continue
                            if row["method"]=="any":opts.append(lev(p,q))
                            elif len(q)==n:opts.append(sum(a!=b for a,b in zip(q,p)))
                        if opts:possibilities.append((min(opts),k,i))
                d,src,end=min(possibilities)
                assert src==row["source"] and end==int(row["end"]) and d==int(row["minimum"])
                assert int(row["tied_ends"])==sum(x[0]==d for x in possibilities)
                checks+=1
    print("Independent toy comparisons",checks,flush=True)


def main(root,engine,work,dest):
    work.mkdir()
    test(engine,work)
    patterns={lab:list(wanted(p,"sum"))for lab,p in picks(load(PAIRFILE))}
    db={k:v for k,f,ends,w,v in rawbook(root)}
    assert len(db)==12311 and len(patterns)==100
    rows=compare(db,patterns,engine,work,4)
    seek={r["source"]for r in rows}
    places={k:(ends,w)for k,f,ends,w,v in rawbook(root) if k in seek}
    report=[]
    for row in rows:
        p=patterns[row["label"]]
        v=db[row["source"]]
        last=int(row["end"])
        target=int(row["minimum"])
        # Lengths differing by more than the minimum cannot tie.
        m=len(p)
        if row["method"]=="equal":
            size=m
            assert sum(x!=y for x,y in zip(p,v[last-m:last]))==target
        else:
            size=next(t for t in range(max(m-target,1),min(last,m+target)+1)
                if 0 not in v[last-t:last] and lev(p,v[last-t:last])==target)
        assert size<=last and min(v[last-size:last])>0
        ends,w=places[row["source"]]
        para,word,_=coord(w,ends,last-size,False)
        report.append(dict(**row,required=m,start=last-size+1,paragraph=para,word=word,
                           desired=string(p),example=string(v[last-size:last])))
    dest.mkdir()
    save(dest/"nearest.csv",report)
    for arm in ("e","c"):
        for m in ("equal","any"):
            z=[t for t in report if t["label"][-1]==arm and t["method"]==m]
            best=min(int(t["minimum"])for t in z)
            print(arm,m,sorted(Counter(int(t["minimum"])for t in z).items()))
            print("nearest",[(t["label"],t["source"],t["start"])for t in z if int(t["minimum"])==best][:6])


if __name__=="__main__":main(*[Path(p).resolve()for p in sys.argv[1:]])
