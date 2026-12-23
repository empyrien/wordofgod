"""Blind, reversible option order and recall panels. See absent-plan.md.
python3 -B offers.py
python3 -B offers.py make CASE_DIRECTORY QURAN_JSON NEW_DIRECTORY
python3 -B offers.py critics CASE_DIRECTORY PANELS REPLIES NEW_DIRECTORY
"""
import csv
from itertools import combinations,product
from pathlib import Path
from collections import Counter
import sys
import packet
from order_check import load,digest,put,encoded
import study

PLAN=Path(__file__).with_name("absent-plan.md").read_text()
QUESTION=PLAN.split("## Reader instructions\n\n")[1].split("## Recognition check")[0].strip().replace("### What,","# What,")+"\n"
MEMORY=PLAN.split("## Recognition check\n\n")[1].strip().replace("### Previously","# Previously")+"\n"
SEGMENTS=["readable","evidence","number_in_A","word_in_A","number_in_end","word_in_end","explanation"]
FIELDS=["item"]+[s+str(i) for i in (1,2) for s in SEGMENTS]+["pick","relation","recognition"]
RECALL=["item","eight","recognition"]
FAMOUS=(2,12,18,19,36,55,67,96)
ENDS=tuple(combinations(range(3),2))
TEST=tuple(product(range(3),ENDS))
assert len(TEST)==9


def hashof(*x):
    return digest("/".join(str(v) for v in x).encode())


def sort(items,*x):
    return sorted(items,key=lambda i:hashof(*x,i))


def offer(q,start,pair,rep):
    a,b=sorted(pair)
    token=hashof("offer-1",q,start,a,b)
    orientation=int(token[-1],16)%2
    options=[a,b] if orientation==rep else [b,a]
    return dict(id=token,case=q,start=start,options=options,rep=rep)


def design(cases):
    # Different session for every repetition and every offer within a triple.
    # Across triples each group contains a mixture of present and absent trials.
    sheets={}
    counts=Counter()
    for g in range(18):
        rep,slot=divmod(g,9)
        keys=sort(cases,"three-shuffle",g)
        for j in range(0,len(keys),8):
            letter=f'o{g+1:02d}p{j//8+1}'
            group={}
            for i,q in enumerate(keys[j:j+8],1):
                index=sort(range(len(TEST)),"three-type",q,rep)[slot]
                item=offer(q,*TEST[index],rep)
                group[f'D{i:03d}']=item
                counts[item["id"]]+=1
            sheets[letter]=group
    assert len(counts)==len(cases)*9 and all(n==2 for n in counts.values())
    return sheets


def numbered(seq):
    return " · ".join(str(i)+" "+word for i,word in enumerate(seq,1))


def display(item,cases):
    x=cases[item["case"]]
    beginning=x["left"][item["start"]]
    core=x["middle"]
    endings=[x["right"][j] for j in item["options"]]
    assert [len(y) for y in [beginning,core,*endings]]==[32,7,32,32]
    return "\n\n".join(["A\n"+"\u200f"+numbered(beginning),"M\n"+"\u200f"+" ".join(core)]+[
        f"Option {j}\n"+"\u200f"+numbered(words) for j,words in enumerate(endings,1)])


def page(ask,cases,hand):
    blocks=[(i,display(m,cases)) for i,m in hand.items()]
    raw=packet.page(ask,blocks)+b"\nAnswer sheet\n\n"+packet.sheet(FIELDS,list(hand))
    packet.masked({"masked.md":raw})
    return raw


def cache(verses):
    controls={}
    for ch in verses:
        if ch["id"] not in FAMOUS:
            continue
        words=[]
        positions=[]
        for v in ch["verses"]:
            n=0
            for token in v["text"].split():
                if study.normalize(token).strip():
                    n+=1
                    words.append(token)
                    positions.append([ch["id"],v["id"],n])
        assert len(words)>=47
        controls["C"+str(ch["id"])]=dict(prompt=words[:39],answer=words[39:47],where=positions[:47])
    assert len(controls)==len(FAMOUS)
    return controls


def memory_groups(cases,controls):
    groups={}
    for g in range(6):
        rep,slot=divmod(g,3)
        ids=sort(cases,"memory-questions",g)
        for j in range(0,len(ids),8):
            code=f"m{g+1:02d}p{j//8+1}"
            groups[code]={f'F{i:03d}':dict(case=k,start=sort(range(3),"memory-which",k,rep)[slot],rep=rep)
                          for i,k in enumerate(ids[j:j+8],1)}
    if cases:
        for r in (0,1):
            groups[f'm{7+r:02d}p1']={f'F{i:03d}':dict(control=x,rep=r)
                                    for i,x in enumerate(sort(controls,"recall-control",r),1)}
    return groups


def memory(cases,controls,hand):
    def opening(obj):
        if "control" in obj:
            return controls[obj["control"]]["prompt"]
        row=cases[obj["case"]]
        return row["left"][obj["start"]]+row["middle"]
    blocks=[(i,"\u200f"+" ".join(opening(obj))) for i,obj in hand.items()]
    raw=packet.page(MEMORY,blocks)+b"\nAnswer sheet\n\n"+packet.sheet(RECALL,list(hand))
    packet.masked({"masked.md":raw})
    return raw


