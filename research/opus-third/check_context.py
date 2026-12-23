"""Audit pair matching from displayed strings, independent of the compact tape and original scorer.

python3 -B check_context.py COLLECTION trial [SCORED_FILE]
"""
import csv
import json
from collections import Counter,defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
import re
import sys

import packet
import study
from actions import inclusion

def data(path):
    return json.loads(path.read_text())

def grams(seq,n):
    return (tuple(seq[i:i+n]) for i in range(len(seq)+1-n))

def sequences(row):
    return [row["shown"]["left"][i]+row["shown"]["middle"][i]+row["shown"]["right"][i] for i in (0,1)]

def verify(collection,trial):
    folder=trial/"far"
    key=data(folder/"assignment.json")
    shorter=data(folder/"window10.json")
    longer=data(folder/"window32.json")
    assert len(shorter)==len(longer)==key["kept"]==64
    assert Counter(r["author"] for r in longer.values())=={"BH":32,"BB":32}
    exclude=set(data(trial/"both1"/"summary.json")["removed"])
    exclude.update(inclusion.GROUPS[p]["main"] for p in ("BB00078","BH00004","BH00033","BH00074","BH00217"))
    for name in ("orders","anchors"):
        for row in data(trial/"acts1"/(name+".json")):
            if row["panel"] in ("BB","BH"):
                exclude.add(row["family"])
    past=set()
    for name in ("calibration","early"):
        for row in data(trial/"both1"/(name+".json")):
            exclude.update(x["family"] for x in row["sources"])
            for seq in sequences(row):
                past.update(grams(seq,7))
    assert set(key["removed"])==exclude
    positions={}
    middles=set()
    used=set()
    chosen=set()
    for label,row in longer.items():
        lo=sequences(row)
        sh=sequences(shorter[label])
        middle=tuple(lo[0][32:39])
        assert set(grams(lo[0],7))&set(grams(lo[1],7))=={middle}
        both=set(grams(lo[0],7))|set(grams(lo[1],7))
        assert not both & (past|used)
        used.update(both)
        assert lo[0][31]!=lo[1][31] and lo[0][39]!=lo[1][39]
        assert middle not in middles
        middles.add(middle)
        assert sha256(("far-context-1/"+" ".join(middle)).encode()).hexdigest()==label
        for j in (0,1):
            ref=row["sources"][j]
            assert lo[j][22:-22]==sh[j]
            assert len(lo[j])==len(ref["positions"])==71
            assert ref["positions"][22:-22]==shorter[label]["sources"][j]["positions"]
            assert ref["family"] not in chosen|exclude
            chosen.add(ref["family"])
            assert ref["pin"][:2]==row["author"]
            positions[ref["pin"]]=(ref["family"],ref["positions"],lo[j])
        for seqs,n in ((lo,32),(sh,10)):
            for width in range(1,10):
                totals=[]
                for swapped in (0,1):
                    count=Counter()
                    for j in (0,1):
                        seq=["<"]+seqs[j][:n+7]+seqs[j^swapped][n+7:]+[">"]
                        count.update(grams(seq,width))
                    totals.append(count)
                assert (totals[0]==totals[1])==(width<=8)
    assert len(positions)==128
    # Independently count occurrences in all original paragraphs of the remaining families.
    first={x[0] for x in middles}
    occ=Counter()
    records=0
    for pin,f,paras in inclusion.readings(collection):
        if f in exclude:
            continue
        records+=1
        words=[]
        for n,t in paras:
            i=0
            for j,sub in enumerate(study.OMISSION.split(t)):
                if j:
                    words.append(None)
                for part in sub.split():
                    for word in direct(part):
                        i+=1
                        words.append(([n,i],word) if word else None)
        if pin in positions:
            family,coords,want=positions.pop(pin)
            assert family==f
            start=words.index((coords[0],want[0]))
            assert words[start:start+71]==list(zip(coords,want))
        line=[r[1] if r else None for r in words]
        for i,w in enumerate(line):
            if w in first:
                x=tuple(line[i:i+7])
                if x in middles:
                    occ[x]+=1
    assert not positions and records==key["records"]
    assert set(occ)==middles and set(occ.values())=={2}
    assigned=Counter()
    for name,info in key["panels"].items():
        payload=(folder/(name+".txt")).read_bytes()
        assert sha256(payload).hexdigest()==info["sha256"]
        panels=payload.decode().split("\nAnswer sheet\n")[0]
        tags=re.split(r"\n## (T\d{3})\n\n",panels)
        assert tags[1::2]==list(info["items"])
        authors=Counter()
        for tag,block in zip(tags[1::2],tags[2::2]):
            item=info["items"][tag]
            rid=item["id"]
            assigned[(rid,info["width"],info["rep"])]+=1
            vals=block.strip().split("\n\n")
            assert vals[::2]==["A","B","Middle","X","Y"]
            a,b,m,x,y=[v.split() for v in vals[1::2]]
            row=(shorter if info["width"]==10 else longer)[rid]
            authors[row["author"]]+=1
            original=sorted(sequences(row))
            ox=sorted([a+m+x,b+m+y])==original
            oy=sorted([a+m+y,b+m+x])==original
            assert ox!=oy and ("AX" if ox else "AY")==item["answer"]
        assert authors=={"BB":4,"BH":4}
    assert len(assigned)==256 and set(assigned.values())=={1}
    print("Verified 128 source windows,",records,"records, 64 exact pairs, pooled 1–8-grams, 256 assignments")
    return key


from functools import lru_cache

@lru_cache(maxsize=150000)
def direct(word):
    return tuple(None if w.normal==study.END else packet.show(w.written) for w in study.spell(word))


def recount(trial,results,assignment):
    target=data(results)
    votes=defaultdict(list)
    manifest={}
    for path in sorted((trial/"far-reads").glob("*.json")):
        if path.name=="dispatch.json":
            continue
        manifest.update(data(path))
    assert set(manifest)==set(assignment["panels"])
    for name,sheet in assignment["panels"].items():
        path=trial/"far-reads"/(name+".csv")
        if not path.is_file():
            assert manifest[name]["status"]!="sealed"
            continue
        assert sha256(path.read_bytes()).hexdigest()==manifest[name]["response"]
        for row in csv.DictReader(path.open()):
            ref=sheet["items"][row["item"]]
            votes[ref["id"],sheet["width"]].append(row["pair"]==ref["answer"])
    totals=Counter()
    for label in target["rows"]:
        totals[tuple(votes[label,k]==[True,True] for k in (10,32))]+=1
    old=totals[True,True]+totals[True,False]
    new=totals[True,True]+totals[False,True]
    gain=totals[False,True]
    loss=totals[True,False]
    n=gain+loss
    exact=sum(comb(n,j) for j in range(n+1) if abs(2*j-n)>=abs(gain-loss))/2**n
    main=target["totals"]["all"]
    assert (old,new,gain,loss,exact)==tuple(main[k] for k in ("short","long","gain","loss","p"))
    print("Recount of decisions, discordances and exact test agrees",old,new,gain,loss,exact)


if __name__=="__main__":
    root=Path(sys.argv[2])
    k=verify(Path(sys.argv[1]),root)
    if len(sys.argv)>3:
        recount(root,Path(sys.argv[3]),k)
