"""Strict syntax pilot on earlier pairs. See syntax-only-plan.md.
python3 -B pilot.py make trial NEW
python3 -B pilot.py score trial PANELS READINGS NEW.json
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import csv
import packet
from order_check import load,encoded,digest,put

F=["item","code","position","word","reason","recognition"]
CODES=["PAIR","EXCEPT","GOVERN"]
KEYS=("AX","BY","AY","BX")
ASK=Path(__file__).with_name("syntax-only-plan.md").read_text().split("## Reader instructions\n\n")[1].replace("### Is one","# Is one")


def h(x):
    return digest(x.encode("utf8"))


def select(cases):
    result=[]
    order=sorted(cases,key=lambda x:h("one-side-1/"+x))
    for author in ("BB","BH"):
        result.extend([k for k in order if cases[k]["author"]==author][:4])
    assert len(set(result))==8
    return result


def design(cases):
    sample=select(cases)
    hands={}
    got=Counter()
    for i in range(8):
        code=f'k01p{i+1}'
        slot={}
        for j,key in enumerate(sorted(sample,key=lambda k:h("one-side-2/"+code+"/"+k)),1):
            part=sorted("ABXY",key=lambda w:h(f"one-side-3/{i//4}/{key}/{w}"))[i%4]
            label=("L" if part in "AB" else "R")+f"{j:03d}"
            slot[label]=[key,part]
            got[key,part]+=1
        hands[code]=slot
    assert len(got)==32 and set(got.values())=={2}
    return hands


def half(item,part):
    a=item["shown"]
    m,n=a["middle"]
    assert m==n and len(m)==7
    if part in "AB":
        return a["left"]["AB".index(part)]+m
    return m+a["right"]["XY".index(part)]


def display(cases,hand):
    blocks=[]
    for label,(key,part) in hand.items():
        words=half(cases[key],part)
        assert len(words)==39
        blocks.append((label,packet.numbered([(0,i,s) for i,s in enumerate(words)])))
    txt=packet.page(ASK,blocks)+b"\nAnswer sheet\n\n"+packet.sheet(F,list(hand))
    packet.masked({"sheet.md":txt})
    return txt


def make(trial,dest):
    data=trial/"far"/"window32.json"
    cases=load(data)
    dest.mkdir(exist_ok=False)
    panels={}
    for code,hand in design(cases).items():
        raw=display(cases,hand)
        put(dest/(code+".txt"),raw)
        panels[code]=dict(items=hand,sha256=digest(raw))
    put(dest/"assignment.json",encoded(dict(source=digest(data.read_bytes()),panels=panels)))
    print(len(panels),"separate sessions")


def single(item,part,v):
    if not v or None in v or not (v.get("reason") or "").strip() or v.get("recognition") not in ("yes","no"):
        return None
    if v["code"]=="NONE" and v["position"]==v["word"]=="":
        return ("NONE",0)
    if v["code"] not in CODES or not (v.get("position") or "").isdecimal():
        return None
    pos=int(v["position"])
    if not ((1<=pos<=32) if part in "AB" else (8<=pos<=39)):
        return None
    if half(item,part)[pos-1]!=v["word"]:
        return None
    return v["code"],pos


def count(marks):
    calls={}
    for section,rows in marks.items():
        assert len(rows)==2
        a,b=[r["mark"] for r in rows]
        calls[section]=a[0] if a and a==b and a[0] in CODES else ""
    edges={xy:bool(calls[xy[0]] and calls[xy[0]]==calls[xy[1]]) for xy in KEYS}
    return dict(calls=calls,edges=edges,marks=marks)


def score(trial,panels,answers,out):
    data=trial/"far"/"window32.json"
    cases=load(data)
    keys=load(panels/"assignment.json")
    assert digest(data.read_bytes())==keys["source"]
    marks=defaultdict(lambda:defaultdict(list))
    totals=Counter()
    files={}
    for code,sheet in design(cases).items():
        text=display(cases,sheet)
        assert text==(panels/(code+".txt")).read_bytes()
        assert keys["panels"][code]==dict(items=sheet,sha256=digest(text))
        source=answers/(code+".csv")
        values={}
        if source.exists():
            files[code]=digest(source.read_bytes())
            with source.open(encoding="utf8") as f:
                reader=csv.DictReader(f)
                rows=list(reader)
                if reader.fieldnames==F and [r.get("item") for r in rows]==list(sheet):
                    values={r["item"]:r for r in rows}
        for tag,(k,part) in sheet.items():
            v=values.get(tag,{})
            x=single(cases[k],part,v)
            marks[k][part].append(dict(item=tag,sheet=code,recognition=v.get("recognition","missing"),mark=x))
            totals["missing_or_bad"]+=int(not x)
            totals["recognized"]+=int(v.get("recognition")=="yes")
            totals[x[0] if x else "invalid"]+=1
    results={q:count(records) for q,records in marks.items()}
    for r in results.values():
        totals["surviving_marks"]+=sum(bool(x) for x in r["calls"].values())
        for k,v in r["edges"].items():
            totals["original" if k in KEYS[:2] else "crossed"]+=v
    ok=totals["original"]>=8 and totals["original"]>totals["crossed"]
    print(totals,"proceed" if ok else "stop")
    put(out,encoded(dict(files=files,results=results,totals=totals,proceed=ok)))


if __name__=="__main__":
    {"make":make,"score":score}[sys.argv[1]](*map(Path,sys.argv[2:]))
