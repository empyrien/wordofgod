"""Registered exploratory interior extraction and four lexical queries."""
import argparse
from collections import Counter
from pathlib import Path
import json
import re
import sys

sys.dont_write_bytecode = True
from test import analyze_passage, model, normalize, paragraphs, records, SNAPSHOT

PATTERNS = [r"راس كل عشر(?:ة)?", "من الاول في الرابع", "من الثالث في الثاني", "اطرح السبعة"]
REGEX = [re.compile(r"(?<!\S)[وف]?(?:"+p+r")(?!\S)") for p in PATTERNS]

def run(folder):
    hits=[]
    counts=Counter()
    passages={}
    for pin,_,raw in records(folder):
        rows=[normalize(p) for p in paragraphs(raw)]
        if not rows:
            continue
        counts[pin[:2]]+=1
        for i,s in enumerate(rows,1):
            found=[j+1 for j,r in enumerate(REGEX) if r.search(s)]
            if found:
                hits.append([pin,i,found])
        if pin in {"BH00020","BH00001"}:
            passages[pin]=[s.replace(" ","") for s in rows]
    assert "العناصرالاربعة" in passages["BH00020"][72]
    trial=analyze_passage(passages["BH00020"][72:],73,"Arabic",model(passages["BH00001"]))
    return dict(source_commit=SNAPSHOT["commit"], nonempty_records=counts, cues=PATTERNS,
                matches=sorted(hits), BH00020_from_paragraph_73=trial)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(run(a.collection),ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
