"""Additional masked judgments for the water clause and both sides of every forward flag at 18."""
import sys
from pathlib import Path
from after import HERE, targets, P, readzip, listnums, shuffled, h
from after_again import select
from after_sample import make as short
from after_second import make as long


def short_cases():
    letters={int(t["id"]): t for t in readzip(HERE/"after/paths12.csv.gz")}
    longer={int(t["id"]): t for t in readzip(HERE/"after/paths18.csv.gz")}
    first=listnums(letters[706]["actual"])
    assert first==listnums(longer[1219]["actual"])[:6]
    for i,j in enumerate((706,714,937)):
        r=letters[j]
        for a,arm in enumerate(("actual","rival")):
            p=listnums(r[arm])
            for k,n in enumerate((4,6,12)):
                yield (i+a+k)%3,n,j,arm,(P+p)[-n:]
    for a,arm in enumerate(("actual","rival")):
        p=listnums(longer[1219][arm])
        yield a,18,1219,arm,P+p
    yield 2,6,1219,"later",p[-6:]
    for j,q in enumerate(((99,119),(99,299),(117,317),(297,299),(297,317))):
        yield (j+2)%3,6,706,"other",q+first[-4:]
    for k in range(3):
        for n in (4,6,12):
            for a,arm in enumerate(("plain","shuffle")):
                start=503+n*29+k*57+24*a
                p=tuple(range(start,start+n))
                if a:p=shuffled(p,f"focus97/{k}/{n}")
                yield k,n,"-",arm,p


def long_cases():
    flags=select(18,readzip(HERE/"after-review18/items.csv.gz"))
    choices=[]
    ids=sorted({x["path"] for x in flags if x["arm"] in ("actual","rival")},key=int)
    for r in flags:
        if r["arm"] in ("actual","rival"):
            choices.append(((ids.index(r["path"])+int(r["arm"]=="rival"))%2,r))
    for kind in ("plain","shuffle"):
        for k,x in enumerate(sorted((x for x in flags if x["arm"]==kind),
                                    key=lambda x:h("check-eighteen-v1/"+x["digest"]))[:6]):
            choices.append((k%2,x))
    return choices


def main(root,vol,out,private):
    books=targets(root,vol)
    short(books,list(short_cases()),["delta","ridge","vale"],out/"after-focus",private/"focus32")
    long(books,long_cases(),out/"after-long",private/"long32",["field","rock"])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
