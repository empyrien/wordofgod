"""Independent check of the two narrow follow-ups from the original source tokens.
Does not import meeting, after_verse or third_source. Use the numbered.py tokenizer.

python3 -B verify_meeting.py COLLECTION QURAN_JSON trial/numbers
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from numbered import REF, digest, load, inclusion, portions


def as_words(t,loose):
    out=[]
    for w in t:
        z=w.normal
        if loose and out and out[-1]=="و" and not z.isdigit():
            out[-1]+=z
        else:
            out.append(z)
    return [(k.strip() if not loose else k.replace("ا","") or k) for k in out]


def ngrams(t,k):
    return zip(*(t[j:] for j in range(k)))


def read_quran(ref):
    tables=[defaultdict(set),defaultdict(set)]
    endings=defaultdict(set)
    belongs=defaultdict(set)
    for ch in load(ref):
        for v in ch["verses"]:
            name="{}.{}".format(ch["id"],v["id"])
            t,=portions([(1,v["text"])])
            for loose in (False,True):
                a=as_words(t,loose)
                for g in ngrams(a,5):
                    tables[loose][g].add(name)
                if not loose and len(a)>=3:
                    endings[tuple(a[-3:])].add(name)
                    for q in ngrams(a,3):
                        belongs[q].add(name)
    eligible={g:next(iter(z)) for g,z in endings.items() if len(belongs[g])==1}
    assert eligible["بلقاء","ربكم","توقنون"]=="13.2"
    return tables,eligible


def cues(words):
    # Explicit enumeration to check that nothing except the declared forms scored.
    accept={"انظر","فانظر","وانظر","ببين","وببين","فببين","التفت","والتفت","فالتفت"}
    lead=min((i for i,a in enumerate(words[:3]) if a in accept),default=None)
    relations=[(i,j) for i,v in enumerate(words) if "خلق" in v
               for j,z in enumerate(words) if "لقا" in z and i!=j]
    usable=[(i,j) for i,j in relations if lead is not None and min(i,j)>lead]
    return dict(exact=words[:1] in (["انظر"],["ببين"]),both=bool(relations),
                creation_first=any(i<j for i,j in usable),meeting_first=any(i>j for i,j in usable),
                joint=bool(usable))


def spot(x,i):
    return (x[i].par,x[i].position,x[i+2].par,x[i+2].position)


def run(folder,ref,done):
    assert digest(ref.read_bytes())==REF
    tables,eligible=read_quran(ref)
    prior=load(done/"meeting.json")
    data=load(done/"after-verse.json")
    assert data["unique_ends"]==len(eligible)
    a={(r["pin"],tuple(r["place"])):r for r in prior["records"]}
    b={(r["pin"],tuple(r["place"])):r for r in data["targets"]}
    c={(pin,tuple(r["place"])):r for pin,items in data["controls"].items() for r in items}
    assert len(a)==len(b)==18
    assert set(data["controls"])=={"BB00034","BB00679","BB00087","BB00506","BB00052","BB00302"}
    count=Counter()
    for pin,family,paras in inclusion.readings(folder):
        if pin not in {i for i,_ in b}:
            continue
        for part in portions(paras):
            v=as_words(part,False)
            ends=[(n,eligible[q]) for n,q in enumerate(ngrams(v,3)) if q in eligible]
            triggers=[i for i,q in ends if q=="13.2"]
            blocked=set(k for i in triggers for k in range(i-80,i+81))
            for i,label in ends:
                k=pin,spot(part,i)
                right=part[i+3:i+43]
                left=part[max(0,i-40):i]
                if label=="13.2":
                    m=a.pop(k)
                    r=b.pop(k)
                    assert family==m["family"]==r["family"]
                    for name,sequence in (("before",left),("after",right)):
                        assert m[name]["available"]==len(sequence)
                        for rule,table in zip(("written","waw-alif"),tables):
                            matches=[g for g in ngrams(as_words(sequence,rule!="written"),5)
                                     if len(table[g])==1]
                            result=m[name][rule]
                            if matches:
                                one=matches[-1 if name=="before" else 0]
                                assert result["words"]==list(one)
                                assert table[one]=={result["first"]}
                            else:
                                assert result["first"] is None
                            if result["first"]=="29.5":
                                count["29.5 "+name+" "+rule]+=1
                            count["direction comparisons"]+=1
                    for field,truth in cues(as_words(left,False)).items():
                        assert r["prior"][field]==truth
                    tag="test" if r["fresh"] else "exposed"
                elif pin in data["controls"] and i not in blocked and len(right)==40:
                    blocked.update(range(i,i+43))
                    r=c.pop(k)
                    assert r["ref"]==label
                    tag="control"
                else:
                    continue
                flags=cues(as_words(right,False))
                count[tag]+=1
                for key,truth in flags.items():
                    assert r["ahead"][key]==truth
                    count[tag+" "+key]+=int(truth)
    assert not a and not b and not c
    print("All first, last, cue, position and control checks agree.")
    print(dict(sorted(count.items())))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
