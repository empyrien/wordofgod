"""Read every distinct extension of a proposed selection at both lengths."""
from collections import defaultdict
from pathlib import Path
import sys
from after import HERE, load, h, save, readzip, listnums, phrase, string, shuffled
from first_cards import pack, destinations

READERS={
    "six":["agate","pearl"],
    "next":["apple","cherry","lime","olivewood","apricot","mulberry"],
    "more":["spruce","cypress","maple","hazel","larch","walnut","almond","banyan"]
}


def original():
    seeds={r["id"]:r for r in load(HERE/"first-sample/frozen.csv")}
    groups=defaultdict(list)
    for r in readzip(HERE/"first-lookup/paths.csv.gz"):
        if r["arm"]!="actual":continue
        q=seeds[r["id"]]
        assert r["code"]==q["code"]
        p=listnums(q["actual"])
        which="six"if len(p)==6 else "next"if r["more"]=="6"else "more"
        for arm in ("actual","rival","mix"):
            add=listnums(r[arm])
            assert len(add)==int(r["more"])
            groups[which].append(dict(code=r["code"],seed=r["id"],n=len(p),more=r["more"],
                       path=r["path"],method=r["method"],arm=arm,positions=string(p+add)))
    return groups


def extras(items,books,amount,salt):
    for code,n,more in sorted({(r["code"],int(r["n"]),int(r["more"]))for r in items}):
        length=n+more
        base=sorted(range(1,len(books[code])-length+2,length),key=lambda a:h(f"{salt}/{code}/{length}/{a}"))
        for i,arm in enumerate(["plain","shuffle"]):
            group=base[amount*i:amount*(i+1)]
            assert len(group)==amount
            for start in group:
                p=tuple(range(start,start+length))
                if i:p=shuffled(p,f"more/{salt}/{code}/{start}")
                items.append(dict(code=code,seed=0,n=n,more=more,path=0,method="-",arm=arm,positions=string(p)))


def main(raw,root,private):
    g=original()
    books=destinations(raw)
    for lab,readers in READERS.items():
        items=g[lab]
        extras(items,books,2 if lab=="six"else 10,"carry-choice-v1/"+lab)
        pack(raw,items,2 if lab=="six"else 1,readers,root/("first-"+lab),private/(lab+"33"),"continue-"+lab+"-v1",True)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
