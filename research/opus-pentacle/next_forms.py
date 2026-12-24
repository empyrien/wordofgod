"""Emit predictions without reading any BB00116 derivatives. See beyond-twenties.md.
python3 -B next_forms.py COLLECTION NEW_CSV
"""
from pathlib import Path
from twenty_find import normalize,blocks,FORMS
from twenty_score import REG,PLAN
from ending import inclusion
from hashlib import sha256
import sys,csv


def proposed(z):
    if not (z.startswith("ال")and len(z)==5):
        return ("",)*4
    x,y,v=z[2:]
    return ("ال"+x+y+"ا"+v+"ين",z+"ين","ال"+x+y+"ا"+v+"ات","ال"+x+"ا"+y+v+"ين")


def anchor(base):
    assert sha256(REG.read_bytes()).hexdigest()==PLAN
    r=next(z for z in csv.DictReader(REG.open()) if z["pin"]=="BB00116")
    assert r["formula"]=="سبحان الله"
    known=[tuple(map(int,z.split(".")))for z in r["positions"].split()]
    text=next(t for p,g,t in inclusion.readings(base) if p=="BB00116")
    raw=normalize(dict(text)[3]).split()
    anchors=[k for n,k in known if n==3]
    assert len(anchors)==35
    for q,k in enumerate(anchors,1):
        i=k-1
        assert raw[i:i+2]==["سبحان","الله"]
        word=raw[i+2]
        a,b,c,d=proposed(word)
        yield dict(entry=q+12,paragraph=3,start=k,item=q,tested=int(3<=q<=34),subject=word,
                   particle="ذي",target=a,simple=b,feminine=c,other=d)


if __name__=="__main__":
    sample=list(anchor(Path(sys.argv[1])))
    with Path(sys.argv[2]).open("x",encoding="utf-8",newline="")as f:
        m=csv.DictWriter(f,fieldnames=list(sample[0]),lineterminator="\n")
        m.writeheader();m.writerows(sample)
    print(sha256(Path(sys.argv[2]).read_bytes()).hexdigest())
