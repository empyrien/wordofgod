"""Check fixed name, letter, paragraph and ordering predictions against the two editions."""
from pathlib import Path
from itertools import permutations
import argparse
from hashlib import sha256
from html import unescape
import json
import re
import sys
sys.dont_write_bytecode = True
from temple import assignments, extract, LETTERS, records, paragraphs, normalize, SNAPSHOT


def study(folder, html):
    _, _, raw = next(records(folder,"BH03402"))
    source=paragraphs(raw)
    lines=[normalize(v).split() for v in source]
    sections=(3,5,7,9)
    cases=[dict(paragraph=i,**next(extract(lines[i-1]))) for i in sections]
    key="".join(t["letter"] for t in cases)
    assert key=="مهدي"
    body=html.read_text(encoding="utf8")
    paragraph,=[s for s in re.findall(r"<p\b[^>]*>.*?</p>",body,re.S) if '894735078' in s]
    official=normalize(unescape(re.sub("<[^>]+>","",paragraph))).split()
    witness=list(extract(official))
    assert [(t["letter"],t["gloss"]) for t in witness]==[(t["letter"],t["gloss"]) for t in cases]
    _,_,b=next(records(folder,"BB00504"))
    w=normalize(paragraphs(b)[1]).split()
    chunks=" ".join(w[w.index("بالالف"):w.index("بان")]).split(" و ")
    dictionary={}
    for pair in chunks:
        a,v=pair.split()
        dictionary.setdefault(LETTERS[a.removeprefix("ب") if a=="بالالف" else a],[]).append(v.removeprefix("ال"))
    candidates=[t["gloss"] for t in cases]
    even=[lines[i][:2] for i in sections]
    return dict(commit=SNAPSHOT["commit"], official_sha256=sha256(html.read_bytes()).hexdigest(),
                normalized_text_agrees=[word for row in lines[1:] for word in row]==official,
                consecutive_official=official.count(key), official_markers=witness, key=key,
                markers=cases, other_name_occurrences=[j for j,row in enumerate(lines,1) if j not in sections and key in row],
                previous_labels=[dictionary[c] for c in key],
                agrees=[t in dictionary[c] for t,c in zip(candidates,key)],
                marked_openings=[lines[j-1][:2] for j in sections],
                next_openings=even, next_initials="".join(pair[0][0] for pair in even),
                assignments={k:assignments(candidates,key,k) for k in ("any","contains","fixed","first")},
                alternatives=[seq for seq in permutations(candidates) if all(c in v for c,v in zip(key,seq))])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("html",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection,a.html),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
