"""Prepare two disjoint tasks of 12 groups. Nothing about the source in a reader packet."""
from collections import Counter
from pathlib import Path
from paragraphs import (load,save,HERE,h,readzip,complete,path,listnums,string,trials,N,accumulate)
from forward_cards import written
from rehearsal import ROLES
import sys

BATCHES={"adjacent":("myrtle","reedgrass","tea","willow"),
         "ranked":("cove","dune","grove","river")}
GIVE="""Read each numbered Arabic or Persian literary extract independently as written. These are textual samples only. No tools or files. Look for a connected thought and what its words mean together. Allow the ends of the extract to fall within sentences, and allow normal pauses and unmarked vowels. Do not skip, move, respell, add or replace internal words. Familiar phrases on a shared subject can still fail to carry a thought. Count the space-separated words from one in each item.

{quote}

Write just one line for each item with five fields separated by vertical bars. Number | WHOLE if all the words connect, PART for only some or NONE if even a pair fails | longest continuous coherent span as first-last or 0-0 if NONE | literal English for that span only | decisive grammatical link or break, and note any recognized text. Prefer the earlier span in a tie. No other text."""

def change(p,arm):
    if arm=="direct":return p
    seq=tuple(y-x for x,y in zip((0,*p),p))
    pref=f"next-two-v1/{arm}/{len(seq)}"
    order=sorted(range(len(seq)),key=lambda i:h(pref+"/"+str(i)))
    if arm=="words":return tuple(p[i] for i in order)
    assert arm=="fixed"
    sub=iter(v for v in order if v and seq[v]!=1)
    return tuple(accumulate(x if i==0 or x==1 else seq[next(sub)] for i,x in enumerate(seq)))

def cases(kind):
    rows=readzip(HERE/"paragraphs/sites.csv.gz")
    if kind=="adjacent":
        chosen=[a for a in rows if len(listnums(a["following"]))>=6]
    else:
        chosen=load(HERE/"paragraphs/leaders.csv")
    assert len(chosen)==12
    orders={tag:p for tag,j,p in trials()if j==1}
    for j,a in enumerate(chosen,1):
        k=a["target"];p=a["paragraph"];base=int(a["base"]);n=int(a["size"])
        main=listnums(a["positions"]);more=listnums(a["following"])
        for name,arm in (("direct","direct"),("other","fixed"),("mixed","words"),("prose","prose")):
            if kind=="adjacent":
                assert complete(a["stop"])
                split=len(main)
                if arm=="prose":v=tuple(range(n-split+1,n+len(more)+1))
                else:v=change(main,arm)+tuple(n+x for x in change(more,arm))
            else:
                split=0
                i=1+int(h(f"new-plain-v1/{k}/{p}"),16)%(n-N+1)
                if arm=="prose":v=tuple(range(i,i+N))
                elif arm=="direct":v=main[:N]
                else:v=path(listnums(a["steps"]),arm,orders[arm])
            yield dict(label=name+str(j),arm=name,rank=j,id=a["id"],target=k,paragraph=p,
                       n=len(v),split=split,positions=string(x+base for x in v))

def tasks(kind,raw):
    z=list(cases(kind));w=written(raw,{a["target"]for a in z})
    for rep in (1,2):
        for t in range(10000):
            order=sorted(z,key=lambda x:h(f"new-{kind}-panel-v1/{rep}/{t}/"+x["label"]))
            packs=[order[i:i+3]for i in range(0,len(order),3)]
            if all(len({r["target"]for r in p})==3 for p in packs):break
        else:raise ValueError("cannot separate")
        for j,pack in enumerate(packs):
            texts=[string(w[r["target"]][x-1]for x in listnums(r["positions"])) for r in pack]
            q="\n".join(f"{i}. {s}"for i,s in enumerate(texts,1))
            yield dict(batch=BATCHES[kind][2*(rep-1)+j//8],role="reader-"+ROLES[j%8],rep=rep,
                       labels=string(r["label"]for r in pack),q=q,hash=h(GIVE.format(quote=q)))

def make(kind,root,dst,private):
    a=list(tasks(kind,root))
    assert Counter(x for r in a for x in r["labels"].split())=={x["label"]:2 for x in cases(kind)}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases(kind)))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print(kind,"assigned",len(a),"masked sheets")

if __name__=="__main__":make(sys.argv[1],*map(Path,sys.argv[2:]))
