"""Ask a separate reader about the complete list that suggested this test."""
from pathlib import Path
import sys
from after import h, save, readzip, string, listnums, phrase, shuffled
from lists import texts
from land_finish import ASK


def make(raw,lookup,out,private):
    data=texts(raw)
    rows=[]
    for r in readzip(lookup/"sites.csv.gz"):
        if r["status"]!="known":continue
        for order,k in (("actual","positions"),("rival","reverse")):
            p=listnums(r[k])
            for m in (0,6):
                extra=listnums(r["follow"])[:m]
                assert len(extra)==m
                rows.append(dict(code=r["code"],method=r["method"],site=r["site"],
                            order=order,more=m,positions=string(p+extra)))
    for c in sorted(data):
        for m in (0,6):
            n=9+m
            s=1+int(h("lists-ordinary/"+c+"/"+str(m))[:10],16)%(len(data[c])-n+1)
            p=tuple(range(s,s+n))
            for k,t in (("plain",p),("shuffle",shuffled(p,"lists-pair/"+c+"/"+str(m)))):
                rows.append(dict(code=c,method="-",site=0,order=k,more=m,positions=string(t)))
    out.mkdir()
    private.mkdir(mode=0o700)
    (out/"instructions.txt").write_text(ASK)
    key=[];meta=[]
    for m,reader in ((0,"dawn"),(6,"noon")):
        message=ASK
        group=sorted([r for r in rows if r["more"]==m],key=lambda r:h("lists-check/"+r["code"]+"/"+r["positions"]))
        for i,r in enumerate(group,1):
            z=phrase(data[r["code"]],listnums(r["positions"]))
            message+=f"\n{i}. {z}\n"
            key.append(dict(reader=reader,item=i,**r,digest=h(z)))
        (private/(reader+".txt")).write_text(message)
        meta.append(dict(reader=reader,items=len(group),digest=h(message)))
    save(out/"key.csv",key)
    save(out/"packets.csv",meta)


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
