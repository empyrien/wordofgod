"""Recover masked bracketed readings from a reference with all target records excluded."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from context import ABC, abjad, SNAPSHOT, records, normalize, paragraphs, BRACKETS, THREE, DIGITS

CASE = re.compile(r"(?<!\d)(\d+(?:\s+\d+)*)\s*\[([^\[\]]*)\]")
BEFORE = set("يا جناب حضرت اقا سيد ميرزا شيخ حاجي خان".split())
AFTER = set("عليه عليها عليك افندي".split())


def title(left,right):
    return left in BEFORE or right in AFTER


def without_notes(text):
    return BRACKETS.sub(" ",text)


def collect(folder):
    """Keep the bracketed readings out of the prediction inputs."""
    gaps, answers = {}, {}
    for pin, meta, raw in records(folder,"BH"):
        for para,t in enumerate(paragraphs(raw),1):
            for i,m in enumerate(CASE.finditer(t),1):
                k = f"{pin}.{para}.{i}"
                left = normalize(DIGITS.split(without_notes(t[:m.start()]))[-1]).split()
                right = normalize(DIGITS.split(without_notes(t[m.end():]))[0]).split()
                parts = tuple("".join(str(int(x)) for x in g) for g in m[1].split())
                l = left[-1] if left else ""
                r = right[0] if right else ""
                exposed = any(len(x)==3 or x in {"9","66"} for x in parts)
                gaps[k] = dict(parts=parts,left=l,right=r,exposed=exposed,title=title(l,r))
                answers[k] = normalize(m[2]).replace(" ","")
    return gaps,answers


def indices(groups):
    numeric = defaultdict(set)
    byword = defaultdict(set)
    for group in groups:
        if len(group)==2:
            numeric[tuple(map(int,group))].add(group)
        if len(group)!=1:
            continue
        code = group[0]
        numeric[(int(code),)].add(group)
        for i in range(1,len(code)):
            if code[0]!="0" and code[i]!="0":
                numeric[(int(code[i:]),int(code[:i]))].add(group)
        if "0" not in code:
            byword["".join(ABC[int(i)-1] for i in reversed(code))].add(group)
    return numeric,byword


def candidates(folder,gaps):
    """Build evidence without using the bracket contents or any target record."""
    numeric,byword = indices({t["parts"] for t in gaps.values()})
    starts = {v[0] for v in numeric}
    requested = defaultdict(set)
    for k,g in gaps.items():
        requested[g["parts"]].add((g["left"],g["right"]))
    all_forms = defaultdict(set)
    marked = defaultdict(set)
    neighbors = defaultdict(set)
    sources = {}
    total = 0
    for pin,meta,raw in records(folder,"BH"):
        text = raw.decode("utf8")
        if THREE.search(text) or CASE.search(text) or not paragraphs(raw):
            continue
        total += 1
        for para,t in enumerate(paragraphs(raw),1):
            for part in DIGITS.split(without_notes(t)):
                words = normalize(part).split()
                vals = [abjad(w) for w in words]
                for i,w in enumerate(words):
                    if vals[i] not in starts and w not in byword:
                        continue
                    l = words[i-1] if i else ""
                    for j in range(i+1,min(i+2,len(words))+1):
                        possible = numeric.get(tuple(vals[i:j]),set())
                        if j==i+1 and w in byword:
                            possible = possible | byword[w]
                        if not possible:
                            continue
                        r = words[j] if j<len(words) else ""
                        phrase = " ".join(words[i:j])
                        for key in possible:
                            all_forms[key].add(phrase)
                            if title(l,r):
                                marked[key].add(phrase)
                            for ctx in ((l,""),("",r),(l,r)):
                                if ctx!=("","") and ctx in requested[key]:
                                    neighbors[key,ctx].add(phrase)
                                    sources.setdefault((key,ctx,phrase),(pin,para))
    output = {}
    for k,g in sorted(gaps.items()):
        key,ctx = g["parts"],(g["left"],g["right"])
        nums = all_forms[key]
        matches = neighbors[key,ctx]
        titled = marked[key] if g["title"] else set()
        output[k]=dict(**g,options=dict(number=sorted(nums),near=sorted(matches),
                       title=sorted(titled),both=sorted(titled & matches)),
                       evidence={v:sources[key,ctx,v] for v in sorted(matches)})
    return dict(commit=SNAPSHOT["commit"],reference_records=total,predictions=output)


def compact(data):
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n"


def score(data,answers):
    rows = {}
    totals = defaultdict(lambda:defaultdict(Counter))
    distinct = defaultdict(lambda:defaultdict(set))
    for k,t in data["predictions"].items():
        group = "exposed" if t["exposed"] else "other"
        for method,opts in t["options"].items():
            flat = {v.replace(" ","") for v in opts}
            # Keep segmented spelling sequences distinct when deciding uniqueness.
            result = ("correct" if answers[k] in flat else "wrong") if len(opts)==1 else ("ambiguous" if opts else "none")
            totals[group][method][result]+=1
            totals[group][method]["contains"]+=answers[k] in flat
            key = (" ".join(t["parts"]),answers[k])
            distinct[group][method,key].add(result)
            rows.setdefault(k,dict(reading=answers[k]))[method]=dict(n=len(opts),outcome=result,
                     candidate=opts[0] if len(opts)==1 else None,contains=answers[k] in flat)
    by_pair = defaultdict(lambda:defaultdict(Counter))
    for group,groups in distinct.items():
        for (method,key),statuses in groups.items():
            by_pair[group][method]["+".join(sorted(statuses))]+=1
    return dict(commit=SNAPSHOT["commit"],digest=sha256(compact(data).encode()).hexdigest(),
                totals=totals,unique_pairs=by_pair,rows=rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("predictions",type=Path)
    p.add_argument("--score",type=Path)
    args=p.parse_args()
    gaps, answers = collect(args.collection)
    if args.score:
        predictions=json.loads(args.predictions.read_text(encoding="utf8"))
        assert {k:{x:t[x] for x in gaps[k]} for k,t in predictions["predictions"].items()}==json.loads(compact(gaps))
        args.score.write_text(compact(score(predictions,answers)),encoding="utf8")
    else:
        predictions=candidates(args.collection,gaps)
        args.predictions.write_text(compact(predictions),encoding="utf8")
        print(len(gaps),sha256(args.predictions.read_bytes()).hexdigest())
