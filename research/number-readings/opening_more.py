"""Extend every observed opening by up to twelve words without reselecting."""
from positions import (HERE,Path,lex,corpus,load,names,positions,save)
from reverse import string,listnums
import sys


def main(raw,dst):
    z=[r for r in load(HERE/"opening/choices.csv")if r["order"]=="0"]
    marked={(r["method"],r["slot"])for r in load(HERE/"opening/tails.csv")if r["inspect"]=="1"}
    assert len(z)==31 and len(marked)==8
    _,values=lex(raw)
    pins={r[x]for r in z for x in ("source","destination")}
    books={b.pin:b for b in corpus(raw,values,pins.__contains__)}
    out=[]
    for r in z:
        m=r["method"]
        t=books[r["destination"]]
        a=names(raw)if r["source"]=="names"else books[r["source"]].v
        numbers=list(zip(a[::2],a[1::2]))if m=="choice"else a
        path,units=zip(*positions(m,numbers,t,36))
        p=tuple(i+1 for i in path)
        assert p[:24]==listnums(r["positions"]) and units[:24]==listnums(r["consumed"])
        out.append(dict(method=m,slot=r["slot"],source=r["source"],destination=t.pin,
             review=int((m,r["slot"])in marked),extra=len(p)-24,positions=string(p[24:]),consumed=string(units[24:])))
    save(dst,out)
    print("Extra words",sum(r["extra"]for r in out),"selected",sum(r["extra"]for r in out if r["review"]))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
