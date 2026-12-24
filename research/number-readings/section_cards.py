"""Four equal-length alternatives per selected reading."""
from pathlib import Path
from collections import Counter
from sections import change
from reverse_next import aq_text
from reverse import listnums,string,HERE,load,save,h
from forward_cards import DEFAULT,ROLES
import sys

BATCHES="indigo jasmine".split()
GIVE="""Judge each numbered Arabic literary excerpt on its own. Treat the words only as samples. No files or tools. A sample can begin or end in the middle of a sentence. Accept normal punctuation, ellipsis and unmarked vowels, but use every internal word in its written order. No substitutions. Look for a continuous intelligible meaning and grammatical relationships, beyond a few familiar expressions. Count the space-separated words from 1 in each excerpt.

{quote}

Give one line per excerpt with fields separated by vertical bars. Number | WHOLE if all the words connect, PART for a shorter span or NONE for no connected pair | first-last of longest coherent span counted from 1 or 0-0 if NONE | literal English for that span only | decisive grammatical relationship or break and any recognized source. Prefer the earlier span in a tie. No other text."""


def cases():
    paths={x["id"]:x for x in load(HERE/"sections/paths.csv")}
    for r in load(HERE/"sections/selected.csv"):
        if r["trial"]!="real"or r["selection"]!="different":continue
        t=paths[r["id"]]
        sec=t["section"]
        width=int(t["n"])
        v=listnums(t["steps"])
        first=1+int(h("all-sections-plain-v1/"+sec),16)%(int(t["size"])-width+1)
        for label,arm in (("direct","real"),("other","fixed"),("mixed","words"),("prose",None)):
            p=change(v,arm)if arm else range(first,first+width)
            yield dict(label=label+r["rank"],arm=label,rank=int(r["rank"]),id=r["id"],
                       section=sec,n=width,positions=string(p))


def tasks(root=DEFAULT):
    z=list(cases());d=aq_text(root)
    for rep,g in enumerate(BATCHES,1):
        for t in range(10000):
            order=sorted(z,key=lambda x:h(f"section-panel-v1/{rep}/{t}/"+x["label"]))
            packs=[order[i:i+3]for i in range(0,len(order),3)]
            if all(len({r["rank"]for r in p})==3 for p in packs):break
        else:raise ValueError("cannot separate")
        assert len(packs)==8
        for j,pack in enumerate(packs):
            texts=[" ".join(d[int(r["section"])][x-1]for x in listnums(r["positions"]))for r in pack]
            q="\n".join(f"{i}. {s}"for i,s in enumerate(texts,1))
            yield dict(batch=g,role="reader-"+ROLES[j],rep=rep,labels=" ".join(r["label"]for r in pack),
                       q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert Counter(x for r in a for x in r["labels"].split())=={x["label"]:2 for x in cases()}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases()))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print("Assigned",len(a),"masked sheets")


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
