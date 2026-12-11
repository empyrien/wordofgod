"""Run the registered BB00421 transfer and export complete streams and source offsets."""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import product
from math import log2
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import SNAPSHOT, normalize, paragraphs, records

TARGETS = {"BH00020": "Arabic", "BH00386": "Arabic", "BH00113": "Persian"}
TRAIN = {"Arabic": "BH00001", "Persian": "BH00047"}
PLANT = {"Arabic": "BH00012", "Persian": "BH00003"}
HIDDEN = {"Arabic": "BH00386", "Persian": "BH00113"}
ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VAL = dict(zip(ABJAD, (*range(1,10), *range(10,100,10), *range(100,1000,100), 1000)))
FOLDS = str.maketrans("پچژگةؤئء", "بجزكهويا")
ELEMENT = {c: i % 4 for i,c in enumerate(ABJAD)}
N = 1600
SIZE = 400

def model(rows):
    chars = set("".join(rows))
    counts = Counter((a,b) for row in rows for a,b in zip(row,row[1:]))
    outgoing = Counter()
    for (a,_), n in counts.items():
        outgoing[a] += n
    # None is the single unknown class, including for an unseen first letter.
    classes = chars | {None}
    weights = {(a,b): round(1e6*log2((counts[a,b]+1)/(outgoing[a]+len(classes))))
               for a in classes for b in classes}
    def score(s):
        seq = [c if c in chars else None for c in s]
        return sum(weights[a,b] for a,b in zip(seq,seq[1:]))
    return score

def elements(s):
    return sum(ELEMENT.get(c.translate(FOLDS))==i%4 for i,c in enumerate(s))

def chunks(seq,size):
    return [seq[i:i+size] for i in range(0,len(seq),size)]

def evaluate(prefix, score):
    assert len(prefix) == N
    blocks = [[score(section[o::10]) for o in range(10)] for section in chunks(prefix,SIZE)]
    first = sum(b[0] for b in blocks)
    all_scores = sorted(sum(x) for x in product(*blocks))
    tied = all_scores.count(first)
    ge = sum(x >= first for x in all_scores)
    fixed = list(map(sum,zip(*blocks)))
    return dict(observed=first, ge=ge, ties=tied, total=len(all_scores),
                reference_midpoint=(all_scores[4999]+all_scores[5000])/2,
                constant_offsets=fixed, constant_rank_best=1+sum(v>first for v in fixed),
                constant_rank_worst=sum(v>=first for v in fixed), per_block=blocks)

def analyze_passage(rows,first_paragraph,lang,lang_score):
    raw="".join(rows)[:N]
    heads=raw[::10]
    ends=[]
    count=0
    for row in rows:
        count+=len(row)
        ends.append(count)
    locations=[]
    for i in range(0,N,10):
        p=bisect_right(ends,i)
        offset=i-(ends[p-1] if p else 0)
        assert rows[p][offset]==raw[i]
        locations.append([p+first_paragraph,offset+1])
    products=[]
    for group in chunks(heads,4):
        values=[VAL.get(c.translate(FOLDS)) for c in group]
        def mul(i,j):
            return None if values[i] is None or values[j] is None else values[i]*values[j]
        products.append([mul(0,3),mul(2,1)])
    full_score = lambda seq: sum(lang_score(s) for s in chunks(seq,40))
    lang_eval=evaluate(raw,lang_score)
    lang_eval["mean_log2"] = lang_eval["observed"] / 156e6
    lang_eval["ordinary_mean_log2"] = full_score(raw[:160]) / 156e6
    return dict(language=lang,heads=heads, normalized_prefix_sha256=sha256(raw.encode()).hexdigest(),
                  locations=locations, products=products, language_test=lang_eval,
                  element_test=evaluate(raw,elements))


def run(collection):
    ids = set(TARGETS) | set(TRAIN.values()) | set(PLANT.values())
    texts = {}
    hashes = {}
    for pin,_,raw in records(collection,"BH"):
        if pin in ids:
            hashes[pin] = sha256(raw).hexdigest()
            texts[pin] = [normalize(p).replace(" ","") for p in paragraphs(raw)]
    assert set(texts)==ids
    joined={pin:"".join(rows) for pin,rows in texts.items()}
    models = {lang:model(texts[pin]) for lang,pin in TRAIN.items()}
    out = {}
    for pin, lang in TARGETS.items():
        out[pin]=analyze_passage(texts[pin],1,lang,models[lang])
    tests=sorted((out[p][k]["ge"],p,k) for p in out for k in ("language_test","element_test"))
    running=0
    for i,(ge,p,k) in enumerate(tests):
        running=max(running,min(10000,(len(tests)-i)*ge))
        out[p][k]["holm_p"] = running/10000
    controls={}
    for lang,pin in HIDDEN.items():
        controls[lang]={}
        for label,text,score in [("language",joined[PLANT[lang]][:160],models[lang]),
                                 ("elements","ابجد"*40,elements)]:
            planted=list(joined[pin][:N])
            planted[::10]=text
            planted="".join(planted)
            assert planted[::10]==text
            ev=evaluate(planted,score)
            controls[lang][label] = dict(source=PLANT[lang] if label=="language" else "ابجد × 40",
                                         recovered_sha256=sha256(text.encode()).hexdigest(),
                                         exact_recovery=True, **ev)
    return dict(source_commit=SNAPSHOT["commit"], original_sha256=hashes, controls=controls, targets=out)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.write_text(json.dumps(run(args.collection),ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
