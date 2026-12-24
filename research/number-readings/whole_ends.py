"""Follow each readable isolated ending. Preserve the original failed join."""
from collections import Counter
from pathlib import Path
import sys
from after import HERE, save, readzip, load, string, listnums, competitor, shuffled
from whole_select import samples
from first_cards import pack
from first_continue import extras
from first_grade import graded, apply_grade


def make(raw,out,private):
    base=readzip(HERE/"whole-counts/items.csv.gz")
    paths={r["path"]:r for r in readzip(HERE/"whole-lookup/paths.csv.gz")}
    places={r["site"]:r for r in readzip(HERE/"whole-lookup/locations.csv.gz")}
    rows=[];trace=[]
    for r in base:
        if r["arm"]!="actual"or "N"in (r["tail1"],r["tail2"]):continue
        p=listnums(r["positions"])[-6:]
        offset=int(r["more"])
        for site in paths[r["path"]]["sites"].split():
            s=places[site];x=listnums(s["positions"])
            assert x[offset-6:offset]==p
            z=x[offset:];dx=listnums(s["steps"])[offset:]
            trace.append(dict(seed=r["seed"],path=r["path"],site=site,prior=offset,source=s["source"],
                              passage=s["paragraph"],word=s["word"],tail=r["tail1"]+r["tail2"],
                              positions=string(p),remaining=len(z),stop=s["stop"]))
            for n in (6,12):
                if len(z)<n:continue
                for arm,u in (("actual",z[:6]),("rival",tuple(i-97+p[-1] for i in competitor(dx[:6]))),
                              ("mix",shuffled(z[:6],"ending-v1/"+string(dx[:6])))):
                    rows.append(dict(code=r["code"],seed=r["seed"],n=6,more=n,path=r["path"],
                           method=site,arm=arm,positions=string(p+u+z[6:n])))
    books=samples(raw,load(HERE/"whole-sample/targets.csv"))
    extras(rows,books,3,"whole-ending-controls-v1")
    pack(raw,rows,2,["tin","copper"],out,private,"whole-ending-v1",True,books=books)
    save(out/"sites.csv",trace)


def assess(out):
    cov,rows=graded("ends","whole")
    out.mkdir()
    save(out/"coverage.csv",cov)
    save(out/"review.csv",rows)
    table=[]
    for n,k in sorted({(r["more"],r["arm"])for r in rows}):
        group=[r for r in rows if r["more"]==n and r["arm"]==k]
        u={(r["code"],r["positions"]):r for r in group}
        table.append(dict(more=n,arm=k,sites=len(group),paths=len(u),texts=len({r["digest"]for r in group}),
                     clear=sum(apply_grade(x,"whole","Y")for x in u.values()),
                     possible=sum(apply_grade(x,"whole","YU")for x in u.values())))
    save(out/"summary.csv",table)


if __name__=="__main__":
    {"make":make,"count":assess}[sys.argv[1]](*map(Path,sys.argv[2:]))
