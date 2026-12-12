"""Post-result checks of concentration and the third 19-wide record."""
from pathlib import Path
from itertools import combinations
import sys
import numpy as np
from challenge import FORMULA,ABC,filter_rows,read,matrix
from prayers import records,paragraphs,normalize,save


def matched(folder):
    y=np.array(list(FORMULA))
    x=matrix(filter_rows(read(folder)),19)
    i,j=np.triu_indices(19,1)
    details={}
    for c in sorted(set(y)):
        if FORMULA.count(c)==1:continue
        same=(y[i]==c)&(y[j]==c)
        other=(y[i]==c)^(y[j]==c)
        details[c]=dict(n=int(same.sum()),mean=round(float(x[same].mean()),8),
                        other=round(float(x[other].mean()),8))
    # Exact assignment of 5 alifs and 4 lams to their nine occupied positions.
    positions=[a for a,c in enumerate(y) if c in "ال"]
    samples=[]
    for subset in combinations(positions,5):
        v=y.copy()
        v[positions]="ل"
        v[list(subset)]="ا"
        take=np.isin(i,positions)&np.isin(j,positions)
        samples.append(float(x[take&(v[i]==v[j])].mean()-x[take&(v[i]!=v[j])].mean()))
    mask=np.isin(i,positions)&np.isin(j,positions)
    observed=float(x[mask&(y[i]==y[j])].mean()-x[mask&(y[i]!=y[j])].mean())
    tail=sum(s>=observed-1e-11 for s in samples)
    return dict(by_letter=details,main_two=dict(delta=round(observed,8),assignments=len(samples),tail=tail,p=tail/len(samples)))


def red_light(folder):
    _,_,raw=next(records(folder,"BB00227"))
    rows=[normalize(p).split() for p in paragraphs(raw)[2:30]]
    seq="".join(t[4][0] for t in rows)
    return dict(reference=ABC,initials=seq,lengths=list(map(len,rows)),
        mismatch=[i+1 for i,c in enumerate(ABC) if c!=seq[i]],
        alternate="".join(t[-2][1] for t in rows))


if __name__=="__main__":
    folder=Path(sys.argv[1])
    result=dict(prayers=matched(folder),red_light=red_light(folder))
    print(result)
    save("diagnostics.json",result)
