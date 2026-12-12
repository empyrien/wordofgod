"""Exact written-form restriction and a fixed-window comparison for BB00432."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"nineteen"))
from prayers import records, paragraphs, normalize
from comparisons import comparison_files
import json


@lru_cache(200000)
def allowed(w):
    return set(w.removesuffix("ي"))<=set("احدرسصطعكگلمهوءئؤ")


def measure(pin,t,r):
    if not t:
        return
    r["texts"]+=1
    begin=0
    bad=0
    options=[allowed(w) for w in t]
    for j,ok in enumerate(options+[False]):
        if not ok:
            if j-begin>r["max_length"]:
                r["max_length"]=j-begin
                r["max_distinct"]=len(set(t[begin:j]))
                r["max_place"]=[pin,begin+1]
            if j-begin>=30:
                r["long_runs"].append([pin,begin+1,j,len(set(t[begin:j]))])
            begin=j+1
        if j==len(t):break
        bad+=not ok
        if j>=320:bad-=not options[j-320]
        if j>=319:
            r["windows"]+=1
            r["passing"]+=bad==0
            if bad<r["min_breaks"]:
                r["min_breaks"]=bad
                r["min_place"]=[pin,j-318]


def audit(folder,other):
    out={}
    def add(cat,pin,t):
        r=out.setdefault(cat,dict(texts=0,windows=0,passing=0,min_breaks=321,
                                 max_length=0,long_runs=[]))
        measure(pin,t,r)
    for pin,_,raw in sorted(records(folder),key=lambda x:x[0]):
        ps=[normalize(p) for p in paragraphs(raw)]
        w=" ".join(ps).split()
        if pin=="BB00432":
            body=w[len(ps[0].split()):-7]
            assert w[-7:]=="سبحانك عما يصفون الحمد لله رب العالمين".split()
            assert len(body)==320 and all(map(allowed,body))
            out["body"]=dict(words=len(body),distinct=len(set(body)),letters=len("".join(body)),
                             counts=Counter("".join(body)),final_ya=[p for p in body if p.endswith("ي")],
                             exceptions=[i for i,p in enumerate(w,1) if not allowed(p)])
        else:
            add(pin[:2],pin,w)
    for k,ps in comparison_files(other):
        add(k,k," ".join(ps).split())
    return out


if __name__=="__main__":
    obj=audit(Path(sys.argv[1]),Path(sys.argv[2]))
    print(obj)
    buf=(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
    dest=Path(__file__).with_name("constraint.json")
    if "--create" in sys.argv:
        with dest.open("xb") as f:f.write(buf)
    else:assert dest.read_bytes()==buf
