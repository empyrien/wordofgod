"""Post-hoc analysis of what readers said motivated their choices. These categories
are self-reports. A 'grammar' label can include rhyme or discourse rather than syntax.
python3 -B reasons.py trial NEW.json
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv
import sys

from order_check import load,encoded,put


def table(trial,out):
    assignment=load(trial/"far"/"assignment.json")
    source=load(trial/"far-results.json")["rows"]
    stats=defaultdict(lambda:defaultdict(Counter))
    rows={}
    for k,x in source.items():
        rows[k]={}
        marked=any(r["recognized"]!="no" for w in ("10","32") for r in x[w]["votes"])
        for w in ("10","32"):
            votes=x[w]["votes"]
            relations=[]
            for r in votes:
                panel=r["panel"]
                file=trial/"far-reads"/(panel+".csv")
                assert panel in assignment["panels"]
                with file.open() as f:
                    row=next(y for y in csv.DictReader(f) if y["item"]==r["item"])
                assert row["relation"]==r["relation"] and row["recognition"]==r["recognized"]
                relations.append(r["relation"])
            groups=[w+"/all",w+"/"+x["author"]]
            if not marked:
                groups.append(w+"/unrecognized")
            n=relations.count("grammar")
            result=x[w]["result"]
            rows[k][w]={"labels":relations,"grammar":n,"result":result,"recognized_case":marked}
            for code in groups:
                stats[code][str(n)+" grammar labels"][result]+=1
                for r in votes:
                    stats[code][r["relation"]+" votes"][r["verdict"]]+=1
    assert len(rows)==64
    print(stats["32/all"])
    put(out,encoded(dict(records=rows,totals=stats)))


if __name__=="__main__":
    table(*map(Path,sys.argv[1:]))
