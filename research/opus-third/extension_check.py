"""Independent check of the follow-up. Reads primary ballots from disk one at a time.
python3 -B extension_check.py trial/again NEW.json
"""
from collections import Counter,defaultdict
from math import prod
from fractions import Fraction as F
from pathlib import Path
import sys
from verify_offers import read_panels,interpret
from order_check import load,put,encoded
from check_context import grams

# Count of labelings giving 0,...,3 hits for k non-colliding assignments.
# With two assignments, each is met twice in six permutations and both once.
# With three assignments there are two derangements and three transpositions.
DIST=((6,),(4,2),(3,2,1),(2,3,0,1))


def tail(choices,score):
    # Pack the exact distribution in integer digits in a base > number of labelings.
    n=len(choices)
    base=1 << (3*n+1)
    factors=[sum(t*base**i for i,t in enumerate(DIST[k])) for k in choices]
    value=prod(factors)
    hits=[]
    for i in range(sum(choices)+1):
        value,r=divmod(value,base)
        hits.append(r)
    assert not value and sum(hits)==6**n
    return hits,sum(hits[score:])


def verify(d,dest):
    key=load(d/"three/cases.json")
    prior=load(d.parent/"three/cases.json")
    assert not set(key)&set(prior)
    sources=set()
    windows=set()
    for k,e in {**key,**prior}.items():
        fs=[x["family"] for x in e["sources"]]
        assert len(set(fs))==3 and not sources.intersection(fs)
        sources.update(fs)
        bag={g for j in range(3) for g in grams(e["left"][j]+e["middle"]+e["right"][j],7)}
        assert not windows & bag
        windows.update(bag)
    panels,rows=read_panels(d,"offers","offer-reads")
    votes=defaultdict(list)
    for name,r in panels.items():
        if r["kind"]!="comparison":
            continue
        for code,prop in r["items"].items():
            k,i=prop["case"],prop["start"]
            v=rows[name].get(code,[])
            ends=prop["options"]
            clean,op=interpret(v,key[k]["left"][i],[key[k]["right"][j] for j in ends])
            for j in ends:
                votes[k,i,j].append(v[-2] if clean and op is not None and ends[op]==j else None)
    assert len(votes)==9*len(key) and all(len(g)==4 for g in votes.values())
    real=load(d/"three-attested.json")["attested"]
    report=load(d/"decisions.json")
    checks={}
    probs={}
    for mode in ("baseline","filtered"):
        hist=[]
        score=0
        for k in key:
            possible=[(i,j) for i in range(3) for j in range(3) if all(votes[k,i,j])]
            assert len(possible)==len(set(i for i,j in possible))
            multiple=Counter(j for i,j in possible)
            kept=[]
            for i,j in possible:
                if multiple[j]>1:
                    continue
                if mode=="filtered" and votes[k,i,j].count("agreement")==4:
                    continue
                kept.append([i,j])
            if any(v and a not in {"AX","BY","CZ"} for a,v in real[k].items()):
                kept=[]
            assert kept==report["entries"][k][mode]
            score+=sum(i==j for i,j in kept)
            hist.append(len(kept))
        details=report["all"]["rules"][mode]
        hits,mass=tail(hist,score)
        assert {str(i):v for i,v in enumerate(hits) if v}==details["distribution"]
        assert score==details["hits"] and sum(hist)==details["choices"]
        assert mass==details["label_tail"]["numerator"]
        probs[mode]=F(mass,6**len(hist))
        checks[mode]=dict(score=score,groups_by_number=Counter(hist),at_least=mass,of=6**len(hist))
    lower=min(probs.values())
    for k,v in probs.items():
        x=report["adjusted"][k]
        assert min(F(1),max(2*lower,v))==F(x["numerator"],x["denominator"])
    print(len(key),len(sources),len(votes),checks)
    put(dest,encoded(dict(groups=len(key),families_with_previous=len(sources),votes=4*len(votes),
                          audit=checks)))


if __name__=="__main__":
    assert tail([1,2],2)==([12,14,8,2],10)
    assert tail([0,3],3)==([12,18,0,6],6)
    if len(sys.argv)>1:
        verify(*map(Path,sys.argv[1:]))
