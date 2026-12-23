"""Fixed first word and joint screen. See after-verse-plan.md.
python3 -B after_verse.py
python3 -B after_verse.py COLLECTION QURAN_JSON trial/numbers/meeting.json NEW.json
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from meeting import REF,digest,encoded,put,load,portions,inclusion,verses
from numbered import s

PRIOR="c9f8d4b1ccef093133cd05191457f4b223cacfa6ea33cf0689bfbc12f1d49efe"
ANCHOR="13.2"
SET={"BB00034":55,"BB00679":11,"BB00087":11,"BB00506":5,"BB00052":9,"BB00302":6}
BOTH={s.normalize(z) for z in ("انظر","ببین")}
CUES={p+w for p in ("","ف","و") for w in BOTH|{"التفت"}}
STEMS=("خلق","لقا","ايقان","يقين","سبب","علت")


def describe(seq):
    assert len(seq)<=40
    def show(j):
        w=seq[j]
        return dict(rank=j+1,location=[w.par,w.position],written=w.written)
    pos=next((j for j,w in enumerate(seq[:3]) if w.normal in CUES),None)
    words={stem:[j for j,v in enumerate(seq) if stem in v.normal] for stem in STEMS}
    pairs=[(a,b) for a in words["خلق"] for b in words["لقا"] if a!=b]
    ordered=[(a,b) for a,b in pairs if pos is not None and min(a,b)>pos]
    return dict(length=len(seq),first=show(0) if seq else None,
                exact=bool(seq and seq[0].normal in BOTH),
                cue=show(pos) if pos is not None else None,
                stems={k:[show(j) for j in offsets] for k,offsets in words.items() if offsets},
                both=bool(pairs),joint=bool(ordered),
                creation_first=any(a<b for a,b in ordered),
                meeting_first=any(a>b for a,b in ordered))


def ends(items):
    where=defaultdict(set)
    tail={}
    for name,seq in items:
        words=tuple(v.normal for v in seq)
        if len(words)>=3:
            tail[name]=words[-3:]
        for i in range(len(words)-2):
            where[words[i:i+3]].add(name)
    return {t:n for n,t in tail.items() if where[t]=={n}},tail,where


def take(eligible,anchors):
    previous=None
    for i in sorted(eligible):
        if any(abs(i-a)<=80 for a in anchors):
            continue
        if previous is None or i-previous>=43:
            previous=i
            yield i


def row(segment,i,name):
    return dict(ref=name,place=[segment[i].par,segment[i].position,
                                segment[i+2].par,segment[i+2].position],
                expression=[x.written for x in segment[i:i+3]],
                ahead=describe(segment[i+3:i+43]))


def tally(rows):
    f=("exact","both","joint","creation_first","meeting_first")
    d={field:sum(x[field] for x in rows) for field in f}
    return dict(d,total=len(rows),imperative=sum(x["cue"] is not None for x in rows))


def scan(base,quran,ledger,out):
    assert digest(quran.read_bytes())==REF and digest(ledger.read_bytes())==PRIOR
    old=load(ledger)
    approved={(a["pin"],*a["place"]):a["family"] for a in old["records"]}
    assert len(approved)==18
    keys,tail,where=ends(verses(load(quran)))
    seed=tail[ANCHOR]
    assert seed==("بلقاء","ربكم","توقنون")
    targets=[]
    controls={}
    keep={k[0] for k in approved}
    for pin,family,paras in inclusion.readings(base):
        if pin not in keep:
            continue
        if pin in SET:
            controls[pin]=[]
        for part in portions(paras):
            original=[p.normal for p in part]
            refs={}
            anchors=[]
            for i in range(len(part)-2):
                triple=tuple(original[i:i+3])
                if triple==seed:
                    anchors.append(i)
                elif pin in SET and triple in keys and i+43<=len(part):
                    refs[i]=keys[triple]
            for i in anchors:
                r=row(part,i,ANCHOR)
                assert approved.pop((pin,*r["place"]))==family
                targets.append(dict(r,pin=pin,family=family,fresh=pin in SET,
                                    prior=describe(part[max(0,i-40):i])))
            for i in take(refs,anchors):
                controls[pin].append(row(part,i,refs[i]))
    assert not approved
    six=[r for r in targets if r["fresh"]]
    family={r["family"] for r in six}
    assert len(six)==len(family)==6
    assert {r["pin"]:r["place"][0] for r in six}==SET
    assert all(r["fresh"] or r["family"] not in family for r in targets)
    counts={p:tally([r["ahead"] for r in v]) for p,v in sorted(controls.items())}
    aggregate=tally([r["ahead"] for r in six])
    totals=dict(test=aggregate,reverse=tally([r["prior"] for r in six]),
                all_anchors=tally([r["ahead"] for r in targets]),
                controls=counts)
    for r in six:
        c=counts[r["pin"]]
        r["control_check"]=c["total"]>=2 and 2*c["joint"]<c["total"]
    # A positive numerical screen is provisional even if the counts meet the threshold.
    numeric=aggregate["joint"]>=3 and keys.get(seed)==ANCHOR and all(
        r["control_check"] for r in six if r["ahead"]["joint"])
    print(totals)
    print("First-word rule",aggregate["exact"]>=3,"joint before review",numeric)
    put(out,encoded(dict(source=PRIOR,reference=REF,unique_ends=len(keys),
                        seed_in=sorted(where[seed]),screen=numeric,
                        totals=totals,targets=targets,controls=controls)))


def unit():
    def line(text):
        t,=list(portions([(1,text)]))
        return t
    a=describe(line("انظر الى خلق السموات لاجل اللقاء"))
    assert a["exact"] and a["creation_first"] and a["joint"]
    b=describe(line("ثم و فالتفت للقاء الناس و الخلق"))
    assert b["meeting_first"] and b["joint"] and not b["exact"]
    assert not describe(line("ببین خلقلقاء"))["both"]
    assert not describe(line("خلق انظر الى اللقاء"))["joint"]
    assert not describe(line("في هذه الدار انظر الى خلق الانام و اللقاء"))["joint"]
    assert not describe([])["exact"]
    assert list(take([5,6,47,48,115,149,309,310],[229]))==[5,48,115,310]
    t=line("كتب في لسان قومه")
    other=line("في لسان قومه ثم اتى")
    chosen,tail,where=ends([("a",t),("b",other)])
    assert tail["a"] not in chosen and chosen[tail["b"]]=="b"
    print("Passed direction, cue, repeated words, cutoffs and ambiguous refs.")


if __name__=="__main__":
    unit()
    if len(sys.argv)>1:
        scan(*map(Path,sys.argv[1:]))
