"""Extract agreements from public readings. No image generation or text repair.
python3 -B near_table.py COLLECTION trial OUT.json
"""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import re
import sys

from actions import inclusion
from copy_scores import fold
from order_check import load,digest,put,encoded
from study import normalize

PIVOTS=["مواقع الفتن فصبرا صبرا في ذكر بحر","زعم انه لم يقتل فقد نسي حكم"]
MARKS={"T1":["ولهالكبري","والكبري"],"T2":["والحقائق","ولهالحقائق"],
       "T3":["والسموات","ولهالسموات"],"T4":["وما","ومااعلي"],
       "P1":["وابعثته","وما بعثته","وبعثته"],
       "P2":["وامته","وماامته"],"P3":["وان اذكر","وما ان اذكر"],
       "P4":["وما عملت","وما علمت","واعملت","واعلمت"]}
PRINT=PIVOTS+["فصبرا صبرا","العون","العدن","العدل","رجالا","دجالا","الجنة والنار",
              "مخلوقين","مخلوقة","عليهما","الجنة و عليما"]
PRIMARY={"T1":"ولهالكبري","T2":"والحقائق","T3":"والسموات","T4":"وما","P1":"وابعثته",
         "P2":"وامته","P3":"وان اذكر","P4":"وما عملت"}


def blocks(txt):
    # no continuous matches across unrecognized words or partial lines
    for piece in re.split(r"…|—|\.{2,}|[?؟]|\n|\||/",txt):
        seq=normalize(piece).split()
        if seq:
            yield seq


def triples(txt):
    return {" ".join(line[i:i+3]) for line in blocks(txt) for i in range(len(line)-2)}


def make(collection,trial,dest):
    target=defaultdict(set)
    for pin,_,ps in inclusion.readings(collection):
        if pin in ("BB00412","BB00268","BB00303"):
            for _,txt in ps:
                target[pin].update(triples(txt))
    assert len(target)==3
    directory=trial/"near-reads"
    manifest=load(directory/"sheet.json")
    rows=defaultdict(list)
    for name,items in manifest["batches"].items():
        info=load(directory/(name+".json"))
        for who,cards in items.items():
            log=info[who]
            assert log["prompt"]==cards["prompt"]
            file=directory/(name+"-"+who+".tsv")
            readings={}
            if log["status"]=="sealed":
                assert log["response"]==digest(file.read_bytes())
                with file.open() as f:
                    readings={x["id"]:x for x in csv.DictReader(f,delimiter="\t")}
                assert set(readings)==set(cards["items"])
            for ident,item in cards["items"].items():
                k=item["pin"]
                x=readings.get(ident,{})
                txt=x.get("text","")
                width="word" if item["narrow"] else "wider"
                details=dict(file=file.name,id=ident,width=width,confidence=x.get("confidence","missing"))
                words=fold(txt)
                if k[0] in "PTMZ":
                    group=MARKS.get(k,PRINT)
                    details["read"]=[p for p in group if fold(p) in words]
                if k[0] in "GH":
                    features=triples(txt)
                    details["pivot"]=[p for p in PIVOTS if fold(p) in words]
                    details["triples"]={p:sorted(v&features) for p,v in target.items()}
                rows[k].append(details)
    assert len(rows)==24 and all(len(v)==4 for v in rows.values())
    matches={}
    for k,entries in rows.items():
        if k[0] in "PTMZ":
            counts={p:Counter(v["width"] for v in entries if p in v["read"])
                    for p in MARKS.get(k,PRINT)}
            yes=[p for p,x in counts.items() if sum(x.values())>=3 and len(x)==2]
            matches[k]=dict(count=counts,concordant=yes)
    for k in sorted(matches):
        print(k," | ".join(p+" "+str(sum(x.values())) for p,x in matches[k]["count"].items() if x))
    put(dest,encoded(dict(entries=rows,totals=matches,
                          primary={k:v in matches[k]["concordant"] for k,v in PRIMARY.items()})))


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
