"""Tally submitted transcriptions of hard junctions. See reading-copies-plan.md.
python3 -B copy_scores.py trial OUT.json
"""
import csv
import sys
from collections import Counter
from pathlib import Path

from order_check import load, encoded, put, digest
from study import normalize


def fold(s):
    # Uncertain or missing inner letters block a match. Do not bridge lacunae.
    return "|".join("".join(normalize(t).split()) for t in
                    s.replace("…","|").replace("---","|").replace("—","|").replace("...","|").split("|"))


def table(trial,out):
    folder=trial/"copy-readings"
    overall=load(folder/"sheet.json")
    target={}
    for row in load(trial/"far"/"window32.json").values():
        for i,r in enumerate(row["sources"]):
            middle=row["shown"]["middle"][i]
            right=row["shown"]["right"][i]
            left=row["shown"]["left"][i]
            assert len(middle)==7
            if r["pin"] in overall["layout"]:
                target[r["pin"]]={"before":" ".join(left[-2:]),"middle":" ".join(middle),
                                  "after":" ".join(right[:2])}
    assert len(target)==11
    long_ending=Counter()
    counts=Counter()
    for k in target:
        target[k]["results"]=[]
    control=[]
    for name,batch in overall["batches"].items():
        audit=load(folder/(name+".json"))
        for tag,bundle in batch.items():
            path=folder/(name+"-"+tag+".tsv")
            items=bundle["items"]
            assert audit[tag]["prompt"]==bundle["prompt"]
            trans={}
            if path.exists():
                assert digest(path.read_bytes())==audit[tag]["response"]
                with path.open() as stream:
                    trans={x["id"]:x for x in csv.DictReader(stream,delimiter="\t")}
                assert set(trans)==set(items)
            for ident,meta in items.items():
                vote=trans.get(ident,{"text":"","confidence":"missing"})
                reading=fold(vote["text"])
                pin=meta["pin"]
                key="narrow" if meta["narrow"] else "full"
                entry=dict(file=path.name,item=ident,width=key,confidence=vote["confidence"])
                if pin=="BB00011":
                    entry["alif"]=fold("وابعثته") in reading
                    entry["no_alif"]=fold("وبعثته") in reading
                    control.append(entry)
                    continue
                obj=target[pin]
                before,middle,after=map(fold,(obj["before"],obj["middle"],obj["after"]))
                entry.update(before=before in reading,middle=middle in reading,after=after in reading,
                             junction=middle+after in reading,all=before+middle+after in reading)
                counts[key+" examined"]+=1
                for which in ("before","middle","after","junction","all"):
                    counts[key+" "+which]+=int(entry[which])
                if key=="full" and entry["after"]:
                    long_ending[pin]+=1
                obj["results"].append(entry)
    assert len(control)==4
    for pin,v in target.items():
        assert Counter(r["width"] for r in v["results"])=={"narrow":2,"full":2}
        print(pin," ".join("".join(k if e[z] else "-" for k,z in zip("LMRJA",("before","middle","after","junction","all")))
                             for e in sorted(v["results"],key=lambda r:r["width"])))
    print(counts)
    print("BB00011",sum(x["alif"] for x in control),sum(x["no_alif"] for x in control))
    put(out,encoded(dict(items=target,control=control,counts=counts,long_endings=long_ending)))


if __name__=="__main__":
    table(*map(Path,sys.argv[1:]))
