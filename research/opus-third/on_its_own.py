"""Individual in-order assessment after the forced-choice test.
See without-options-plan.md for the fixed population and contrasts.
python3 -B on_its_own.py make trial NEW
python3 -B on_its_own.py check trial COLLECTION NEW.json
python3 -B on_its_own.py score trial PANELS ANSWERS NEW.json
"""
import csv
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import sys

from actions import inclusion
from check_context import direct
from more_context import sign
from order_check import load, encoded, put, digest
import packet
import read_order as reader
import study

MODES = ("AX","BY","AY","BX","swapA","swapB")
LABELS = ("original","crossed","broken")
GROUP = {m:LABELS[i//2] for i,m in enumerate(MODES)}


def shuffle(items,*fields):
    def key(label):
        return sha256("/".join(map(str,["single-order-1",*fields,label])).encode()).hexdigest()
    return sorted(items,key=key)


def reversed_blocks(seq):
    assert len(seq)==32
    return [word for i in reversed(range(0,32,4)) for word in seq[i:i+4]]


def displays(row):
    (a,b),(x,y),(m,n) = [row["shown"][k] for k in ("left","right","middle")]
    assert m==n and len(m)==7 and a[-1]!=b[-1] and x[0]!=y[0]
    d=dict(AX=a+m+x,BY=b+m+y,AY=a+m+y,BX=b+m+x,
           swapA=reversed_blocks(a)+m+reversed_blocks(x),
           swapB=reversed_blocks(b)+m+reversed_blocks(y))
    for k,v in d.items():
        assert len(v)==71 and v[32:39]==m
        assert [packet.show(w) for w in v]==v
    assert all(Counter(d[k])==Counter(d["swap"+k[0]]) for k in ("AX","BY"))
    return d


def design(cases):
    # Each group contains one version per pair and each half includes all six versions.
    by_author={k:[q for q,r in cases.items() if r["author"]==k] for k in ("BB","BH")}
    assert all(len(x)==32 for x in by_author.values())
    decks={}
    count=Counter()
    for g in range(12):
        name="d"+str(g+1).zfill(2)
        order={q:shuffle(MODES,"version",g//6,q)[g%6] for q in cases}
        hands=[shuffle(qs,"distribution",g,k) for k,qs in by_author.items()]
        for j in range(8):
            code=name+"p"+str(j+1)
            ids=shuffle(hands[0][j::8]+hands[1][j::8],"order",code)
            assert len(set(ids))==8
            entry={}
            for i,q in enumerate(ids,1):
                tag="S"+str(i).zfill(3)
                entry[tag]=[q,order[q]]
                count[q,order[q]]+=1
            decks[code]=entry
    assert len(count)==len(cases)*6 and set(count.values())=={2} and len(decks)==96
    return decks


def build_input(hand,cases):
    blocks=[]
    for tag,(q,variant) in hand.items():
        seq=displays(cases[q])[variant]
        blocks.append((tag,packet.numbered([(None,None,w) for w in seq])))
    raw=packet.page(reader.ASK,blocks)+b'\nAnswer sheet\n\n'+packet.sheet(reader.FIELDS,list(hand))
    packet.masked({"sheet.md":raw})
    return raw


def make(trial,out):
    base=trial/"far"/"window32.json"
    cases=load(base)
    out.mkdir(exist_ok=False)
    key={}
    for label,hand in design(cases).items():
        raw=build_input(hand,cases)
        key[label]=dict(items=hand,sha256=digest(raw))
        put(out/(label+".txt"),raw)
    put(out/"assignment.json",encoded(dict(source=digest(base.read_bytes()),panels=key)))
    print(len(key),"sheets,",sum(len(x["items"]) for x in key.values()),"readings")


def check(trial,collection,out):
    """Search every complete record, even those supplying a text or excluded from pair selection."""
    cases=load(trial/"far"/"window32.json")
    starts=defaultdict(lambda:defaultdict(list))
    occurrences={q:{mode:[] for mode in MODES} for q in cases}
    for q,row in cases.items():
        for mode,words in displays(row).items():
            starts[words[0]][tuple(words)].append((q,mode))
    visited=0
    for pin,family,pars in inclusion.readings(collection):
        visited+=1
        seq,pos=[],[]
        for n,text in pars:
            number=0
            for j,sub in enumerate(study.OMISSION.split(text)):
                if j:
                    seq.append(None)
                    pos.append(None)
                for chunk in sub.split():
                    for w in direct(chunk):
                        number+=1
                        seq.append(w)
                        pos.append([n,number])
        for i,word in enumerate(seq):
            if word in starts and i+71<=len(seq):
                keys=starts[word].get(tuple(seq[i:i+71]),())
                for q,mode in keys:
                    occurrences[q][mode].append(dict(pin=pin,family=family,start=pos[i],end=pos[i+70]))
    assert visited==12312
    entries=Counter()
    for q,v in occurrences.items():
        for j,mode in enumerate(MODES[:2]):
            a=cases[q]["sources"][j]
            assert any(x["pin"]==a["pin"] and x["start"]==a["positions"][0] and
                       x["end"]==a["positions"][-1] for x in v[mode])
        for mode,hits in v.items():
            entries[GROUP[mode]]+=int(bool(hits))
    put(out,encoded(dict(records=visited,attested=entries,locations=occurrences)))
    print(visited,dict(entries))


def sweep(cases,panels,answers):
    packet_key=load(panels/"assignment.json")["panels"]
    answers_by_id=defaultdict(lambda:defaultdict(list))
    checksums={}
    for name,hand in design(cases).items():
        assert hand==packet_key[name]["items"]
        shown=build_input(hand,cases)
        assert shown==(panels/(name+".txt")).read_bytes()
        assert digest(shown)==packet_key[name]["sha256"]
        source=answers/(name+".csv")
        values={}
        if source.is_file():
            with source.open(encoding="utf8") as f:
                inp=csv.DictReader(f)
                assert inp.fieldnames==reader.FIELDS
                rows=list(inp)
            checksums[name]=digest(source.read_bytes())
            assert [x.get("item") for x in rows]==list(hand)
            values={r["item"]:r for r in rows}
        for tag,(q,v) in hand.items():
            row=values.get(tag,{})
            ok=(row.get("coherent") in ("yes","no","uncertain")
                and row.get("recognition") in ("yes","no") and None not in row
                and (row.get("gloss") or "").strip() and (row.get("link") or "").strip())
            point=row.get("point") or ""
            answers_by_id[q][v].append(dict(sheet=name,item=tag,vote=row["coherent"] if ok else "missing",
                                               recognition=row.get("recognition","missing"),
                                               point=point,format_ok=bool(ok and row.get('point') is not None and reader.validate(row,range(71)))))
    return checksums,answers_by_id


def summary(cases):
    points=defaultdict(Counter)
    table=defaultdict(Counter)
    previous=defaultdict(Counter)
    votes=defaultdict(Counter)
    totals=defaultdict(Counter)
    changed=Counter()
    for r in cases:
        passed=Counter()
        for version,obj in r["versions"].items():
            cat=GROUP[version]
            totals[cat]["presentations"]+=1
            totals[cat]["both_yes"]+=int(obj["pass"])
            totals[cat]["optimistic"]+=int(obj["could"])
            totals[cat]["agreement"]+=int(obj["agree"])
            passed[cat]+=int(obj["pass"])
            for q in obj["votes"]:
                votes[cat][q["vote"]]+=1
                if q["point"].isdecimal():
                    points[cat][q["point"]]+=1
        a,b=passed["original"],passed["crossed"]
        table[str(a)][str(b)]+=1
        prior=r["paired"]
        previous[prior]["pairs"]+=1
        previous[prior]["original_"+str(a)]+=1
        previous[prior]["crossed_"+str(b)]+=1
        changed["more" if a>b else ("less" if b>a else "equal")]+=1
    changed["p"]=sign(changed["more"],changed["less"])
    return dict(pairs=len(cases),counts=totals,matrix=table,previous=previous,sign=changed,
                votes=votes,points=points)

def decision(cases,best=False):
    wins,losses=0,0
    totals=Counter()
    for row in cases:
        passed=Counter()
        for v,obj in row["versions"].items():
            cat=GROUP[v]
            possible=best==(cat=="original")
            passed[cat]+=int(obj["could"] if possible else obj["pass"])
        totals.update(passed)
        wins+=passed["original"]>passed["crossed"]
        losses+=passed["crossed"]>passed["original"]
    pv=sign(wins,losses)
    sensitivity=totals["original"]>=96 and totals["broken"]<=16
    return dict(counts=totals,gain=wins,loss=losses,p=pv,sensitive=sensitivity,
                specific=sensitivity and totals["crossed"]<=32 and wins>losses and pv<=0.01)


def score(trial,panels,answers,out):
    base=trial/"far"/"window32.json"
    assert digest(base.read_bytes())==load(panels/"assignment.json")["source"]
    cases=load(base)
    prior=load(trial/"far-results.json")["rows"]
    hashes,values=sweep(cases,panels,answers)
    entries={}
    badpoints=0
    for q,row in cases.items():
        info=dict(author=row["author"],paired=prior[q]["32"]["result"],versions={})
        recognized=False
        for v in MODES:
            votes=values[q][v]
            assert len(votes)==2
            status=[k["vote"] for k in votes]
            recognized|=any(k["recognition"]=="yes" for k in votes)
            badpoints+=sum(not k["format_ok"] and k["vote"]!="missing" for k in votes)
            info["versions"][v]={"votes":votes, "pass":status==["yes","yes"],
                                 "could":set(status)<={"yes","missing"},
                                 "agree":status[0]==status[1]!="missing"}
        info["recognized"]=recognized
        entries[q]=info
    allrows=list(entries.values())
    stats={"all":summary(allrows)}
    for label in ("BB","BH"):
        stats[label]=summary([x for x in allrows if x["author"]==label])
    stats["without recognition"]=summary([x for x in allrows if not x["recognized"]])
    weak=decision(allrows)
    strong=decision(allrows,True)
    put(out,encoded(dict(hashes=hashes,invalid_point=badpoints,rows=entries,totals=stats,
                         worst=weak,best=strong)))
    print(len(hashes),"sheets.",badpoints,"invalid points.")
    print("range",weak,strong)
    print(stats["all"]["previous"])


def unit_tests():
    a,b=["A"]*32,["B"]*32
    x,y=["X"]*32,["Y"]*32
    mid=["M"]*7
    item=dict(shown=dict(left=[a,b],middle=[mid,mid],right=[x,y]))
    assert displays(item)["AY"]==a+mid+y
    assert displays(item)["BX"]==b+mid+x
    assert reversed_blocks(list(range(32)))[:7]==[28,29,30,31,24,25,26]
    assert reversed_blocks(reversed_blocks(list(range(32))))==list(range(32))
    def entry(pass_good,pass_cross,pass_broken):
        return {"versions":{v:{"pass":u,"could":u} for v,u in zip(MODES,[pass_good]*2+[pass_cross]*2+[pass_broken]*2)}}
    rows=[entry(True,False,False) for _ in range(48)]+[entry(False,False,False) for _ in range(16)]
    assert decision(rows)["specific"] and decision(rows,True)==decision(rows)
    rows[0]["versions"]["AX"]["pass"]=False
    assert not decision(rows)["sensitive"] and decision(rows,True)["specific"]
    assert not decision([entry(True,True,False) for _ in range(64)])["specific"]
    print("Synthetic cases passed")


if __name__=="__main__":
    unit_tests()
    if len(sys.argv)>1:
        {"make":make,"check":check,"score":score}[sys.argv[1]](*map(Path,sys.argv[2:]))
