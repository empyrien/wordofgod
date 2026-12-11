"""Read the first marked letter per paragraph and score externally ordered lists."""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
import json
from math import factorial, prod
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from anagram import SNAPSHOT, records, paragraphs, normalize
from predict import LETTER_NAMES, GLYPHS

ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنوهلاي"
FORMULA = "بسماللهالامنعالاقدس"
NAMES = "فرد حي قيوم حكم عدل قدوس".split()
STAGES = "مشيه اراده قدر قضاء اجل اذن كتاب".split()
KEYS = {"names":NAMES, "stages29":STAGES, "stages64":STAGES[:4]+[STAGES[5],STAGES[4],STAGES[6]]}
# Letter names vary in the presence of final hamza. Include both forms used by predict.py.
LETTERS = {}
assert len(LETTER_NAMES) == len(GLYPHS)+1
for name, c in zip([v for v in LETTER_NAMES if v!="زاي"], GLYPHS):
    assert name[0] == c
    for stem in set([name]+([name[:-1]] if name.endswith("اء") else [])+(["زاي"] if c=="ز" else [])):
        for prefix in ("","ال"):
            LETTERS[prefix+stem] = c

def forms(key):
    return {prefix+form:w for w in key for form in [w]+([w[:-1]+"ة"] if w in STAGES[:2] else [])
            for prefix in ("","ال","و","وال")}


def marked(words):
    for j, w in enumerate(words[:-1]):
        if w in ("يوم","حرف") and words[j+1] in LETTERS:
            return dict(at=j+1, marker=w, spelling=words[j+1], letter=LETTERS[words[j+1]])


def prefix(s, pattern):
    for n in range(min(len(s),len(pattern)),0,-1):
        if pattern[:n] in s:
            return n
    return 0


def scan(folder):
    ordered = defaultdict(list)
    markers = {}
    refs = {"names":forms(NAMES), "stages":forms(STAGES)}
    totals = Counter()
    base = {}
    for pin, meta, raw in records(folder):
        lines = paragraphs(raw)
        if not lines:
            continue
        totals[pin[:2]] += 1
        keep = []
        for n, p in enumerate(lines,1):
            words = normalize(p).split()
            if pin=="BB00001" and n==1:
                base["opening"]="".join(words)
            if pin=="BB00504" and n==2:
                fragment=words[words.index("بالالف"):words.index("بان")]
                pairs=[v.split() for v in " ".join(fragment).split(" و ")]
                pairs[0][0]=pairs[0][0][1:]
                letters="".join(LETTERS[a] for a,b in pairs)
                firsts="".join(b.removeprefix("ال")[0] for a,b in pairs)
                assert letters==firsts==ALPHABET
                base["alphabet"]=letters
            cue = marked(words)
            if cue:
                keep.append(dict(paragraph=n,**cue))
            for kind, variants in refs.items():
                where={}
                for i,w in enumerate(words,1):
                    if w in variants:
                        where.setdefault(variants[w],i)
                if len(where)>=4:
                    ordered[pin[:2],kind].append(dict(pin=pin,paragraph=n,words=list(where),at=list(where.values())))
        if pin=="BB00070":
            row=[t for t in keep if t["paragraph"] in range(2,39,2)]
            key="".join(t["letter"] for t in row)
            assert len(row)==19 and key==FORMULA
            base["markers"]=row
            base["orders"]=prod(factorial(k) for k in Counter(key).values())
            base["distinct"]=factorial(len(key))//base["orders"]
        if pin.startswith("BH") and keep:
            s="".join(t["letter"] for t in keep)
            markers[pin]=dict(sequence=s,cues=keep,formula=prefix(s,FORMULA),alphabet=prefix(s,ALPHABET))
    assert base["opening"]==FORMULA
    return totals, base, dict(sorted(markers.items())), ordered


def agrees(seq, order):
    return all(order[a]<order[b] for a,b in zip(seq,seq[1:]))


def score(rows,key):
    counts = Counter(tuple(t["words"]) for t in rows)
    positions = {v:i for i,v in enumerate(key)}
    wins = [s for s in counts if agrees(s,positions)]
    dist = Counter()
    for perm in permutations(key):
        order = dict(zip(perm,range(len(perm))))
        dist[sum(agrees(s,order) for s in counts)] += 1
    ge = sum(n for r,n in dist.items() if r>=len(wins))
    return dict(paragraphs=len(rows), matching=sum(counts[v] for v in wins),
                full=sum(n for s,n in counts.items() if len(s)==len(key)), full_matches=counts[tuple(key)],
                distinct=len(counts), distinct_matches=len(wins), distribution=dist, at_least=ge,
                total=sum(dist.values()), tail=ge/sum(dist.values()) if counts else None,
                observed=[dict(sequence=s, n=n, correct=s in wins) for s,n in sorted(counts.items())])


def study(folder):
    totals, base, markers, ordered = scan(folder)
    answers={}
    for author in ("BH","BB"):
        scores = {t:score(ordered[author,t if t=="names" else "stages"],key) for t,key in KEYS.items()}
        peak=0
        for i,item in enumerate(sorted(scores.values(),key=lambda t:1 if t["tail"] is None else t["tail"])):
            if item["tail"] is not None:
                peak=max(peak,min(1,(3-i)*item["tail"]))
                item["holm"]=peak
        answers[author]=scores
    for key, pin, num in (("names","BB00047",26),("stages29","BB00029",3),("stages64","BB00064",3)):
        assert any(t["pin"]==pin and t["paragraph"]==num and t["words"]==KEYS[key]
                   for t in ordered["BB",key if key=="names" else "stages"])
    return dict(commit=SNAPSHOT["commit"],totals=totals, source=base, keys=KEYS, summaries=answers,
                positions={a+"_"+k:sorted(ts,key=lambda v:(v["pin"],v["paragraph"])) for (a,k),ts in ordered.items()},
                markers=markers, lengths=Counter(len(t["sequence"]) for t in markers.values()),
                formula=max(v["formula"] for v in markers.values()), alphabet=max(v["alphabet"] for v in markers.values()))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(study(a.collection),sort_keys=True,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
