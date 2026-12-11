"""Check the selected initials against closing words and the Báb-only vocabulary."""
import argparse
from itertools import permutations
import json
from math import prod
from pathlib import Path
import sys

sys.dont_write_bytecode=True
from context import abjad, SNAPSHOT, records, paragraphs, normalize
from initials import runs


def study(folder):
    vocab=set()
    invoked=set()
    for pin,meta,raw in records(folder,"BB"):
        for p in paragraphs(raw):
            words=normalize(p).split()
            vocab.update(words)
            invoked.update(b for a,b in zip(words,words[1:]) if a=="يا")
    vocab={w for w in vocab if abjad(w) is not None}
    invoked &= vocab
    assert len(vocab)==85578
    _,_,raw=next(records(folder,"BH00870"))
    paras=paragraphs(raw)
    close=[(n,j,w) for n in (46,47) for j,w in enumerate(normalize(paras[n-1]).split(),1)]
    triples={i:t for i,p in enumerate(paras,1) for _,_,t in runs(normalize(p).split(),["بك","يا"]) if len(t)==3}
    assert len(triples)==37
    result={}
    for order in permutations(range(3)):
        seq={i:"".join(t[k][0] for k in order) for i,t in triples.items()}
        hits={candidate:[item for item in close if candidate in item[2]] for candidate in set(seq.values())}
        result["".join(str(t+1) for t in order)] = dict(fourth=seq[5],would_form=[i for i,s in seq.items() if s=="سقم"],
                                                        matches={k:v for k,v in hits.items() if v})
    examples={c:sorted(w for w in invoked if w[0]==c and w.endswith("ان")) for c in "سقم"}
    return dict(commit=SNAPSHOT["commit"],closing=[item for item in close if "سقم" in item[-1]],
                exact=sum(w=="سقم" for n,j,w in close),orders=result,triple=triples[5],
                counts=[len(vocab),len(invoked)],middle=sorted(w for w in vocab if w.startswith("ق") and w.endswith("ان")),
                invocations=examples,triple_count=prod(map(len,examples.values())))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
