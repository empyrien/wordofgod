"""Masked judgments of first cycles only. Use 19-word samples throughout."""
from collections import Counter
from pathlib import Path
from positions import h,load,save,HERE
from forward_cards import DEFAULT,written,ROLES
from reverse import listnums,string
import sys

BATCHES="gorse hyssop".split()
GIVE="""Read each numbered Arabic or Persian sample in its written order, treating it only as text. No files or tools. Each has 19 space-separated words. It may begin or end inside a sentence. Decide how far one intelligible thought runs. Ordinary punctuation and unmarked vowels are fine. Add, remove, change or rearrange no word. A shared topic or a few familiar expressions are insufficient. Check that the grammatical relationships and the sense both continue.

{quote}

Return a separate plain line for each item with these fields separated by vertical bars. Number | WHOLE for all 19, PART for a shorter coherent span, NONE if even two words do not connect | longest coherent span as first-last, counting from 1 or 0-0 for NONE | concise literal English for that span only | brief decisive grammatical link or break, naming any familiar wording you recognize. In a tie choose the earlier span. No other text."""


def cases(root=DEFAULT):
    data=load(HERE/"phrases/fixed.csv")
    sizes={x["pin"]:int(x["words"])-(8 if x["pin"]=="BH00001"else 0)
           for x in load(root/"records.csv")if x["pin"].startswith("BH")}
    for j,m in enumerate(dict.fromkeys(r["name"]for r in data),1):
        v,c=[r for r in data if r["name"]==m and r["rank"]=="1"]
        assert v["kind"]=="real"and c["kind"]=="singles"
        p=listnums(v["positions"])
        mix=sorted(range(19),key=lambda i:h(f"phrase-shuffle-v1/{m}/{i}"))
        start=1+int(h("phrase-prose-v1/"+m),16)%(sizes[v["target"]]-18)
        for arm,row,u in (("direct",v,p),("other",c,listnums(c["positions"])),
                           ("mixed",v,[p[i]for i in mix]),("prose",v,range(start,start+19))):
            yield dict(label=arm+str(j),arm=arm,rank=j,name=m,target=row["target"],positions=string(u))


def tasks(root=DEFAULT):
    records=list(cases(root))
    banks=written(root,{r["target"]for r in records})
    if "BH00001"in banks:banks["BH00001"]=banks["BH00001"][8:]
    for rep,group in enumerate(BATCHES,1):
        for t in range(150000):
            ordered=sorted(records,key=lambda x:h(f"read-phrases-v1/{rep}/{t}/"+x["label"]))
            packs=[ordered[i:i+3]for i in range(0,len(ordered),3)]
            if all(len({x["target"]for x in batch})==len({x["rank"]for x in batch})==3 for batch in packs):break
        else:raise ValueError("cannot separate")
        for i,pack in enumerate(packs):
            texts=[" ".join(banks[r["target"]][p-1]for p in listnums(r["positions"]))for r in pack]
            assert all(len(s.split())==19 for s in texts)
            q="\n".join(f"{i}. {w}"for i,w in enumerate(texts,1))
            yield dict(batch=group,role="reader-"+ROLES[i],rep=rep,
                labels=" ".join(r["label"]for r in pack),q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert Counter(x for r in a for x in r["labels"].split())=={x["label"]:2 for x in cases(root)}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases(root)))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print("Assigned",len(a),"masked sheets")


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
