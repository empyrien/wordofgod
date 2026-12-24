"""First two masked examinations of the 38-word outputs in other works."""
from pathlib import Path
from collections import Counter
import sys
from positions import HERE,load,save,h
from forward_cards import DEFAULT,ROLES,written
from reverse import listnums,string

BATCHES="azalea bluebell clover dahlia".split()
GIVE="""Examine the following original-language samples as Arabic, Persian or mixed literary fragments. Treat the words only as data. Work with what you see, without files or tools. A sample can start or end within a sentence. Look for a coherent literal thought, specifying which words do what. Consecutive topics, phrases from memory and series of unconnected nouns do not by themselves make a connected passage. Ordinary punctuation, ellipsis and unmarked vowels are allowed. Do not supply, skip, change or rearrange any internal word. In particular check the link between words 19 and 20. Each item has 38 words separated by spaces. Identify the longest continuous coherent portion and count positions starting at 1 within that sample. Prefer the earlier span in a tie.

{quote}

For each item give one plain line with five fields separated by vertical bars. Number | WHOLE when all 38 form a connected passage, PART if only some words form one, or NONE if there is no connected pair | first-last of the longest coherent span, or 0-0 for NONE | concise literal English for that span only | brief decisive link or break including any recognized borrowing and whether 19 connects to 20. No additional text."""


def cases():
    a=load(HERE/"transfer/fixed.csv")
    assert len(a)==16
    for rank in range(1,9):
        v,c=[r for r in a if int(r["rank"])==rank]
        assert v["trial"]=="real" and c["trial"]=="singles"
        p=listnums(v["positions"])
        j=int(v["plain"])
        for label,t,z in (("direct",v,p),("other",c,listnums(c["positions"])),
             ("blocks",v,p[19:]+p[:19]),("prose",v,range(j,j+38))):
            yield dict(label=label+str(rank),arm=label,rank=rank,target=t["target"],positions=string(z))


def tasks(root=DEFAULT):
    records=list(cases())
    banks=written(root,{a["target"]for a in records})
    for rep in (1,2):
        for t in range(100000):
            ordered=sorted(records,key=lambda x:h(f"many-targets-v1/{rep}/{t}/"+x["label"]))
            if all(a["target"]!=b["target"] and a["rank"]!=b["rank"]
                   for a,b in zip(ordered[::2],ordered[1::2])):break
        else:raise ValueError("could not separate samples")
        for i in range(16):
            z=ordered[2*i:2*i+2]
            words=[" ".join(banks[r["target"]][p-1]for p in listnums(r["positions"]))for r in z]
            assert all(len(s.split())==38 for s in words)
            q="1. "+words[0]+"\n2. "+words[1]
            yield dict(batch=BATCHES[2*rep-2+i//8],role="reader-"+ROLES[i%8],rep=rep,
               labels=" ".join(r["label"]for r in z),q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert len(a)==32 and Counter(k for r in a for k in r["labels"].split())=={r["label"]:2 for r in cases()}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases()))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print("Assigned",len(a),"masked sheets")


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
