"""Mix selected phrases, every complete result, and matched reading controls."""
from pathlib import Path
import sys
from after import HERE, h, load, readzip, listnums, string, shuffled
from first_cards import pack, MORE
from first_continue import extras
from whole_select import samples

NAMES=("basil","sage","sorrel","fennel","dill","thyme","savory","mint",
       "pepper","ginger","parsley","clove","cumin","saffron","anise","rosemary")
ASK=MORE+"\nIf the divider starts the excerpt, the words after it are the entire sample. In this case enter the same judgment twice, even for a short phrase. Otherwise both sides form a single passage. The texts can be in either language or both. Keep glosses concise.\n"


def make(raw,out,private,study='whole'):
    folder=HERE/(study+"-sample")
    if study=="whole":books=samples(raw,load(folder/"targets.csv"))
    else:
        from opus_freeze import books as collect
        books=collect(raw,folder)
    assert load(HERE/(study+"-crosscheck.csv"))==load(HERE/(study+"-lookup")/"expected.csv")
    seeds={r["id"]:r for r in load(folder/"frozen.csv")}
    rows=[]
    for r in readzip(HERE/(study+"-lookup")/"paths.csv.gz"):
        if r["arm"]!="actual":continue
        s=seeds[r["id"]];p=listnums(s["actual"])
        for arm in ("actual","rival","mix"):
            pos=p+listnums(r[arm])
            rows.append(dict(code=r["code"],seed=r["id"],n=len(p),more=r["more"],path=r["path"],
                       method=r["method"],arm=arm,positions=string(pos)))
    extras(rows,books,6,"word-study-controls-v1")
    for s in seeds.values():
        p=listnums(s["actual"])
        w=len(p)==16
        for a,z in (("written" if w else "opening",p),
                    (("scrambled",shuffled(p,"word-study-16/"+s["id"]))if w else ("other",listnums(s["other"])))):
            rows.append(dict(code=s["code"],seed=s["id"],n=s["n"],more=0,path=0,method="-",arm=a,positions=string(z)))
    pack(raw,rows,2,NAMES if study=="whole"else ("sable","bistre"),out,private,"read-word-totals-v1",True,books=books)
    for d in (out,private):(d/"instructions.txt").write_text(ASK)


if __name__=="__main__":make(*map(Path,sys.argv[1:4]),*(sys.argv[4:]))
