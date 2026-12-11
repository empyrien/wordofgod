"""Compare contextual frequency and the sum of two words with the original rule."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from gloss import abjad, records, paragraphs, without_notes, normalize, SNAPSHOT, THREE, CASE, DIGITS, compact


def compare(folder, pred, results):
    groups = defaultdict(list)
    for k,t in pred.items():
        groups[t["left"],t["right"]].append(k)
    lefts = {l for l,r in groups if l}
    rights = {r for l,r in groups if r}
    support = defaultdict(Counter)
    examples = {}
    total = 0
    for pin,meta,raw in records(folder,"BH"):
        text = raw.decode("utf8")
        if THREE.search(text) or CASE.search(text) or not paragraphs(raw):
            continue
        total += 1
        local = defaultdict(set)
        for para,t in enumerate(paragraphs(raw),1):
            for part in DIGITS.split(without_notes(t)):
                words = normalize(part).split()
                for i in range(len(words)):
                    l = words[i-1] if i else ""
                    for j in range(i+1,min(len(words),i+2)+1):
                        r = words[j] if j<len(words) else ""
                        if l not in lefts and r not in rights:
                            continue
                        for ctx in ((l,r),(l,""),("",r)):
                            if ctx!=("","") and ctx in groups:
                                phrase = " ".join(words[i:j])
                                local[ctx].add(phrase)
                                if l and r and ctx==(l,r):
                                    examples.setdefault((ctx,phrase),[pin,para])
        for ctx,forms in local.items():
            support[ctx].update(forms)
    counts = defaultdict(Counter)
    seen = defaultdict(set)
    rows = {}
    mode,n = Counter(v["reading"] for v in results.values()).most_common(1)[0]
    freq = {}
    for ctx,ids in sorted(groups.items()):
        forms = support[ctx]
        maximum = max(forms.values(),default=0)
        best = sorted(k for k,v in forms.items() if v==maximum)
        sums = defaultdict(set)
        for seq in forms:
            a = seq.split()
            if len(a)==2 and all(abjad(w) for w in a):
                sums[sum(map(abjad,a))].add(seq)
        freq[" | ".join(ctx)] = dict(size=len(forms),top=best[:5],ties=len(best),supports=maximum)
        for k in ids:
            before = pred[k]["options"]["near"]
            parts = pred[k]["parts"]
            exp = "exposed" if pred[k]["exposed"] else "other"
            extra = sums[int(parts[0])] if len(parts)==1 else set()
            expanded = {t.replace(" ","") for t in set(before)|extra}
            key = results[k]["reading"]
            out = dict(neighbor_count=len(forms),expanded_count=len(expanded),
                       expanded_word=next(iter(expanded)) if len(expanded)==1 else None)
            methods = dict(original=before,expanded=expanded,neighbors=forms,most_records=best,constant=[mode])
            for method,opts in methods.items():
                if len(opts)==1:
                    label = "correct" if next(iter(opts)).replace(" ","")==key else "wrong"
                else:
                    label = "multiple" if opts else "none"
                if method=="original":
                    assert label == results[k]["near"]["outcome"].replace("ambiguous","multiple")
                for cat in ("all",exp):
                    counts[cat+"_"+method][label]+=1
                    if label=="correct":
                        seen[cat+"_"+method].add((tuple(parts),key))
                out[method]=label
            if out["expanded"] != out["original"] or out["expanded_word"] and not before:
                out["additional"] = sorted(extra)
                out["examples"] = {s:examples[ctx,s] for s in extra if (ctx,s) in examples}
            rows[k] = out
    return dict(commit=SNAPSHOT["commit"],reference_records=total,mode=mode,mode_n=n,counts=counts,
                distinct_ever_correct={k:len(v) for k,v in seen.items()},frames=freq,rows=rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("predictions",type=Path)
    p.add_argument("score",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    pred=json.loads(a.predictions.read_text(encoding="utf8"))["predictions"]
    scored=json.loads(a.score.read_text(encoding="utf8"))["rows"]
    a.out.write_text(compact(compare(a.collection,pred,scored)),encoding="utf8")
