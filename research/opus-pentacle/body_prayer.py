"""Recover the continuous versions of the prayer and the predeclared word lengths."""
from pathlib import Path
import json, re, sys
from html import unescape
from difflib import SequenceMatcher

from ending import attach,normalize,inclusion
from body_rows import sha,line


def versions(root):
    meta=inclusion.inv.catalog(root/"collection")["BB00490"]
    paras=next(p for k,g,p in inclusion.readings(root/"collection","BB") if k=="BB00490")
    assert len(paras)==4
    raw=[p for n,p in paras]
    full=raw[0].split()
    first=next(i for i,t in enumerate(full) if normalize(t)=="بسم")
    pi=[" ".join(full[first:])]+raw[1:]
    h=(root/"plates"/"body490.html").read_text(encoding="utf8")
    section=h.split('id="118775566"',1)[1].split('</div>',1)[0]
    brl=[unescape(s.split("</",1)[0]) for s in section.split('</a>')[1:] if not s.startswith("<")]
    assert len(brl)==4
    catalog=meta["First line (original)"].split(".")[0]
    assert normalize(catalog)==normalize(brl[0])
    return dict(all=raw,pi=pi,inc=[catalog]+pi[1:],brl=brl)


def words(rows):
    return normalize(" ".join(rows)).split()


def spell(w):
    joined=list(attach(w))
    stops=[]
    j=0
    for t in joined:
        n=""
        while len(n)<len(t):
            n+=w[j]
            j+=1
        assert n==t
        stops.append(j)
    assert j==len(w)
    return joined,stops


def forms(d):
    for source,rows in d.items():
        for tag,p in (("full",rows),("body",rows[1:])):
            if tag=='body' and source in ('all','inc'):
                continue
            w=words(p)
            z,b=spell(w)
            yield source+"-"+tag,{"raw":[len(s.split()) for s in p],
                "total":sum(len(s.split()) for s in p),
                "letters":len("".join(w)),"ordinary":len(w),"joined":len(z),
                "waw":w.count("و"),"fa":w.count("ف"),
                "word_hash":sha(" ".join(w).encode()),"joined_hash":sha(" ".join(z).encode())}


def starts(w,j):
    w=list(w)
    if len(w)<=j:
        return False
    t=w[j]
    if t in ("و","ف") and j+1<len(w):
        t+=w[j+1]
    return t in {"قل","سبحانك","تبارك","لله","ولله","وكان"}


def steps(n,k):
    return [i-k for i in range(11,209,11) if i-k<n]


def rise(w):
    return [dict(offset=-k,available=len(steps(len(w),k)),
                 count=sum(starts(w,j) for j in steps(len(w),k))) for k in range(11)]


def law(w):
    locs=[j for j in steps(len(w),0) if starts(w,j)]
    return dict(hits=locs,offsets=rise(w))


def summary(raw):
    figures=dict(forms(raw))
    q={}
    for k in ('pi','brl'):
        for tag,ps in (("whole",raw[k]),("body",raw[k][1:])):
            w=words(ps)
            z,ends=spell(w)
            q[k+"-"+tag]={"written":law(w),"joined":law(z)}
    labels=[words(raw[k])[0] for k in ("pi","brl")]
    assert labels[0]==labels[1]=='بسم'
    x=attach(words(raw["pi"]))
    y=attach(words(raw["brl"]))
    disagreements=[]
    for kind,a,b,c,d in SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if kind!="equal":
            disagreements.append(dict(pi=[a+1," ".join(x[a:b])],brl=[c+1," ".join(y[c:d])]))
    distances=[round(line(k)[-1],2) for k in range(5)]
    template=[]
    assert len(x)==175
    for j in range(5):
        seq=x[35*j:35*(j+1)]
        template.append({"start":seq[:2],"last":seq[-2:],"line":j+1,
                         "length":distances[j],
                         "nearest":round(len(x)*sum(distances[:j+1])/sum(distances))})
    return dict(counts=figures,mechanical=q,comparison=disagreements,equal_rows=template)


if __name__=="__main__":
    assert not starts(["و","ما"],0) and starts(["و","كان"],0)
    assert spell(["و","عن","كل","و","هو"])[1]==[2,3,5]
    assert steps(212,0)[-1]==198 and steps(212,10)[-1]==188
    if len(sys.argv)>1:
        out=summary(versions(Path(sys.argv[1])))
        with Path(sys.argv[2]).open("x") as f:
            json.dump(out,f,ensure_ascii=False,indent=1,sort_keys=True)
            f.write("\n")
