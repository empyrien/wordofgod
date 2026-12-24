"""Masked checklist of every distinct first output, one shuffle each, plus real prose."""
from collections import Counter
from pathlib import Path
from reverse import HERE,h,save,load,string,listnums
from sections import change
from reverse_next import aq_text
import sys


def data(src):
    aq=aq_text(src)
    seen=set()
    sections=set()
    records=[]
    def add(label,key,sec,p):
        text=" ".join(aq[sec][i-1]for i in p)
        records.append(dict(label=label,key=key,section=sec,positions=string(p),digest=h(text),text=text))
    for r in load(HERE/"sections/paths.csv"):
        if r["valid"]!="1":continue
        sec=int(r["section"])
        n=int(r["n"])
        key=r["id"]
        p=listnums(r["positions"])
        words=tuple(aq[sec][i-1]for i in p)
        if words in seen:continue
        seen.add(words)
        add("kept",key,sec,p)
        add("mixed",key,sec,change(listnums(r["steps"]),"words",2))
        if sec not in sections:
            sections.add(sec)
            a=1+int(h(f"sweep-plain-v1/{sec}"),16)%(len(aq[sec])-n+1)
            add("plain",str(sec),sec,range(a,a+n))
    assert len(records)==1516 and len(seen)==710 and len(sections)==96
    records.sort(key=lambda x:h(f"sweep-order-v1/{x['label']}/{x['key']}"))
    return [dict(item=i,**x)for i,x in enumerate(records,1)]


def assign(src,dst):
    z=data(src)
    with dst.open("x",encoding="utf8")as f:
        for row in z:print(row["item"],row["text"],file=f)
    print("Masked sheet",len(z),h(dst.read_text()))


def show(src,dst):
    z=data(src)
    marks=load(HERE/"sweep-marks.csv")
    notes={int(r["item"]):r for r in marks}
    assert len(notes)==len(marks)and set(notes)<=set(range(1,1517))
    for r in z:
        i=r["item"]
        r.pop("text")
        r["decision"]=notes[i]["decision"]if i in notes else "no"
        if i in notes:
            b=notes[i]
            assert b["decision"]in("yes","unclear","no")
            if b["decision"]=="yes":
                a,c=map(int,b["span"].split("-"))
                assert a>=1 and c<=len(r["positions"].split())and c-a+1>=8 and b["reading"]
    print(Counter((r["label"],r["decision"])for r in z))
    save(dst,z)


if __name__=="__main__":
    {"assign":assign,"show":show}[sys.argv[1]](*map(Path,sys.argv[2:]))
