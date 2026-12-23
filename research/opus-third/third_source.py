"""Additional source check. See third-source-plan.md. No number is inferred from wording.
python3 -B third_source.py COLLECTION QURAN_JSON NEW.json
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys

from numbered import REF, digest, encoded, put, load, portions, units, inclusion, s

WATCH={
    "BB00015": [45],
    "BB00003": [160,825,3860,3989,4018,4165,4506],
    "BB00026": [59,60,61],
    "BB00008": [298],
    "BH00020": [41]
}
VERSES=[(13,2),(13,3),(29,4),(29,5),(29,51),(1,5),(2,2),(25,2)]
METHODS=("written","waw","alif","waw-alif")

def compare_words(words,rule):
    out=[]
    for x in words:
        if "waw" in rule and out and out[-1][0]=="و" and not x.normal.isdigit():
            w=out.pop()
            out.append(("و"+x.normal,w[1],x))
        else:
            out.append((x.normal,x,x))
    if "alif" in rule:
        out=[(t.replace("ا","") or t,a,b) for t,a,b in out]
    return out

def key(text):
    return tuple(t[0] for t in text)

def hit(span):
    a,b=span[0][1],span[-1][2]
    return [a.par,a.position,b.par,b.position]

def overlap(text,verse):
    a=key(text)
    best=0
    results=[]
    for x,word in enumerate(a):
        for y,term in enumerate(verse):
            if word!=term:
                continue
            k=1
            while x+k<len(a) and y+k<len(verse) and a[x+k]==verse[y+k]:
                k+=1
            if k>best:
                best=k
                results=[]
            if k==best:
                results.append(dict(position=hit(text[x:x+k]),at=y+1,words=list(verse[y:y+k])))
    return dict(length=best,hits=results)

def refs(q):
    result={}
    for c,n in VERSES:
        ch=q[c-1]
        assert ch["id"]==c
        v=ch["verses"][n-1]
        assert v["id"]==n
        seq,=list(portions([(1,v["text"])]))
        result[str(c)+"."+str(n)]=seq
    return result

def review(base,ref):
    assert digest(ref.read_bytes())==REF
    verses=refs(load(ref))
    reference={m:{k:key(compare_words(v,m)) for k,v in verses.items()} for m in METHODS}
    checks={}
    firsts=set()
    for m,v in reference.items():
        q=v["13.2"]
        checks[m]={"opening":q[:8],"ending":q[-3:]}
        firsts.update(w[0] for w in checks[m].values())
    stats=Counter()
    found=[]
    local=[]
    for pin,family,paras in inclusion.readings(base):
        stats[pin[:2]]+=1
        for seq in portions(paras):
            if pin in WATCH:
                for pn in WATCH[pin]:
                    if not seq[0].par<=pn<=seq[-1].par:
                        continue
                    para=[t for t in seq if t.par==pn]
                    if para:
                        for m in METHODS:
                            part=compare_words(para,m)
                            scores={k:overlap(part,v) for k,v in reference[m].items()}
                            local.append(dict(pin=pin,par=pn,position=hit(part),method=m,scores=scores))
            if not any(t.normal in firsts or t.normal.replace("ا","") in firsts for t in seq):
                continue
            for m in METHODS:
                t=compare_words(seq,m)
                a=key(t)
                for i,v in enumerate(a):
                    if v not in firsts:
                        continue
                    for label,pattern in checks[m].items():
                        k=len(pattern)
                        if a[i:i+k]==pattern:
                            start,end=t[i][1],t[i+k-1][2]
                            original=[z.written for z in seq if (start.par,start.position)<=
                                      (z.par,z.position)<=(end.par,end.position)]
                            found.append(dict(pin=pin,family=family,location=hit(t[i:i+k]),
                                              method=m,part=label,original=original))
    assert stats=={"BB":651,"BH":11661}
    assert {(x["pin"],x["par"]) for x in local}=={(p,n) for p,ns in WATCH.items() for n in ns}
    print(stats,Counter((x["method"],x["part"],x["pin"][:2]) for x in found))
    return dict(stats=stats,queries=checks,records=found,selected=local)

def tests():
    line,=list(portions([(1,"القلم و الورق والكتاب ثم و القلم")]))
    for m,expected in zip(METHODS,(1,3,1,3)):
        q,=list(portions([(1,"هنا القلم والورق والكتاب")]))
        d=overlap(compare_words(line,m),key(compare_words(q,m)))
        assert d["length"]==expected,(m,d)
    two=list(portions([(2,"هذا ... ذاك")]))
    assert [x[0].position for x in two]==[1,2]
    print("Artificial joins and spelling checks passed.")

if __name__=="__main__":
    tests()
    if len(sys.argv)>1:
        base,ref,out=map(Path,sys.argv[1:])
        put(out,encoded(review(base,ref)))
