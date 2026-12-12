"""Frozen source convention. The inventory uses normalized written characters for distinctness."""
from pathlib import Path
import sys
from collections import Counter,defaultdict
sys.dont_write_bytecode = True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"word-steps"))
from inputs import abjad,records,normalize,paragraphs,encode,lang,train,split


def names(folder):
    ans = {}
    for pin,m,b in records(folder,"BB00003"):
        for n,raw in enumerate(paragraphs(b),1):
            t = normalize(raw).split()
            for i in range(len(t)-2):
                if t[i:i+2]==["معرفة","اسم"]:
                    x=t[i+2]
                    assert x not in ans
                    ans[x]=dict(value=abjad(x),paragraph=n)
    assert len(ans)==73 and all(x["value"] for x in ans.values())
    return ans


def shape(length,k):
    return length==14 if k==4 else 8<=length<=12


def learn(folder,ns):
    values={e["value"] for e in ns.values()}
    sizes=defaultdict(Counter)
    bags=defaultdict(dict)
    for pin,_,b in records(folder,"BB"):
        for j,p in enumerate(paragraphs(b),1):
            t=normalize(p).split()
            for k in (3,4):
                stats=sizes[str(k)]
                for i in range(len(t)-k+1):
                    seq=t[i:i+k]
                    flat="".join(seq)
                    if not shape(len(flat),k):
                        continue
                    v=abjad(flat)
                    if not v:
                        continue
                    stats["size"]+=1
                    if v not in values:
                        continue
                    stats["value"]+=1
                    if len(set(flat))!=len(flat):
                        continue
                    stats["distinct"]+=1
                    key="".join(sorted(flat))
                    d=bags[str(k)].setdefault(key,dict(value=v,examples={}))
                    d["examples"].setdefault(" ".join(seq),[pin,j,i+1])
    return dict(names=ns,counts=sizes,bags=bags)


if __name__=="__main__":
    f=Path(sys.argv[1])
    data=learn(f,names(f))
    dest=HERE/"source.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as stream:
            stream.write(encode(data))
    else:
        assert dest.read_bytes()==encode(data)
    print(data["counts"])
    for k in ("3","4"):
        rows=data["bags"][k]
        print(k,len(rows),len(set(x["value"] for x in rows.values())))
        if k=="4":print(list(rows.items())[:7])
    print(len(set(e["value"] for e in data["names"].values())))
