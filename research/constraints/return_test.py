"""Transfer editor-matched codes by left title, comparing actual same-title alternatives."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

sys.dont_write_bytecode=True
from gloss import CASE, BEFORE, THREE, DIGITS, SNAPSHOT, records, paragraphs, normalize, without_notes, abjad, indices

HERE=Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE/(name+".json")).read_text(encoding="utf8"))


def study(folder):
    scored=load("score")["rows"]
    pred=load("predictions")["predictions"]
    tied=defaultdict(set)
    for k,row in scored.items():
        t=pred[k]
        if row["near"]["outcome"]=="correct" and t["left"] in BEFORE:
            tied[t["left"],tuple(t["parts"])].add(row["reading"])
    rows=[t for t in load("transfer")["targets"] if t["title"]]
    titles={t["ctx"][0] for t in rows if t["ctx"][0] in BEFORE}
    numeric,byword=indices({tuple(t["parts"]) for t in rows})
    possible=defaultdict(set)
    for pin,m,raw in records(folder,"BH"):
        if THREE.search(raw.decode("utf8")) or CASE.search(raw.decode("utf8")):
            continue
        for line in paragraphs(raw):
            for part in DIGITS.split(without_notes(line)):
                words=normalize(part).split()
                for i,title in enumerate(words):
                    if title not in titles:
                        continue
                    for n in (1,2):
                        candidate=words[i+1:i+1+n]
                        if len(candidate)!=n:
                            continue
                        codes=numeric.get(tuple(map(abjad,candidate)),set())
                        if n==1:
                            codes=codes|byword.get(candidate[0],set())
                        for code in codes:
                            possible[title,code].add(" ".join(candidate))
    for t in rows:
        key=(t["ctx"][0],tuple(t["parts"]))
        t["successful_readings"]=sorted(tied[key])
        t["same_title_alternatives"]=sorted(possible[key])
    return dict(commit=SNAPSHOT["commit"],cases=rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    a.out.write_text(json.dumps(study(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
