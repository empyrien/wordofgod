"""Check full and shortened letter values, and the same-frame name comparison."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
from context import BRACKETS
from gloss import CASE, THREE, DIGITS, abjad, without_notes, title, normalize, SNAPSHOT, records, paragraphs
from counts import VALUES, FOLD


def encoding(word, short):
    try:
        return "".join(str(VALUES[c])[:1 if short else None] for c in word.translate(FOLD)[::-1])
    except KeyError:
        return None


def suffixes(digits):
    # A zero must belong to the preceding significant digit.
    if digits[0]=="0":
        return []
    chunks = re.findall("[1-9]0*",digits)[::-1]
    return ["".join(seq) for seq in product(*[
        [c for c,n in VALUES.items() if (str(n)[:1] if "0" not in digits else str(n))==x]
        for x in chunks])]


def targets(folder):
    for pin,meta,raw in records(folder):
        for i,t in enumerate(paragraphs(raw),1):
            keep = BRACKETS.sub(lambda m: " "*len(m[0]),t)
            for match in re.finditer(r"(?<!\d)\d{2,6}(?!\d)",keep):
                if t[match.end():].lstrip().startswith("["):
                    continue
                start = match.start()
                j = start
                while j:
                    c = keep[j-1]
                    if c in "\u200c\u200dـ" or (unicodedata.category(c)[0] in "LM" and "ARABIC" in unicodedata.name(c,"")):
                        j-=1
                    else:
                        break
                stem = normalize(keep[j:start])
                if not stem:
                    continue
                yield dict(pin=pin,paragraph=i,offset=start+1,stem=stem,
                           digits="".join(str(int(x)) for x in match.group()))


def study(folder):
    # Keep character offsets stable and identify immediately following glosses
    # before erasing brackets in the candidate contexts.
    hits = list(targets(folder))
    marked_ids = {h["pin"] for h in hits}
    references = defaultdict(dict)
    names = defaultdict(set)
    frame = Counter()
    frame_sources = {}
    known = {("يو","8060"), ("كا","49"), ("بكا","49")}
    for pin,meta,raw in records(folder):
        test = pin not in marked_ids and not CASE.search(raw.decode("utf8"))
        bench = pin.startswith("BH") and not THREE.search(raw.decode("utf8")) and not CASE.search(raw.decode("utf8"))
        if not (test or bench):
            continue
        dest=references[pin[:2]]
        for para,line in enumerate(paragraphs(raw),1):
            for s in DIGITS.split(without_notes(line)):
                seq = normalize(s).split()
                for i,w in enumerate(seq):
                    if test and w not in dest:
                        dest[w]=[pin,para]
                    if not bench:
                        continue
                    l = seq[i-1] if i else ""
                    r = seq[i+1] if i+1<len(seq) else ""
                    if l=="سيد" and r=="عليه":
                        frame[w]+=1
                        frame_sources.setdefault(w,[pin,para])
                    names["all"].add(w)
                    if l=="عبدنا":
                        names["servant"].add(w)
                    if title(l,r) or l=="عبدنا":
                        names["address"].add(w)
    masks = {}
    for code,short in [("1454",True),("104540",False)]:
        possible = {w for w in names["all"] if encoding(w,short)==code}
        masks[code]={key:sorted(words & possible) for key,words in names.items()}
    for h in hits:
        endings = suffixes(h["digits"])
        h["theoretical"] = len(endings)
        h["fits"] = {h["stem"]+s:references[h["pin"][:2]][h["stem"]+s] for s in endings
                     if h["stem"]+s in references[h["pin"][:2]]}
    examples = [dict(prefix=a,digits=b,completions=[a+s for s in suffixes(b)],
                     attested=[a+s for s in suffixes(b) if a+s in names["all"]]) for a,b in sorted(known)]
    distinct = Counter(abjad(w) for w in frame)
    return dict(commit=SNAPSHOT["commit"],frame=[dict(word=w,n=frame[w],value=abjad(w),collisions=distinct[abjad(w)]-1,
                example=frame_sources[w]) for w in sorted(frame)],counts={k:len(t) for k,t in names.items()},
                reduced=masks,examples=examples,search=sorted(hits,key=lambda h:(h["pin"],h["paragraph"],h["offset"])))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
