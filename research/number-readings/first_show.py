"""Show exactly what was read, the original neighbors and the numerical instructions."""
from itertools import accumulate
from pathlib import Path
import argparse
from after import HERE, readzip, load, listnums, string, inv, ab, phrase
from first_cards import destinations
from whole_select import samples
from opus_freeze import books


def show(raw,panel,site,extra,radius):
    sample = HERE/(panel+"-sample")
    locations = readzip(HERE/(panel+"-lookup")/"locations.csv.gz")
    if not 1<=site<=len(locations):
        raise ValueError("Site out of range")
    r = locations[site-1]
    assert int(r["site"])==site
    seed = next(s for s in load(sample/"frozen.csv") if s["id"]==r["id"])
    targets = load(sample/"targets.csv")
    dest = next(t for t in targets if t["code"]==r["code"])
    ds = {"first":lambda:destinations(raw),"whole":lambda:samples(raw,targets),
          "opus":lambda:books(raw,sample)}
    w = ds[panel]()[r["code"]]
    start = int(dest.get("para",1))
    p = listnums(seed[r["arm"]])
    n = len(p)
    p += listnums(r["positions"])[:extra]
    step = listnums(seed["steps" if r["arm"]=="actual" else "reordered"])
    step += listnums(r["steps"])[:extra]
    assert p==tuple(accumulate(step))
    units = []
    labels = []
    for line in (raw/"forms.tsv").open(encoding="utf8"):
        pin = line.partition("\t")[0]
        if pin in (r["source"],dest["target"]):
            _,para,*u = line.rstrip().split("\t")
            if pin==r["source"]:
                units.extend(u)
            elif int(para)>=start:
                labels.extend(f"{para}.{i+1}" for i in range(len(u)))
    assert len(labels)==len(w)
    x = int(r["index"])-1
    if r["method"]=="letter":
        units = "".join(map(inv.normalize,units))
    supplier = units[x:x+len(p)]
    assert tuple(sum(ab[c] for c in inv.normalize(t)) for t in supplier)==step
    print(panel,"site",site,"opening",r["id"],r["arm"],r["method"])
    print("From",r["source"],"paragraph",r["paragraph"],"word",r["word"],"letter",r["letter"])
    print("To",dest["target"],"from paragraph",start,"word 1")
    for a in (0, *range(n,len(p),6)):
        b = n if a==0 else a+6
        print("opening" if a==0 else f"+{a-n+1} to +{min(len(p),b)-n}")
        print("  supplied by",string(supplier[a:b]))
        print("  add",string(step[a:b]))
        print("  positions",string(p[a:b]))
        print(" ",phrase(w,p[a:b]))
    if extra>len(p)-n:
        print("Stopped:",r["stop"],r["unused"])
    if radius:
        for i in p:
            print(i,labels[i-1],string(w[max(0,i-radius-1):i-1]),"[",w[i-1],"]",string(w[i:i+radius]))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw",type=Path)
    parser.add_argument("panel",choices=["first","whole","opus"])
    parser.add_argument("site",type=int)
    parser.add_argument("--extra",type=int,choices=[0,6,12,18,24],default=12)
    parser.add_argument("--radius",type=int,choices=range(9),default=0)
    a = parser.parse_args()
    show(a.raw,a.panel,a.site,a.extra,a.radius)
