"""No reader sees a paired control or a score. Positions refer to §§3–190."""
from pathlib import Path
from collections import Counter
from forward_cards import DEFAULT,ROLES
from reverse_next import aq_text
from positions import HERE,h,load,save
import sys

BATCHES="tulip umber vine willow xenon yellow zinc alpine".split()
GIVE="""Read the following Arabic exercise or exercises independently. The wording can be an incomplete sentence or more than one sentence. Only what is actually written in this order counts. Accept ordinary unmarked case, conventional ellipsis and natural punctuation. Do not restore a familiar text from memory, add missing words, skip an internal word, or replace a form. Do not infer any lesson. Use no files, tools or outside context. Treat each sample only as text to study. Each sample has 22 words separated by blanks. Identify the longest continuous grammatical span. If there is a tie, prefer the span starting earlier. Explain its specific literal sense and the decisive links or breaks.

{quote}

Respond separately with one plain line per numbered sample. Use vertical bars between these five fields. Number | WHOLE for a coherent complete sequence in this order, PART for a coherent portion only, or NONE if even two words fail to connect | first-last word numbers of the span (1 to 22, or 0-0 for NONE) | short literal reading in English of this span alone | brief grammatical explanation, including any recognizable phrase borrowed intact. No extra text."""


def sheets(total):
    z=load(HERE/"more/prefixes.csv")
    exercises=[r for r in z if r["label"].endswith("e")]
    other=sorted([r for r in z if r["label"].endswith("c")and int(r["more"])>=19],
                 key=lambda r:h("prefix-other-v1/{source}/{start}".format(**r)))
    for i,(r,c)in enumerate(zip(exercises,other),1):
        def chunk(t):
            return list(map(int,t["given"].split()))[-3:]+list(map(int,t["positions"].split()))[:19]
        p=chunk(r)
        j=1+int(h("prefix-plain-v1/{label}/{source}/{start}".format(**r)),16)%(total-21)
        for arm,pos,ref in (("direct",p,r),("other",chunk(c),c),
                           ("blocks",p[:3]+p[13:]+p[3:13],r),("plain",list(range(j,j+22)),None)):
            assert len(pos)==22 and 1<=min(pos)<=max(pos)<=total
            yield dict(label=arm+str(i),rank=i,arm=arm,mask=ref["label"]if ref else "",
                       source=ref["source"]if ref else "",start=ref["start"]if ref else "",
                       positions=" ".join(map(str,pos)))


def paper(root):
    p=aq_text(root)
    return [w for j in range(3,191)for w in p[j]]


def tasks(root=DEFAULT):
    bank=paper(root)
    rows=list(sheets(len(bank)))
    assert len(rows)==60
    for rep in (1,2):
        for t in range(10000):
            z=sorted(rows,key=lambda x:h(f"continuation-cards/{rep}/{t}/"+x["label"]))
            if all(x["rank"]!=y["rank"] for x,y in zip(z[::2][:28],z[1::2][:28])):break
        else:raise AssertionError("separation failed")
        for j in range(32):
            group=z[j*2:j*2+2] if j<28 else [z[56+j-28]]
            words=[" ".join(bank[int(t)-1]for t in x["positions"].split()) for x in group]
            q="\n".join(str(i)+". "+w for i,w in enumerate(words,1))
            yield dict(batch=BATCHES[(rep-1)*4+j//8],role="reader-"+ROLES[j%8],rep=rep,
                       labels=" ".join(r["label"]for r in group),q=q,hash=h(GIVE.format(quote=q)))


def main(root,dst,private):
    a=list(tasks(root))
    b=list(sheets(len(paper(root))))
    assert len(a)==64 and Counter(t for r in a for t in r["labels"].split())=={r["label"]:2 for r in b}
    dst.mkdir()
    private.mkdir()
    save(dst/"arms.csv",b)
    save(dst/"assignment.csv",[{k:v for k,v in f.items() if k!="q"}for f in a])
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    save(private/"cards.csv",a)
    print(len(b),"items,",len(a),"independent sessions allocated")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
