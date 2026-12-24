"""Give the sole positive comparison from the remaining tests the same extension."""
from pathlib import Path
import sys
from after import HERE, h, save, load, readzip, listnums, string
from land_finish import cases, catalogue, samples, pack, NOTE


def make(raw,volume,out,private):
    books=catalogue(raw,volume)
    words={c:b.w[0] for c,b in books.items()}
    paths={r["path"]:r for r in readzip(HERE/"land-reading/paths.csv.gz")}
    sites={r["site"]:r for r in readzip(HERE/"land-lookup/sites.csv.gz")}
    flags=[r for r in load(HERE/"land-left-review/flags.csv") if r["decision"]=="YY"]
    assert [(r["path"],r["arm"]) for r in flags]==[("486","rival")]
    r=paths["486"]
    hit=sites[r["first"]]
    assert r["sites"]=="1" and int(hit["stable"])>=18
    c=r["code"]
    data=[]
    for m in (6,12,18):
        panel=list(cases(books,r,hit,m,"follow"))
        data.extend(panel)
        rival=panel[1]
        if m==12:
            assert rival["positions"]==flags[0]["positions"]
            earlier=rival
        if m==18:
            # Continue the reordered opening with the actual third block as well.
            q=dict(earlier,more=m,arm="resume",positions=earlier["positions"]+" "+string(listnums(hit["pi"])[17:23]),
                   steps=earlier["steps"]+" "+string(listnums(hit["steps"])[17:23]))
            p,_,s,_=books[c].read(hit["method"],listnums(q["steps"]))
            assert tuple(p)==listnums(q["positions"]) and s==23
            data.append(q)
        for a in samples(books[c],c,5,m,4,"last"):
            data.append(dict(**a,site="",steps="",panel="comparison"))
    pack(raw,data,3,("blush","basil","brass"),out,private,"last-486",True,words)
    for d in (out,private):
        q=d/"instructions.txt"
        q.write_text(q.read_text()+NOTE)


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
