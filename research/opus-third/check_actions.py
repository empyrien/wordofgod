"""Post hoc checks on the action search and cloze controls. Original files untouched.

python3 -B check_actions.py COLLECTION QURAN_JSON PRAYERS NEW.json
"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

import actions as a
import fifth_word as f
from order_check import load, encoded, put

ROOT=Path(__file__).resolve().parent/"trial"
ACT=ROOT/"acts1"


def streams(collection,quran,prayers):
    for pin,group,paras in a.inclusion.readings(collection):
        yield pin[:2],pin,group,paras
    for name,reader in a.s.outside_texts(collection,quran):
        if name not in ("Abdu'l-Baha","Qur'an"):
            continue
        lab="AB" if name=="Abdu'l-Baha" else "Quran"
        for pin,group,paras in zip(reader.pins,reader.labels,reader.texts):
            yield lab,pin,group,paras
    for pin,group,paras in a.span.tables(prayers):
        yield "prayers",pin,group,paras


def outside(seg):
    """Original metric and changes when widening the exclusion or suffix rule."""
    sets=[a.chains(seg),a.chains(seg,True)]
    short,long=[],[]
    for chain in sets:
        for events in chain.values():
            for i in range(len(events)-2):
                start=events[i:i+3]
                if a.phrase(start)!="ABC" or max(y.i-x.last for x,y in zip(start,start[1:]))>12:
                    continue
                j=i+2
                while j+1<min(i+5,len(events)) and events[j+1].i-events[j].last<=12:
                    j+=1
                short.append((start[0].i,events[j].last))
                long.append((start[0].i,events[min(i+4,len(events)-1)].last))
    by_type=defaultdict(list)
    for (style,suffix),entries in sets[0].items():
        by_type[style].extend((e.i,e.last,e.slot,suffix) for e in entries if e.slot in "DE")
    for style,items in by_type.items():
        for left,right in combinations(sorted(items),2):
            i,x,d,s=left
            y,j,e,t=right
            if y-x>12 or d==e:
                continue
            # Use nearest endpoints for the original, also test the entire repeated units.
            if any(m<=y and x<=n for m,n in short):
                continue
            yield {"template":style,"order":d+e,"same":s==t,"suffixes":[s,t],
                   "short":[x+1,y+1],"forms":[seg[x].text,seg[y].text],
                   "long_ok":not any(m<=y and x<=n for m,n in long),
                   "groups_ok":not any(m<=j and i<=n for m,n in short)}


def audit(collection,quran,prayers,dest):
    anchored=load(ACT/"anchors.json")
    first=load(ACT/"first.json")
    assert first==a.primary(anchored)
    assert all(r["excluded"]==(r["family"] in a.EXCLUDE) for r in anchored
               if r["panel"] in ("BB","BH"))
    unseen={*a.SOURCE,"BH00217"}
    obs={}
    variants=[]
    test={r["pin"]:r for r in first if r["panel"] in ("BB","BH")
          and r["template"] in ("past","second") and r["order"].startswith("ABCD")}
    counts=Counter()
    for lab,pin,group,pars in streams(collection,quran,prayers):
        counts[lab]+=1
        if pin in unseen:
            assert group in a.EXCLUDE
            unseen.remove(pin)
        if pin in test:
            pars=list(pars)
            row=test[pin]
            seg=list(f.raw_words(pars))[row["segment"]-1]
            obs[pin]=f.example(row,seg)
        for n,seg in enumerate(a.pieces(pars),1):
            if not any(t.norm in a.VOCAB or (t.norm.startswith(("و","ف")) and
                       t.norm[1:] in a.VOCAB) for t in seg):
                continue
            for r in outside(seg):
                variants.append(dict(panel=lab,pin=pin,segment=n,**r))
    assert not unseen and set(test)==set(obs)
    ref=load(ROOT/"fifth"/"key.json")
    actual={k:v for k,v in obs.items() if v}
    included={k:v for k,v in actual.items() if k in ref["cases"]}
    assert included==ref["cases"]
    extras=sorted(set(actual)-set(included))
    double={k:v["word"] for k,v in actual.items() if v["cue"] and
            (v["word"] in ("و","ثم","ف") or (v["cue"]=="ثم" and v["word"].startswith("و")))}
    original=load(ACT/"outside.json")
    orig=Counter((r["panel"],r["pin"],r["segment"],r["template"],r["suffix"],
                  r["order"],r["terms"][0][2][-1][0] if r["terms"][0][2] else r["terms"][0][1][0],
                  r["terms"][1][1][0]) for r in original if not r["allow_baith"])
    check=Counter((r["panel"],r["pin"],r["segment"],r["template"],r["suffixes"][0],
                   r["order"],*r["short"]) for r in variants if r["same"])
    assert orig==check, (orig-check,check-orig)
    result={}
    all_orders=load(ACT/"orders.json")
    for panel in sorted(counts):
        assert counts[panel]==load(ACT/"counts.json")[panel]["records"]
        several=[x for x in variants if x["panel"]==panel]
        d={}
        for same in [True,False]:
            for rule in ["base","long_ok","groups_ok"]:
                lab=("matching" if same else "any")+"_"+rule
                d[lab]=Counter(x["order"] for x in several if (x["same"] or not same)
                               and (rule=="base" or x[rule]))
        d["first_five"]=Counter(x["order"] for x in a.primary(all_orders) if x["panel"]==panel)
        d["first_five_without_shared8"]=Counter(x["order"] for x in a.primary(all_orders)
                                               if x["panel"]==panel and not x["shared8"])
        result[panel]=d
        print(panel,d["matching_base"],d["any_base"],d["first_five"])
    print("Added controls",extras,"double conjunctions",double)
    put(dest,encoded(dict(counts=counts,summary=result,variants=variants,extra=extras,
                          double=double,controls=len(included),absent=sorted(set(obs)-set(actual)))))


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
