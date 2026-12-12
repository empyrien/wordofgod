"""Exploratory locator for F.18, assuming uniform density and retained sequence."""
import json
from orders import HERE,load,normalize,save,cli


def positions(folder):
    book=dict(load(folder,['BB00003']))['BB00003']
    marks=json.loads((HERE.parent/'last-gate/key.json').read_text())['comparison']['rows']
    labels=[(p,u,g) for p,u,g,*_ in marks if 8<=u<=11]
    totals=[]
    for p,u,g in labels:
        s=[normalize(x) for x in book[labels[0][0]-1:p-1]]
        totals.append([sum(len(t.replace(' ',''))for t in s),sum(len(t.split())for t in s),
                       (u-8)*19+g-1])
    base=totals[next(i for i,(_,u,g)in enumerate(labels)if (u,g)==(11,8))]
    return [[p,u,g,*vals,*[round(1+429*x/d,2) for x,d in zip(vals,base)]]
            for (p,u,g),vals in zip(labels,totals)]


if __name__=='__main__':
    a=cli()
    z=positions(a.collection)
    for r in z:
        if 225<=r[-3]<=310 or r[1:3]in ([9,15],[10,5],[11,10]):print(r)
    for j in (-3,-2,-1):print('nearest',min(z,key=lambda t:abs(t[j]-273)))
    save('lengths.json',z,a.write)
