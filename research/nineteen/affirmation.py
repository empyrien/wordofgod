"""Can a second series supply named letters that the attributes missed?"""
from prayers import records, normalize, paragraphs, Path, sys, LETTERS, save
from counts import ABC

AFFIRM={127,142,144,162,177,192}
NEGATE={141,143,148,161,178,180,189,664}


def marker(w,strict):
    for j,x in enumerate(w):
        if x in LETTERS and (not strict or (j and w[j-1]=="ذات")):
            return x
    return ""


def series(rows,strict,skip):
    pairs=[(i,marker(w,strict)) for i,w in rows]
    if skip:pairs=[(i,x) for i,x in pairs if x][:28]
    s="".join(LETTERS.get(x,"-") for _,x in pairs)
    return dict(stream=s,names=pairs,forward=sum(a==b for a,b in zip(ABC,s)),
                reverse=sum(a==b for a,b in zip(ABC[::-1],s)))


def study(folder):
    result={}
    for pin,_,raw in records(folder,"BB"):
        n=int(pin[2:])
        if n not in AFFIRM|NEGATE|{681}:continue
        rows=list(enumerate([normalize(p).split() for p in paragraphs(raw)],1))
        if n==681:rows=rows[1:29]
        strict=series(rows,True,n!=681)
        loose=series(rows,False,n!=681)
        direction="reverse" if n in NEGATE else "forward"
        d=dict(strict=strict,loose=loose,direction=direction)
        if n==681:
            fields=[w[w.index("التي")-1] for _,w in rows]
            attrs="".join(x[1] for x in fields)
            index=[j for j,c in enumerate(ABC) if c!=attrs[j]]
            assert index==[8,11,15,17,25]
            d.update(attributes=fields,initials=attrs,predicted="طلعصض",
                     found="".join(strict["stream"][j] for j in index))
            d["passed"]=d["predicted"]==d["found"]
        else:d["passed"]=strict[direction]>=26
        result[pin]=d
        print(pin,direction,strict["stream"],loose["stream"],d["passed"],d.get("found",""))
    assert len(result)==15
    return result


if __name__=="__main__":
    save("affirmation.json",study(Path(sys.argv[1])))
