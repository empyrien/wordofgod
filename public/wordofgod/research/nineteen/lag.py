"""Fixed positional comparison within complete blocks and record-level diagnostics."""
from prayers import Path,sys,read,save,records,normalize,paragraphs,np,Counter
from counts import abjad
from comparisons import comparison_files
from hashlib import sha256
from collections import defaultdict


def measure(ps):
    counts=np.zeros((3,4),dtype=np.int64)
    for s in ps:
        t=s.split()
        if len(t)<190:continue
        t=t[:len(t)//19*19]
        a=np.array([abjad(w) or -1 for w in t])
        u=np.array(t)
        n=len(t)-20
        for j,gap in enumerate((18,19,20)):
            left,right=a[:n],a[gap:gap+n]
            same=u[:n]==u[gap:gap+n]
            ok=(left>=0)&(right>=0)&~same
            counts[j]+=[same.sum(),n,((left%19==right%19)&ok).sum(),ok.sum()]
    return counts


def analyze(folder,other):
    found=set()
    rows=defaultdict(dict)
    for pin,meta,raw in sorted(records(folder),key=lambda x:x[0]):
        ps=[normalize(p) for p in paragraphs(raw)]
        key=sha256(" ".join(ps).encode()).digest()
        if key in found:continue
        found.add(key)
        x=measure(ps)
        if np.all(x[:,3]):
            rows[pin[:2]][pin]=x
            if meta["Language"].strip()=="Ara" and ("prayer" in meta["Title"].lower() or
                "du'a" in meta["Title"].lower() or "اللهم" in ps[0].split()[:12]):
                rows["Arabic_prayer_proxy"][pin]=x
    for name,ps in comparison_files(other):
        rows[name][name]=measure(ps)
    result={}
    for name,data in rows.items():
        r=dict(records=len(data))
        for kind,j in (("words",0),("residue",2)):
            a=np.array(list(data.values()))
            def d(x):
                y=x[...,j]/x[...,j+1]
                return y[...,1]-(y[...,0]+y[...,2])/2
            values=d(a)
            all_counts=a.sum(axis=0)
            weight=a[:,1,j+1]*values
            pos=np.argsort(-weight,kind="stable")[:5]
            r[kind]=dict(numerator=all_counts[:,j].tolist(),denominator=all_counts[:,j+1].tolist(),
                         pooled_delta=round(float(d(all_counts)),9),
                         median_delta=round(float(np.median(values)),9),
                         positive=int((values>1e-12).sum()), negative=int((values < -1e-12).sum()),
                         largest=[(list(data)[i],a[i,:,j:j+2].tolist()) for i in pos])
        result[name]=r
    return result


if __name__=="__main__":
    result=analyze(Path(sys.argv[1]), Path(sys.argv[2]))
    for name,group in result.items():
        print(name,group["records"],[(k,x["pooled_delta"],x["positive"],x["negative"],x["largest"][0]) for k,x in group.items() if k!="records"])
    save("lag.json",result)
