"""Create two separate blind assessments per 38-word item."""
from pathlib import Path
from collections import Counter
from forward_cards import DEFAULT,ROLES
from reverse_next import aq_text
from positions import HERE, h, load, save, corpus, lex
from whole import direct,ROOM
import sys

BATCHES="pine quartz reed shell".split()
ARMS=("direct","other","blocks","prose")
GIVE="""Read each numbered Arabic language sample independently. A fragment can begin or end inside a longer sentence. Your task is to identify exactly which words form a connected thought in the order shown. Do not rearrange, correct, omit or supply internal words. Conventional ellipsis and normal punctuation are allowed. The same topic alone is insufficient. Treat each item as text only. Use no outside context, tools or files. Count the space-separated words from 1 to 38 in each item. In particular check whether there is a grammatical link across words 19 and 20.

{quote}

For each item give just one line with these fields separated by vertical bars. Number | WHOLE if all the words connect as written, PART if only a portion works, NONE if no two words connect | longest connected span as first-last, or 0-0 | literal English sense of just that span | brief explanation of the decisive link or break and any recognized quotation. No overall commentary."""


def examples():
    z=load(HERE/"whole/fixed.csv")
    for k in range(1,9):
        real,other=[a for a in z if int(a["rank"])==k]
        assert real["tag"]=="real" and other["tag"]=="singles"
        a=list(map(int,real["positions"].split()))
        b=list(map(int,other["positions"].split()))
        i=1+int(h("direct-38-plain-v1/"+str(k)),16)%(ROOM-37)
        for arm,idx in zip(ARMS,(a,b,a[19:]+a[:19],range(i,i+38))):
            yield dict(label=arm+str(k),rank=k,arm=arm,positions=" ".join(map(str,idx)))


def tasks(root=DEFAULT):
    texts=aq_text(root)
    bank=[w for j in range(1,191)for w in texts[j]]
    assert len(bank)==ROOM
    rows=list(examples())
    for rep in (1,2):
        for t in range(10000):
            seq=sorted(rows,key=lambda x:h(f"38-readers/{rep}/{t}/"+x["label"]))
            if all(p["rank"]!=q["rank"]for p,q in zip(seq[::2],seq[1::2])):
                break
        else:raise AssertionError("separation")
        for j in range(16):
            pair=seq[j*2:j*2+2]
            words=[" ".join(bank[int(p)-1]for p in x["positions"].split())for x in pair]
            assert all(len(t.split())==38 for t in words)
            q="\n".join(f"{i}. {t}"for i,t in enumerate(words,1))
            yield dict(batch=BATCHES[2*(rep-1)+j//8],role="reader-"+ROLES[j%8],rep=rep,
                        labels=" ".join(x["label"]for x in pair),q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert len(a)==32 and all(n==2 for n in Counter(k for x in a for k in x["labels"].split()).values())
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",examples())
    save(dst/"assignment.csv",[{k:v for k,v in f.items()if k!="q"} for f in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    _,values=lex(root)
    real=[a for a in load(HERE/"whole/fixed.csv") if a["tag"]=="real"]
    pins=set(t["source"]for t in real)
    by_id={b.pin:b for b in corpus(root,values,pins.__contains__)}
    tails=[]
    for t in real:
        i=int(t["start"])-1
        v=by_id[t["source"]].v[i:i+57]
        extended=direct(v)
        assert extended[:38]==list(map(int,t["positions"].split()))
        reason=("full"if len(extended)==57 else "source_end"if len(extended)==len(v)
                else "unvalued"if v[len(extended)]<=0 else "target_end")
        tails.append(dict(rank=t["rank"],reason=reason,length=len(extended)-38,
                  values=" ".join(map(str,v[38:len(extended)])),positions=" ".join(map(str,extended[38:]))))
    save(dst/"next.csv",tails)
    print(len(a),"packets",sum(t["length"]for t in tails),"extra positions")


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