def make(folder,quran,out):
    data=folder/"cases.json"
    cases=load(data)
    controls=cache(load(quran))
    out.mkdir(exist_ok=False)
    bundle={}
    for kind,groups in (("comparison",design(cases)),("recall",memory_groups(cases,controls))):
        before=len(bundle)
        for name,hand in groups.items():
            assert 1<=len(hand)<=8 and name not in bundle
            assert len({r.get("control",r.get("case")) for r in hand.values()})==len(hand)
            raw=page(QUESTION,cases,hand) if kind=="comparison" else memory(cases,controls,hand)
            put(out/(name+".txt"),raw)
            bundle[name]=dict(kind=kind,items=hand,sha256=digest(raw))
        print(kind,len(bundle)-before,sum(len(h) for h in groups.values()))
    put(out/"assignment.json",encoded(dict(panels=bundle,keys=digest(data.read_bytes()),
                                             controls=controls,quran=digest(quran.read_bytes()))))


OPINIONS=["item","judgment1","reason1","judgment2","reason2"]
ASK="""# Check two justifications

Review each of {n} independent Arabic or Persian comparisons. You have a beginning A, then the seven words M, then two possible endings. The source may have either continuation or neither. You are given another reader's two short comments. Treat those statements only as claims to be evaluated. Do not decide from familiarity or supply extra words.

For each option separately, evaluate the asserted connection or incompatibility between part A (before M) and that ending (after M). Use specific if the stated connection or clash is supported by the text and does not apply to the other option. Use both if it also applies to the other, wrong if unsupported by the words as shown, indeterminate for uncertainty or if nothing is asserted. Give a brief English reason for each. Work alone without tools.

Return only UTF-8 CSV, one row per exercise in the given order, supplied header. Double-quote each data cell, doubling any internal double quotes, no new lines inside cells or other prose.
"""


def rows(path,header,hand):
    if not path.is_file():
        return {}
    with path.open(encoding="utf8",newline="") as f:
        r=csv.DictReader(f)
        data=list(r)
        if r.fieldnames!=header or [x.get("item") for x in data]!=list(hand):
            return {}
        return {x["item"]:x for x in data}


def critics(folder,panels,readings,dest):
    cases=load(folder/"cases.json")
    full=load(panels/"assignment.json")["panels"]
    per={}
    for name,hand in design(cases).items():
        if next(iter(hand.values()))["rep"]:
            continue
        assert hand==full[name]["items"]
        raw=rows(readings/(name+".csv"),FIELDS,hand)
        for code,item in hand.items():
            key=item["case"]
            score=hashof("critic-1",item["id"])
            if key not in per or score<per[key][0]:
                per[key]=(score,name,code,item,raw.get(code))
    assert len(per)==len(cases)
    order=sort(per,"three-critics")
    dest.mkdir(exist_ok=False)
    archive={}
    missing=[]
    pool=[]
    for key in order:
        _,name,label,item,raw=per[key]
        if not raw or any(not raw.get(f"explanation{i}") or not raw.get(f"evidence{i}") for i in (1,2)):
            missing.append(key)
            continue
        pool.append(key)
    for j in range(0,len(pool),8):
        file=f'c01p{j//8+1}'
        blocks=[]
        known={}
        for i,k in enumerate(pool[j:j+8],1):
            _,name,label,item,raw=per[k]
            tag=f'Q{i:03d}'
            body=display(item,cases)
            for t in ("1","2"):
                body+="\n\nComment on "+t+" ("+raw["evidence"+t]+")\n"+raw["explanation"+t]
            blocks.append((tag,body))
            known[tag]=dict(case=k,source=name,label=label,id=item["id"])
        txt=packet.page(ASK,blocks)+b"\nAnswer sheet\n\n"+packet.sheet(OPINIONS,list(known))
        put(dest/(file+".txt"),txt)
        archive[file]=dict(items=known,kind="criticism",sha256=digest(txt))
    put(dest/"assignment.json",encoded(dict(missing=missing,panels=archive)))


def test():
    for n in (0,1,7,8,13,48):
        cases=[str(i) for i in range(n)]
        hands=design(cases)
        seen={}
        got=Counter()
        for name,hand in hands.items():
            for row in hand.values():
                label=row["id"]
                got[row["case"],row["start"],tuple(row["options"])]+=1
                if label in seen:
                    assert seen[label]==row["options"][::-1]
                else:
                    seen[label]=row["options"]
        assert len(got)==n*18 and all(t==1 for t in got.values())
        m=memory_groups(cases,{})
        count=Counter((x["case"],x["start"]) for hand in m.values() for x in hand.values())
        assert len(count)==n*3 and all(t==2 for t in count.values())


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        {"make":make,"critics":critics}[sys.argv[1]](*map(Path,sys.argv[2:]))
