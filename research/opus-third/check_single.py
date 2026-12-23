"""Count joint readings directly from the individual CSVs without the original scorer.
python3 -B check_single.py trial NEW.json
"""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from math import comb
from pathlib import Path
import sys

from order_check import load,put,encoded

def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def run(d,out):
    panels=load(d/"single/assignment.json")["panels"]
    meta=load(d/"solo-reads/dispatch.json")
    sources=load(d/"entire-matches.json")["locations"]
    expected=load(d/"solo-results.json")
    reference=load(d/"far/window32.json")
    assert len(meta)==12 and len(panels)==96 and len(reference)==64
    earlier=load(d/"far-results.json")["rows"]
    codes=set()
    ballots=defaultdict(dict)
    known=set()
    raw=Counter()
    for name,batch in meta.items():
        proof=load(d/("solo-reads/"+name+".json"))
        assert len(batch)==8
        seen=set()
        for v in batch.values():
            key=v["sheet"]
            assert key not in codes
            codes.add(key)
            pin=panels[key]
            note=proof[key]
            assert v['sha256']==digest(d/("single/"+key+".txt"))==pin['sha256']==note['prompt']
            answers=d/("solo-reads/"+key+".csv")
            assert digest(answers)==note['response']==expected['hashes'][key]
            assert note['model']=='claude-opus-5-6' and note['tools']==0 and note['status']=='sealed'
            with answers.open(encoding="utf8") as f:
                rows=list(csv.DictReader(f))
            assert len(rows)==8
            hands=Counter()
            for row in rows:
                q,t=pin["items"][row["item"]]
                assert q not in seen
                seen.add(q)
                hands[reference[q]["author"]]+=1
                response=row["coherent"]
                assert response in ("no","yes","uncertain") and row["recognition"] in ("no","yes")
                assert row["link"].strip() and row["gloss"].strip() and len(row)==6
                if response=="yes":
                    assert not row["point"]
                else:
                    assert 1<=int(row["point"])<=71
                raw[t,response]+=1
                ballots[q].setdefault(t,[]).append(response=="yes")
                if row["recognition"]=="yes":
                    known.add(q)
            assert hands=={"BB":4,"BH":4}
        assert seen==set(reference)
    assert codes==set(panels)
    both={q:{k:all(v) for k,v in x.items()} for q,x in ballots.items()}
    assert all(len(v)==2 for m in ballots.values() for v in m.values())
    def count(group):
        ways=1
        attested=1
        cross_total=Counter()
        quality=Counter()
        signs=Counter()
        prior=Counter()
        dissent=Counter()
        for q in group:
            v=both[q]
            for tag in ("AX","BY","AY","BX","swapA","swapB"):
                assert v[tag]==expected["rows"][q]["versions"][tag]["pass"]
                assert bool(sources[q][tag])==(tag in ("AX","BY"))
                quality[tag]+=v[tag]
                dissent[tag]+=int(sum(ballots[q][tag])==1)
            a=v["AX"]+v["BY"]
            b=v["AY"]+v["BX"]
            cross_total[b]+=1
            signs[(a>b)-(a<b)]+=1
            accepted=int(a==2)+int(b==2)
            ways*=accepted
            attested*=int(a==2)
            prior[earlier[q]["32"]["result"]+"/"+str(b)]+=1
        m,n=signs[1],signs[-1]
        p=min(1.0,2.0*sum(comb(m+n,j) for j in range(min(m,n)+1))/(2**(m+n)))
        return dict(pairs=len(group),agreement_yes=quality,one_yes=dissent,swaps=dict(cross_total),
                    original_leads=m,exchanged_leads=n,sign_p=p,prior=prior,
                    complete_pairing_choices=str(ways),fully_attested_choices=str(attested))
    results={}
    for label,items in (("all",set(reference)),("without_recognition",set(reference)-known),
                        ("BB",{q for q in reference if reference[q]["author"]=="BB"}),
                        ("BH",{q for q in reference if reference[q]["author"]=="BH"})):
        results[label]=count(items)
        print(label,results[label]["pairs"],results[label]["swaps"],results[label]["complete_pairing_choices"])
    assert sum(raw.values())==768
    put(out,encoded(dict(recount=results,votes={"/".join(k):v for k,v in raw.items()})))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
