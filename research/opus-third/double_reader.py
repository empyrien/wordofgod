"""Independent readings of the two-boundary comparison, see double-plan.md.
python3 -B double_reader.py make trial NEW
python3 -B double_reader.py score trial PANELS READINGS NEW.json
"""
from collections import Counter,defaultdict
from math import prod
from pathlib import Path
import csv
import sys

from double import LABELS, PAIRS, show, sha, board
from order_check import load,encoded,put,digest
import packet
import read_order as reader

ASK=reader.ASK.replace("across the middle, or of what breaks and why.",
    "between separated parts of the passage, or of what breaks and why. "
    "Identify which words are connected. If no link is clear, say so.")


def design(cases):
    decks={}
    seen=Counter()
    for g in range(16):
        order=sorted(cases,key=lambda q:sha(f"double-deal/{g}/{q}"))
        for start in range(0,len(order),6):
            code=f'f{g//8+1:02d}p{g%8+1}q{start//6+1}'
            items={}
            for i,q in enumerate(order[start:start+6],1):
                v=sorted(LABELS,key=lambda k:sha(f"double-mode/{q}/{g//8}/{k}"))[g%8]
                items[f'S{i:03d}']=[q,v]
                seen[q,v]+=1
            decks[code]=items
    assert seen==Counter({(q,v):2 for q in cases for v in LABELS})
    return decks


def build_input(hand,cases):
    assert 0<len(hand)<=6 and len(hand)==len({q for q,v in hand.values()})
    blocks=[]
    for tag,(q,variant) in hand.items():
        seq=show(cases[q]["pieces"],variant)
        assert 78<=len(seq)<=126
        assert [packet.show(w) for w in seq]==seq
        blocks.append((tag,packet.numbered([(None,None,w) for w in seq])))
    raw=packet.page(ASK,blocks)+b'\nAnswer sheet\n\n'+packet.sheet(reader.FIELDS,list(hand))
    packet.masked({"sheet.md":raw})
    return raw


def make(trial,out):
    base=trial/"double1"/"cases.json"
    cases=load(base)
    out.mkdir(exist_ok=False)
    key={}
    for label,hand in design(cases).items():
        raw=build_input(hand,cases)
        key[label]=dict(items=hand,sha256=digest(raw))
        put(out/(label+".txt"),raw)
    put(out/"assignment.json",encoded(dict(source=digest(base.read_bytes()),panels=key)))
    print(len(key),"sheets,",sum(len(x["items"]) for x in key.values()),"readings")


def sweep(cases,panels,answers):
    packet_key=load(panels/"assignment.json")["panels"]
    answers_by_id=defaultdict(lambda:defaultdict(list))
    checksums={}
    assert set(design(cases))==set(packet_key)
    for name,hand in design(cases).items():
        assert hand==packet_key[name]["items"]
        shown=build_input(hand,cases)
        assert shown==(panels/(name+".txt")).read_bytes()
        assert digest(shown)==packet_key[name]["sha256"]
        source=answers/(name+".csv")
        rows=[]
        if source.is_file():
            checksums[name]=digest(source.read_bytes())
            with source.open(encoding="utf8") as f:
                inp=csv.DictReader(f)
                if inp.fieldnames==reader.FIELDS:
                    rows=list(inp)
                    if [r.get("item") for r in rows]!=list(hand):
                        rows=[]
        values={r["item"]:r for r in rows}
        for tag,(q,v) in hand.items():
            row=values.get(tag,{})
            seq=show(cases[q]["pieces"],v)
            ok=bool(row and row.get("point") is not None and reader.validate(row,seq))
            answers_by_id[q][v].append(dict(sheet=name,item=tag,vote=row["coherent"] if ok else "missing",
                                               recognition=row.get("recognition","missing"),
                                               point=row.get("point",""),valid=ok))
    return checksums,answers_by_id


def evaluate(z,answers,seen,optimistic=False):
    def passed(v):
        votes=[r["vote"] for r in answers[v]]
        assert len(votes)==2
        return set(votes)<=({"yes","missing"} if optimistic else {"yes"})
    choices={x:passed(x) and passed(y) for x,y in PAIRS}
    ranked=[r["routes"][0] for r in z["options"]]
    best_other=next(x for x in ranked if x!="ACX")
    kinds={"original":PAIRS[0],"switched":tuple(v for v in LABELS if v not in PAIRS[0])}
    return dict(readable={k:sum(passed(v) for v in keys) for k,keys in kinds.items()},
                arrangement=choices,accepted=sum(choices.values()),
                original_only=choices["ACX"] and sum(choices.values())==1,
                top=choices[ranked[0]],top_alternative=choices[best_other],any_alternative=any(
                    choices[x] for x,y in PAIRS[1:]),
                reattested=[v for v in kinds["switched"] if seen[v]])


def summarize(cases,kept,mode):
    values=[row[mode] for row in kept.values()]
    return dict(n=len(values),mechanical=board([cases[q] for q in kept]),
                readable_original_hist=Counter(r["readable"]["original"] for r in values),
                readable_switched_hist=Counter(r["readable"]["switched"] for r in values),
                ways_hist=Counter(r["accepted"] for r in values),
                count_zero=sum(r["accepted"]==0 for r in values),
                ways=prod(r["accepted"] for r in values) if values else None,
                **{k:sum(r[k] for r in values) for k in
                    ("original_only","top","top_alternative","any_alternative")})


def score(trial,panels,answers,out):
    base=trial/"double1"/"cases.json"
    assert digest(base.read_bytes())==load(panels/"assignment.json")["source"]
    cases=load(base)
    attested=load(trial/"double-attested.json")["all_hits"]
    hashes,values=sweep(cases,panels,answers)
    entries={}
    for q,z in cases.items():
        votes=[r for rows in values[q].values() for r in rows]
        assert len(votes)==16
        entries[q]=dict(author=z["author"],votes=values[q],shared=z["shared"],
                        recognition=any(v["recognition"]=="yes" for v in votes),
                        missing=sum(v["vote"]=="missing" for v in votes),
                        definite=evaluate(z,values[q],attested[q]),
                        optimistic=evaluate(z,values[q],attested[q],True))
    groups={"all":entries,"without_recognition":{q:z for q,z in entries.items() if not z["recognition"]},
            "no_common_listing":{q:z for q,z in entries.items() if not z["shared"]},
            "no_other_attestation":{q:z for q,z in entries.items() if not z["definite"]["reattested"]}}
    stats={k:{mode:summarize(cases,v,mode) for mode in ("definite","optimistic")} for k,v in groups.items()}
    put(out,encoded(dict(hashes=hashes,entries=entries,stats=stats)))
    print(len(hashes),"sheets",sum(z["missing"] for z in entries.values()),"missing")
    print(stats["all"]["definite"])


if __name__=="__main__":
    {"make":make,"score":score}[sys.argv[1]](*map(Path,sys.argv[2:]))
