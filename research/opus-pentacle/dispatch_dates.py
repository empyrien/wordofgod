"""Query the pinned public catalogue and keep cited dates separate from text dates.
python3 -B dispatch_dates.py COLLECTION NEW_DIR
See dispatch-plan.md. No manuscript is identified from its inferred date.
"""
from collections import defaultdict,Counter
from pathlib import Path
from itertools import product
import re,sys
from next_forms import inclusion
from ten_rows import emit,writed
TARGET="BH00037"
GROUP="BH00037 BH02753 BH00892 BH00176 BH01174 BH01468 BH00743".split()
RX=re.compile(r"^(\d{4}-\d\d-\d\d)(?:\s*\[|$)")
BL=re.compile(r"BLIB_Or15701\.(\d+)([ab]?)")
JUD=re.compile(r"\b(j[uú]d\b|javad.{0,55}qazvin|qazvin[ia]{0,2}.{0,20}javad|jawad.{0,55}qazvin)",re.I)
COL="pin group date day place recipient volume".split()


def row(k,v):
    m=RX.match(v["Date"])
    return dict(pin=k,group=inclusion.GROUPS.get(k,{}).get("main",k),date=v["Date"],
              day=m[1]if m else "",place=v["Place"].strip(),recipient=v["Recipient"],volume=v["Volume"])


def main(root,d):
    d.mkdir()
    x={p:v for p,v in inclusion.inv.catalog(root).items() if p.startswith("BH")}
    tab={k:row(k,v)for k,v in x.items()}
    data=list(tab.values())
    dates=defaultdict(list);places=defaultdict(list);dates_places=defaultdict(list)
    fol=[];names=[]
    for r in data:
        k=r["pin"];dt=r["day"];place=r["place"]
        if dt:dates[dt].append(r)
        if place:places[place].append(r)
        if dt and place:dates_places[dt,place].append(r)
        for h in BL.finditer(x[k]["Manuscripts"]):
            fol.append(dict(**r,position=int(h[1]),side=h[2],source=h[0]))
        if JUD.search(r["recipient"])or "ism-i-jud"in x[k]["Title"].lower():
            names.append(dict(**r,title=x[k]["Title"]))
    save=[]
    for kind,h in [("date",dates),("place",places),("both",dates_places)]:
        counts=Counter(len(z)for z in h.values())
        for size,n in sorted(counts.items()):
            save.append(dict(group=kind,size=size,other=size-1,groups=n,records=size*n))
    emit(d,"frequencies",save)
    exact=[];details=[]
    for k in GROUP:
        a=tab[k]
        day=a["day"];place=a["place"]
        for rule,items in (("date",dates.get(day)),("place",places.get(place)),("both",dates_places.get((day,place)))):
            others=[r for r in (items or []) if r["pin"]!=k]
            unique=len({r["group"] for r in others if r["group"]!=a["group"]})
            exact.append(dict(**a,rule=rule,with_cover=len(items)if items else "",other=len(others)if items else "",
                              unique=unique if items else ""))
            if k==TARGET:
                details.extend(dict(rule=rule,**r)for r in others)
    # Adjacent dates of interest do not include a month boundary.
    assert tab[TARGET]["day"]=="1303-07-23"
    for dt in (22,24):
        for r in dates["1303-07-"+str(dt)]:
            details.append(dict(rule="adjacent",**r))
    emit(d,"matches",exact)
    writed(d,"neighbours",["rule"]+COL,details)
    emit(d,"named",names)
    fol.sort(key=lambda q:(q["position"],q["side"],q["pin"]))
    i,=[j for j,r in enumerate(fol)if r["pin"]==TARGET]
    excerpt=[dict(offset=j-i,**r)for j,r in enumerate(fol) if 281<=r["position"]<=301 or abs(j-i)<=5]
    emit(d,"shelf",excerpt)
    print(len(data),len(dates),len(dates_places),len(fol),len(names))
    print([(r["rule"],r["with_cover"],r["unique"])for r in exact if r["pin"]==TARGET])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
