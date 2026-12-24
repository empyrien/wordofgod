"""Separate a one-space difference in Gems from a difference in its letters."""
from pathlib import Path
import sys
from after import inv, h, string, listnums, load, save
from lists import texts
from whole_editions import library


def compare(raw,vols,root,out):
    pi=texts(raw)
    lib={k:w for k,w,z in library(vols)if k in pi}
    books=[]
    checks=[]
    for code in sorted(pi):
        a,b=([inv.normalize(w) for w in text]for text in (pi[code],lib[code]))
        assert "".join(a)=="".join(b)
        if code=="ar1":
            assert a[94:96]==["بنور","الله"] and b[94]=="بنورالله"
            restored=b[:94]+[b[94][:4],b[94][4:]]+b[95:]
            boundary=95
        else:
            restored=b
            boundary=""
        assert a==restored
        books.append(dict(code=code,pi=len(a),library=len(b),difference=boundary,
                      normalized=h(string(a)),joined=h("".join(a)),restored=h(string(restored))))
        for row in load(root/"lists-lookup/cases.csv"):
            if row["code"]!=code:continue
            for arm,key in (("actual","positions"),("rival","reverse")):
                p=listnums(row[key])
                positions=[x-int(bool(boundary) and x>95)for x in p]
                same=sum(x<=len(b) and a[x-1]==b[x-1]for x in p)
                assert same==int(row["agrees" if arm=="actual" else "reverse_agrees"])
                aligned=sum(a[j-1]==b[k-1]for j,k in zip(p,positions))
                assert aligned==len(p)-sum(bool(boundary)and i in (95,96)for i in p)
                checks.append(dict(code=code,path=row["path"],order=arm,n=len(p),
                        same_number=same,after_shift=aligned,locations=string(positions),
                        after_split=sum(a[i-1]==restored[i-1] for i in p)))
    out.mkdir()
    save(out/"volumes.csv",books)
    save(out/"addresses.csv",checks)


if __name__=="__main__":
    compare(*map(Path,sys.argv[1:]))
