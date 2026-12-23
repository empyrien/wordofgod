"""Read exactly the previously registered positions and compare the next references.
python3 -B pen_return.py COLLECTION PREDICTION_DIR EMPTY_DIR
"""
import csv,sys
from collections import defaultdict,Counter
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
from pen_index import save,locate,fingerprint,keys,inclusion,modes


def read(folder):
    def records(file):
        with file.open(encoding="utf8",newline="") as f:
            return list(csv.DictReader(f))
    for rec in records(folder/"sums.csv"):
        assert sha256((folder/rec["file"]).read_bytes()).hexdigest()==rec["sha256"]
    return records(folder/"predictions.csv")


def match(a,w,rows,ends):
    slots=[int(x)-1 for x in a["positions"].split()]
    n=int(a["n"])
    assert len(slots)==n
    assert all(" ".join(w[j:j+2])==a["pair"] for j in slots)
    opts=[w[j+2] for j in slots]
    assert fingerprint(opts)==a["hash"]
    k=int(a["ordinal"])-1
    word=opts[k] if k<n else ""
    assert a["guess"]==word
    if word:
        assert slots[k]+3==int(a["target"])
    start=slots[-1]+3
    size=min(400,len(w)-start)
    # A demonstrative must be entirely inside the window. A new instance of the
    # exact generating pair is not a new reference to its own response word.
    breaks=set(ends)
    def choices(i,j):
        return [(x+1,w[x+1]) for x in range(i,j-1) if x+1 not in breaks
                and w[x]=="ذلك" and w[x+1] in opts
                and not(x>0 and x not in breaks and " ".join(w[x-1:x+1])==a["pair"])]
    refs=choices(start,start+size)
    past=choices(max(0,slots[0]-400),slots[0])
    bare=next(((j,w[j]) for j in range(start,start+size) if w[j] in opts),(None,""))
    j,y=refs[0] if refs else (None,"")
    ix=locate(j,rows,ends) if refs else ("","")
    eligible=int(bool(word and size>=2))
    after=[str(t+1) for t,v in enumerate(opts)if v==y]
    def hit(t):
        return int(bool(y and 0<=t<n and opts[t]==y)) if eligible else ""
    return dict(eligible=eligible,room=size,
        return_at=j+1 if refs else "",rp=ix[0],rw=ix[1],returned=y,
        delay=j-start+1 if refs else "",indices=" ".join(after),ways=len(after),
        hit=hit(k),previous=hit(k-1),following=hit(k+1),last_hit=hit(n-1),
        short=int(bool(word and refs and j-start<100 and y==word)) if eligible else "",
        earlier=int(bool(word and past and past[0][1]==word)) if eligible else "",
        bare_word=bare[1],bare_hit=int(word==bare[1])if eligible else "",
        locations=" ".join(str(t+1) for t,_ in refs),
        later_hit=int(bool(word and any(x==word for _,x in refs[1:])))if eligible else "")


def tail(values,k):
    """P(S >= k) with independent uniform circular offsets, allowing repeat subjects."""
    probs=[Fraction(1)]
    for chance in values:
        probs.append(Fraction(0))
        for i in range(len(probs)-1,0,-1):
            probs[i]=(1-chance)*probs[i]+chance*probs[i-1]
        probs[0]*=1-chance
    return float(sum(probs[k:]))


def summarize(pools):
    for label,v in sorted(pools.items()):
        chosen=set()
        used=[]
        for a in sorted(v,key=lambda a:(a["pin"],int(a["start"]))):
            if a["eligible"] and a["family"] not in chosen:
                chosen.add(a["family"])
                used.append(a)
        hits=sum(a["hit"] for a in used)
        ref=[a for a in used if a["returned"]]
        vals=[Fraction(a["ways"],int(a["n"])) for a in ref]
        yield (*label,len(v),sum(a["eligible"] for a in v),len(used),len(ref),hits,
               *(sum(a[k] for a in used)for k in ("previous","following","last_hit","short","earlier","bare_hit","later_hit")),
               round(float(sum(vals)),6),round(tail(vals,hits),8)if vals else "")


def run(source,base,out):
    rows=read(base)
    plans=defaultdict(list)
    for a in rows:
        plans[a["pin"],a["spell"]].append(a)
    results=[]
    pools=defaultdict(list)
    for pin,fam,ps in inclusion.readings(source):
        if not any((pin,s) in plans for s in ("attach","fold")):
            continue
        for spell,parts in modes(ps):
            if (pin,spell) not in plans:
                continue
            w=[x for _,v in parts for x in v]
            _,ends=keys(parts)
            for a in plans[pin,spell]:
                assert fam==a["family"]
                record={**a,**match(a,w,parts,ends)}
                results.append([v for k,v in record.items() if k not in ("positions","hash")])
                if a["first"]=="1":
                    pools[tuple(a[k]for k in ["author","familiar","spell","cap","group"])].append(record)
    assert len(results)==len(rows)
    out.mkdir()
    save(out,"references"," ".join(k for k in record if k not in ("positions","hash")),results)
    save(out,"decisions","author familiar spell cap group assignments eligible families with_reference hits previous following last_hit short earlier bare_hit later_hit expected p",summarize(pools))


def tests():
    assert tail([Fraction(1,2),Fraction(1,3)],2)==1/6
    assert tail([Fraction(1,2),Fraction(1,3)],1)==2/3
    opts=["الفجر","الليل","النهار","الصبح","الليل"]
    items=" ".join("من ذلك "+x for x in opts)
    def case(rest,ordinal=2):
        w=(items+" "+rest).split()
        a=dict(n=5,pair="من ذلك",positions="1 4 7 10 13",ordinal=ordinal,guess=opts[ordinal-1]if ordinal<=5 else "",
               target=ordinal*3,hash=fingerprint(opts))
        return match(a,w,[(44,w)],[len(w)])
    r=case("ثم ذلك الليل")
    assert r["hit"]==1 and r["ways"]==2 and r["delay"]==3 and r["rw"]==18
    r=case("ذلك الفجر ذلك الليل")
    assert r["hit"]==0 and r["later_hit"]==1 and r["previous"]==1
    assert case("من ذلك الليل")["hit"]==0
    assert case("ذلك الليل",6)["eligible"]==0
    assert case("")["eligible"]==0
    assert case("و "*399+"ذلك الليل")["hit"]==0
    assert case("و "*398+"ذلك الليل")["hit"]==1


if __name__=="__main__":
    tests()
    if len(sys.argv)>1:
        run(*(Path(x)for x in sys.argv[1:]))
