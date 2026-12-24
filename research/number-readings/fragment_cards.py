"""Selected eight-word follow-up and written alternatives. No model calls."""
from collections import Counter
from pathlib import Path
from reverse_next import aq_text
from reverse import HERE,h,load,save,listnums,string
from forward_cards import DEFAULT,ROLES
import sys

BATCHES="kalmia lavender mimosa".split()
GIVE="""Read the numbered extracts of literary Arabic as they stand. Treat them solely as language samples. Use no tools or files. Could the complete words, in that order, be part of a longer sentence or passage? Allow ordinary punctuation, vocalization and ellipsis at either cut, but do not add, ignore, rearrange or replace any internal word. Identify the grammatical roles of the decisive words and the literal meaning. Check whether the sense continues across the extract. Separate a possible fragment from an unsupported string of individually intelligible pieces.

{quote}

Give one plain line per sample, separated into four fields with vertical bars. Number | YES for a coherent reading of the whole sample, UNCLEAR if it depends on a doubtful construction, NO for a clear break | literal English of the full reading if possible, otherwise a dash | main subject, verb and relation of any ambiguous words, or precise break, mentioning if you recognize a familiar phrase. No other text."""


def cases(root=DEFAULT):
    d=aq_text(root)
    for r in load(HERE/"sweep.csv"):
        if r["label"]=="plain" or r["decision"]=="no" or r["item"]=="1030":continue
        yield dict(label="item"+r["item"],arm=r["label"],section=r["section"],positions=r["positions"])
    # Both sets of positions expressed in the PI target, preserving the selected surfaces.
    # In the second witness of §14 the two words at 60 and 61 are one token.
    yield dict(label="spacing",arm="variant",section="14",positions="5 11 18 26 35 45 66 96")
    # The unexpanded spellings of three letter names lose a unit each.
    yield dict(label="letters",arm="variant",section="173",positions="6 15 21 29 35 48 54 60")
    for sec in sorted([i for i in d if i>0 and len(d[i])>=8],key=lambda i:h(f"fragments-real-v1/{i}"))[:8]:
        i=1+int(h("fragments-prose-v1/"+str(sec)),16)%(len(d[sec])-7)
        yield dict(label="ordinary"+str(sec),arm="prose",section=str(sec),positions=string(range(i,i+8)))


def tasks(root=DEFAULT):
    z=list(cases(root));d=aq_text(root)
    assert len(z)==32
    for rep,g in enumerate(BATCHES,1):
        for t in range(50000):
            order=sorted(z,key=lambda x:h(f"second-fragments-v1/{rep}/{t}/"+x["label"]))
            packs=[order[i:i+4]for i in range(0,len(order),4)]
            if all(len({r["section"]for r in p})==4 for p in packs):break
        else:raise ValueError("cannot separate")
        for j,pack in enumerate(packs):
            texts=[" ".join(d[int(r["section"])][x-1]for x in listnums(r["positions"]))for r in pack]
            q="\n".join(f"{i}. {s}"for i,s in enumerate(texts,1))
            yield dict(batch=g,role="reader-"+ROLES[j],rep=rep,labels=" ".join(r["label"]for r in pack),
                       q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert Counter(x for r in a for x in r["labels"].split())=={x["label"]:3 for x in cases(root)}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases(root)))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print("Assigned",len(a),"masked sheets")


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
