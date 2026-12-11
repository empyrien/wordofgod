"""Distinguish ordering a given set of words from generating the words."""
from collections import defaultdict
from itertools import permutations
from math import prod
import argparse
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from lists import LETTERS
from anagram import abjad, records, paragraphs, SNAPSHOT, normalize, EDITIONS, HERE, sha256
from predict import masked_paragraphs

PATTERN = (1,3,1,3)
KEY = "هيكل"


def extract(words):
    for i in range(len(words)-2):
        label=words[i+1]
        if words[i]!="يا" or label not in LETTERS or (label.startswith("ال") and label!="الف"):
            continue
        j=i+2+(words[i+2]=="اسمي")
        if j<len(words) and words[j].startswith("ال") and len(words[j])>2:
            stem=words[j][2:]
            yield dict(at=i+1, letter=LETTERS[label], gloss=stem, label=label,
                       positions=[n for n,c in enumerate(stem,1) if c==LETTERS[label]])


def rule(w, c, mode, position):
    if mode=="any":
        return True
    if mode=="contains":
        return c in w
    if mode=="first":
        return w.startswith(c)
    return w[position-1:position]==c


def assignments(words, key, mode):
    return sum(all(rule(w,c,mode,i) for w,c,i in zip(order,key,PATTERN))
               for order in set(permutations(words)))


def complete(vocab, words):
    values = [abjad(w) for w in words]
    options = {v: sorted(w for w in vocab if abjad(w)==v) for v in values}
    results = {}
    for mode in ("any","contains","fixed"):
        sizes = [{v: sum(rule(w,c,mode,n) for w in candidates) for v,candidates in options.items()}
                 for n,c in zip(PATTERN,KEY)]
        total = sum(prod(row[v] for row,v in zip(sizes,order)) for order in set(permutations(values)))
        results[mode] = dict(solutions=total, sizes=sizes)
    return dict(vocab=len(vocab), missing=[w for w in words if w not in vocab], results=results)


def benchmark():
    answers = json.loads((HERE.parent/"word-bags"/"answers.json").read_text(encoding="utf8"))["answers"]
    out=[]
    for t in answers:
        words=t["words"]
        a="".join(w[0] for w in words)
        b="".join(w[i-1:i] for w,i in zip(words,PATTERN))
        row=dict(id=t["id"],all_orders=len(set(permutations(words))), first=assignments(words,a,"first"))
        if len(b)==4:
            row.update(contains=assignments(words,b,"contains"),fixed=assignments(words,b,"fixed"))
        out.append(row)
    return out


def study(folder, xhtml):
    original = []
    for anchor,text in masked_paragraphs(xhtml,*EDITIONS["summons-lord-hosts"]):
        if anchor in ("208535515","208535517","208535519","189132713"):
            original.append(dict(anchor=anchor,**next(extract(text.split()))))
    assert "".join(t["letter"] for t in original)==KEY
    words=[x["gloss"] for x in original]
    assert words==["هوية","قدير","كريم","فضل"]
    expected=[{"هوية"},{"يقين"},{"كبرياء"},{"لواء","لطف"}]
    known=list(zip(KEY,words))
    all_bb=set()
    invoked=set()
    examples=defaultdict(list)
    for pin,m,b in records(folder):
        for n,p in enumerate(paragraphs(b),1):
            w=normalize(p).split()
            if pin.startswith("BB"):
                all_bb.update(s.removeprefix("ال") for s in w)
                invoked.update(s.removeprefix("ال") for a,s in zip(w,w[1:]) if a=="يا")
            else:
                for case in extract(w):
                    examples[pin].append(dict(paragraph=n,**case))

    excluded=[]
    groups=[]
    for pin, seq in sorted(examples.items()):
        pairs=iter((v["letter"],v["gloss"]) for v in seq)
        if all(x in pairs for x in known):
            excluded.append(pin)
            continue
        for i in range(len(seq)-3):
            segment=seq[i:i+4]
            groups.append(dict(pin=pin, start=i+1, distinct=len({v["letter"] for v in segment}),
                               contains=all(v["positions"] for v in segment),
                               fixed=all(j in v["positions"] for j,v in zip(PATTERN,segment))))
    return dict(commit=SNAPSHOT["commit"],sha256=sha256(xhtml.read_bytes()).hexdigest(), pairs=original,
                first=sum(w.startswith(c) for w,c in zip(words,KEY)),
                labels=sum(w in opts for w,opts in zip(words,expected)),
                order_counts={mode:assignments(words,KEY,mode) for mode in ("any","contains","first","fixed")},
                values=[abjad(w) for w in words],
                BB=complete(all_bb-{""},words),vocative=complete(invoked-{""},words),
                exclusions=excluded,other_groups=groups,examples=examples,benchmark=benchmark())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("xhtml",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection,a.xhtml),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
