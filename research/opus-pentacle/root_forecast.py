"""Generate written templates and forecasts in two stages. See root-order-plan.md.
python3 -B root_forecast.py NEW_STAGE_1_DIRECTORY
python3 -B root_forecast.py NEW_STAGE_2_DIRECTORY COLLECTION
"""
from pathlib import Path
import json,sys
from hashlib import sha256
from evaluate_forms import read,put
from next_forms import normalize,inclusion

FORMS=Path("../bell")
FIRST=Path("root-forms")
SECOND=Path("root-second")
FOLD=str.maketrans("ؤئةء","ويها")


def templates():
    a=json.loads((FORMS/"orders.json").read_text())["series"]
    b=json.loads((FORMS/"compare.json").read_text())
    y=[]
    for i,r in enumerate(a):
        v=r["tails"][:]
        if i==2:
            for j in (7,10,32,33):v.insert(j-1,None)
        for j,u,w in b[i]["differences"]:
            assert v[j-1]==u
            v[j-1]=w
        assert len(v)==38 and all(v)
        y.append(v)
    result=[]
    for j in range(20,38):
        words={r[j-1]for r in y}
        assert len(words)==1
        s=words.pop()
        assert s.startswith("القدمذي")
        t=s[len("القدمذي"):]
        mask=t.translate(str.maketrans("قدم","XYZ"))
        # In مـ and its expanded prefixes the initial m is not radical.
        # Treat every m before the qaf as part of that prefix.
        i=mask.index("X")
        mask=mask[:i].replace("Z","م")+mask[i:]
        assert set("XYZ")<=set(mask)
        result.append(dict(slot=j,word=t,mask=mask,
                           jml=mask.translate(str.maketrans("XYZ","جمل")),
                           nwr=mask.translate(str.maketrans("XYZ","نور"))))
    return result


def target(source,n):
    t=next(dict(rows)[n]for pin,g,rows in inclusion.readings(source)if pin=="BB00005")
    w=normalize(t).split()
    stem="الجمل"if n==838 else "النور"
    a=[]
    for j,v in enumerate(w):
        if v=="ذي"and j and w[j-1]==stem:
            word=w[j+1]if j+1<len(w)else ""
            a.append(dict(paragraph=n,position=len(a)+1,dhi=j+1,head=stem,word=word,fold=word.translate(FOLD)))
    assert len(a)==(10 if n==838 else 8)
    return a


def cross(x):
    if not x.startswith("ال"):return ""
    a=list(x);start=2
    for u,v in zip("جمل","نور"):
        i=x.find(u,start)
        if i<0:return ""
        a[i]=v
        start=i+1
    return "".join(a)


def jml(source):
    return [dict(**r,primary=k-2 if k>2 else "",nwr=cross(r["fold"])if k>2 else "")
            for k,r in enumerate(target(source,838),1)]


def main(d,source=None):
    d.mkdir()
    x=templates()
    if source is None:
        put(d,"candidates",x)
    else:
        assert read(FIRST/"candidates.csv")==[{k:str(v) for k,v in u.items()}for u in x]
        put(d,"jml",jml(source))
    for f in sorted(d.glob("*.csv")):print(f,sha256(f.read_bytes()).hexdigest())


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
