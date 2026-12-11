"""Exploratory lookup for Bahá’u’lláh’s four named decimal letters and the Báb’s cues."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from follow import REGEX
from test import ABJAD, ELEMENT, VAL, SNAPSHOT, normalize, paragraphs, records

PREFIX=r"[وف]?[بكل]?(?:ال)?"
NAMES=[re.compile(PREFIX+s+r"\Z") for s in ("الف","ياء","قاف","غين")]
TEN=re.compile(PREFIX+r"(?:عشر|عشرة|عشرات)\Z")

def first_sequence(words):
    for i,w in enumerate(words):
        if not NAMES[0].fullmatch(w):
            continue
        pos=[i]
        for j in range(i+1,min(i+121,len(words))):
            if NAMES[len(pos)].fullmatch(words[j]):
                pos.append(j)
                if len(pos)==4:
                    return [n+1 for n in pos]
    return None

def main(folder):
    hits=[]
    for pin,_,raw in records(folder):
        for i,row in enumerate(paragraphs(raw),1):
            text=normalize(row)
            if "غين" not in text or "قاف" not in text or "ياء" not in text or "عشر" not in text:
                continue
            words=text.split()
            if not any(TEN.fullmatch(w) for w in words):
                continue
            seq=first_sequence(words)
            if seq:
                hits.append(dict(pin=pin,paragraph=i,positions=seq,tokens=[words[j-1] for j in seq],
                                 ten_letter_cues=[j+1 for j,r in enumerate(REGEX) if r.search(text)]))
    letters="ايقغ"
    vals=[VAL[c] for c in letters]
    return dict(source_commit=SNAPSHOT["commit"],exploratory_catalogue_matches=sorted(hits,key=lambda a:(a['pin'],a['paragraph'])),
                letters=letters,abjad_positions=[ABJAD.index(c)+1 for c in letters],values=vals,
                elements=[["fire","air","water","earth"][ELEMENT[c]] for c in letters],
                products=[vals[0]*vals[3],vals[2]*vals[1]],value_class_sizes=[9,9,9,1],
                water_name_values={s:sum(VAL[c] for c in s) for s in ("الحق","المحيي")})

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(main(a.collection),ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
