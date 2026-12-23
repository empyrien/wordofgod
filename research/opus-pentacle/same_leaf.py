"""Trace the demonstrative and audit every possible duplicate. See same-leaf-plan.md.

python3 -B same_leaf.py NEW_DIRECTORY
"""
from collections import Counter
from pathlib import Path
import csv,json,sys
from itertools import combinations
from stem_crossing import print_data,vote
import ink_manuscript as ms
from star_ink import normalize,parse,sha
from pen_review import save,places

PEN="القلم"
AYN="العلم"


def clean(tokens):
    x=[]
    for w in tokens:
        if w=="قل":
            break
        x.append(""if "#"in w else w)
    return x+[""]*(3-len(x))


def triples():
    for s,t in print_data(lambda short,long,n:long):
        yield "print",int(s=="certain"),[[clean(row) for row in col]for col in t]
    with Path("ink-check/detail.csv").open(encoding="utf8")as f:
        items=list(csv.DictReader(f))
    for k,keys in enumerate([["word","next1","next2"],["clear","sure1","sure2"]]):
        yield "ink",k,[[[z[a] for a in keys]for z in items if int(z["column"])==j]
                       for j in range(1,5)]


def repeated():
    pairs=[];table=[];stats=[]
    for label,firm,cols in triples():
        assert len(cols)==4 and all(len(c)==96 for c in cols)
        # A three-word call requires the same triple within three individual replies.
        # A cross-page triple uses the same sorted column convention as the earlier count.
        slots=[]
        for i,section in enumerate(zip(*cols),1):
            w=vote([" ".join(rr)for rr in section if all(rr)],3)
            calls=[vote(list(t),3)for t in zip(*section)]
            slots.append((w,calls[0]))
            table.append(dict(source=label,clear=firm,item=i,head=calls[0],middle=calls[1],
                              final=calls[2],triple=w,
                              **{"col"+str(k):" ".join(x or "_" for x in val)
                                 for k,val in enumerate(section,1)}))
        for j,unit in enumerate(["triple","head"]):
            seen=sum(bool(r[j])for r in slots)
            count=0
            for (a,t),(b,u) in combinations(enumerate(slots,1),2):
                if t[j] and t[j]==u[j]:
                    pairs.append(dict(source=label,clear=firm,unit=unit,first=a,second=b,value=t[j]))
                    count+=1
            stats.append(dict(source=label,clear=firm,unit=unit,resolved=seen,unresolved=96-seen,
                              possible_pairs=seen*(seen-1)//2,equal_pairs=count))
    return table,pairs,stats


def witnesses():
    for name,pin,leaf in [("pen",5,371),("ink",514,514)]:
        d=Path(name+"-readings")
        data=json.loads((d/"sheet.json").read_text())["batches"]
        for g,items in data.items():
            receipt=json.loads((d/(g+".json")).read_text())
            for k,a in items.items():
                tg=g+"-"+k
                f=d/(tg+".tsv")
                assert sha(f.read_bytes())==receipt[k]["response"]
                for z in parse(f):
                    if a["items"][z["id"]]["pin"]==pin:
                        yield ("print"if name=="pen"else "ink"),tg,leaf,z


def transition():
    out=[]
    for lab,tg,leaf,z in witnesses():
        rows=z["text"].split("/")
        if leaf==514:
            body,_=ms.lines(leaf,z["text"])
        else:
            body=[w for j,s in enumerate(rows,1)for w in ms.tokens(s,leaf,j)]
        text=[w.text for w in body]
        last=places(text,"من ذلك القرب".split())
        assert len(last)==1
        u=last[0]+3
        a=places(text,"تحرك ذلك".split())
        assert len(a)==1
        t=a[0]+2
        after=text[u:]
        first="علم التباعد والتقارب".split()
        second="علم التقارب والتباعد".split()
        out.append(dict(source=lab,page=leaf,reader=tg,line=body[t].line,word=body[t].text,
                        written=body[t].raw,clear=body[t].clear,nearby=" ".join(text[t-3:t+3]),
                        forward=len(places(after,first)),reverse=len(places(after,second)),
                        alqalam=after.count(PEN),alayn=after.count(AYN),
                        alt_pen=int(PEN in normalize(z["alternatives"]).split()),
                        alt_ayn=int(AYN in normalize(z["alternatives"]).split())))
    assert Counter(x["source"]for x in out)=={"print":4,"ink":4}
    return out


def run(dest):
    dest.mkdir()
    rows,pairs,stats=repeated()
    after=transition()
    for name,items in [("words",rows),("repetitions",pairs),("checks",stats),("transition",after)]:
        save(dest,name,items)
    for row in stats:print(*row.values())
    for x in rows:
        if x["head"]in (PEN,AYN):print(*list(x.values())[:7])
    for x in after:print(*x.values())


if __name__=="__main__":
    run(Path(sys.argv[1]))
