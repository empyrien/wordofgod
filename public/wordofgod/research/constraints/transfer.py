"""Apply the bracket benchmark to unexpanded numerals under the saved criteria."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
import unicodedata
sys.dont_write_bytecode=True
from context import BRACKETS
from gloss import records, paragraphs, normalize, THREE, DIGITS, CASE, without_notes, indices, title, abjad, SNAPSHOT, compact

GROUP=re.compile(r"\d+(?:\s+\d+)*")


def touches(text):
    for c in text:
        if c in "\u200c\u200dـ" or unicodedata.category(c).startswith("M"):
            continue
        return c.isalpha() and "ARABIC" in unicodedata.name(c,"")
    return False


def find(folder):
    for pin,meta,raw in records(folder):
        for i,t in enumerate(paragraphs(raw),1):
            # Sentinel makes bracketed text an obstacle to joining two separate groups.
            marked = BRACKETS.sub(lambda m:"|"*len(m[0]),t)
            for m in GROUP.finditer(marked):
                a,b = m.span()
                parts = tuple("".join(str(int(x)) for x in g) for g in m[0].split())
                if len(parts)>2 or any(len(s)>4 or s.startswith("0") for s in parts):
                    continue
                if t[b:].lstrip().startswith("[") or touches(t[:a][::-1]) or touches(t[b:]):
                    continue
                l=normalize(DIGITS.split(without_notes(t[:a]))[-1]).split()
                r=normalize(DIGITS.split(without_notes(t[b:]))[0]).split()
                ctx = (l[-1] if l else "",r[0] if r else "")
                later="[" in t[b:] and len(normalize(t[b:].split("[",1)[0]).split())==1
                yield dict(pin=pin,paragraph=i,offset=a+1,parts=parts,ctx=ctx,
                           title=title(*ctx),later=later)


def remember(d,key,pin,para):
    # At most two different records are needed to exclude a single target record.
    if len(d[key])<2:
        d[key].setdefault(pin,para)


def run(folder,known):
    targets=sorted(find(folder),key=lambda t:(t["pin"],t["paragraph"],t["offset"]))
    wanted={(t["parts"],t["ctx"]) for t in targets if any(t["ctx"])}
    codes={g for g,c in wanted}
    numeric,byword=indices(codes)
    reads=defaultdict(dict)
    additions=defaultdict(dict)
    titles=defaultdict(dict)
    forms=defaultdict(set)
    extra=defaultdict(set)
    refs=0
    for pin,meta,raw in records(folder,"BH"):
        text=raw.decode("utf8")
        if THREE.search(text) or CASE.search(text) or not paragraphs(raw):
            continue
        refs+=1
        for para,t in enumerate(paragraphs(raw),1):
            for seg in DIGITS.split(without_notes(t)):
                words=normalize(seg).split()
                vals=[abjad(w) for w in words]
                for i,w in enumerate(words):
                    l=words[i-1] if i else ""
                    for j in range(i+1,min(len(words),i+2)+1):
                        r=words[j] if j<len(words) else ""
                        key=tuple(vals[i:j])
                        compatible=numeric.get(key,())
                        if j==i+1 and w in byword:
                            compatible=set(compatible)|byword[w]
                        if j==i+2 and all(key):
                            more=(str(sum(key)),)
                            if more in codes:
                                for ctx in ((l,r),(l,""),("",r)):
                                    if (more,ctx) in wanted:
                                        s=" ".join(words[i:j])
                                        extra[more,ctx].add(s)
                                        remember(additions,(more,ctx,s),pin,para)
                        if not compatible:
                            continue
                        for code in compatible:
                            if title(l,r):
                                remember(titles,(code," ".join(words[i:j])),pin,para)
                            for ctx in ((l,r),(l,""),("",r)):
                                if (code,ctx) in wanted:
                                    s=" ".join(words[i:j])
                                    forms[code,ctx].add(s)
                                    remember(reads,(code,ctx,s),pin,para)
    info=defaultdict(Counter)
    for t in targets:
        key=(t["parts"],t["ctx"])
        pin=t["pin"]
        def available(d,k):
            return sorted((p,n) for p,n in d[k].items() if p!=pin)
        original=sorted(s for s in forms[key] if available(reads,(*key,s)))
        expanded={s.replace(" ","") for s in original}
        expanded.update(s.replace(" ","") for s in extra[key] if available(additions,(*key,s)))
        t.update(original_n=len(original),expanded_n=len(expanded))
        totals=info[pin[:2]]
        totals["eligible"]+=1
        totals["address"]+=t["title"]
        totals["single"]+=len(original)==1
        if len(original)!=1:
            continue
        s=original[0]
        t["single"]=s
        t["source"]=available(reads,(*key,s))[0]
        title_evidence=available(titles,(key[0],s))
        t["stable"]=len(expanded)==1
        if len(expanded)==1 and t["title"] and title_evidence and not t["later"]:
            t["proposal"]=s
            t["title_source"]=title_evidence[0]
            t["known"]=(key[0],s.replace(" ","")) in known
            totals["proposed"]+=1
            totals["known"]+=t["known"]
    return dict(commit=SNAPSHOT["commit"],reference_records=refs,counts=info,targets=targets)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    here=Path(__file__).resolve().parent
    pred=json.loads((here/"predictions.json").read_text(encoding="utf8"))["predictions"]
    results=json.loads((here/"score.json").read_text(encoding="utf8"))["rows"]
    known={(tuple(pred[k]["parts"]),t["reading"]) for k,t in results.items() if t["near"]["outcome"]=="correct"}
    a.out.write_text(compact(run(a.collection,known)),encoding="utf8")
