"""Validate returned selections mechanically without adding or correcting proposals."""
from pathlib import Path
from collections import Counter
import sys
from after import HERE, load, save, listnums, string, h, phrase
from first_select import compare, gaps, ALLOWED


def books(raw,sample):
    t=load(sample/"targets.csv")
    by={r["target"]:r for r in t}
    z={r["code"]:[]for r in t}
    for line in (raw/"forms.tsv").open():
        pin=line.partition("\t")[0]
        if pin not in by:continue
        _,n,*w=line.rstrip().split("\t")
        x=by[pin]
        if int(n)<int(x["para"]):continue
        if n==x["para"]:assert h(string(w))==x["digest"]
        z[x["code"]].extend(w)
    assert all(len(z[r["code"]])==int(r["available"])for r in t)
    return z


def freeze(raw,sample):
    z=books(raw,sample)
    a=load(sample/"targets.csv")
    replies={r["reader"]:r for r in load(sample/"checks.csv")}
    yes=[];rejected=[]
    seen=set();size=Counter()
    for row in a:
        name=row["reader"];c=row["code"]
        assert row["packet"]==replies[name]["request"]
        if not replies[name]["answer"]:continue
        content=(sample/(name+".psv")).read_text()
        assert h(content)==replies[name]["answer"]
        for i,t in enumerate(content.splitlines(),1):
            if not t.strip():continue
            error=""
            try:
                positions,gloss=t.split("|")
                p=listnums(positions);n=len(p);d=gaps(p)
                if not gloss.strip()or n not in (5,6):error="format"
                elif not set(d)<=set(ALLOWED)or p[-1]>int(row["words"]):error="index or advance"
                elif d[1:].count(1)>2 or sum(x>1 for x in d[1:])<2:error="adjacent"
                elif (c,p)in seen:error="duplicate"
                elif size[c,n]>=(4 if n==5 else 8):error="cap"
            except ValueError:error="format"
            if error:
                rejected.append(dict(code=c,line=i,error=error))
                continue
            size[c,n]+=1;seen.add((c,p))
            q=compare(p)
            yes.append(dict(id=len(yes)+1,code=c,n=n,actual=string(p),other=string(q),steps=string(d),
                          reordered=string(gaps(q)),fixed=int(p==q),original=h(phrase(z[c],p)),
                          comparison=h(phrase(z[c],q)),gloss=gloss.strip(),line=i))
    save(sample/"rejected.csv",rejected,["code","line","error"])
    save(sample/"frozen.csv",yes,["id","code","n","actual","other","steps","reordered","fixed",
                                  "original","comparison","gloss","line"])
    print(size,"excluded",len(rejected))


if __name__=="__main__":freeze(*map(Path,sys.argv[1:]))
