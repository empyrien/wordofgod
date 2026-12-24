"""Track familiar phrases among the new links. No language model or English."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
from after import (HERE, h, load, save, savezip, readzip, P, string, listnums, inv, FOCUS,
                   targets, LIMITS, phrase)


def main(root,volume,out):
    out.mkdir()
    w=targets(root,volume)["lib"]
    with (root/"forms-index.tsv").open(encoding="utf8") as f:
        lex={s:int(i) for i,v,s in (line.rstrip().split("\t") for line in f)}
    tok=[lex.setdefault(inv.normalize(x),-1-j)for j,x in enumerate(w)]
    # Unseen spellings share their newly assigned negative number but cannot
    # falsely match a positive inventory token ID.
    paths={x["id"]:x for x in readzip(HERE/"after/paths12.csv.gz")}
    items=[x for x in readzip(HERE/"after-cards/assignment12.csv.gz")if x["edition"]=="lib"]
    patterns=set()
    examples=[]
    for r in items:
        p=listnums(r["positions"])
        assert len(p)==12
        for i,name in [(4,"pair"),(5,"last"),(6,"added")]:
            q=p[i:];t=tuple(tok[j-1]for j in q)
            for n in range(1,len(t)+1):patterns.add(t[:n])
            examples.append((r["path"],r["arm"],name,q,t))
    counts=Counter();first={}
    checks=Counter();inside={}
    trie={}
    for t in patterns:
        node=trie
        for x in t:node=node.setdefault(x,{})
    def collect(g,site,k,other):
        a,seen=(counts,first)if other else(checks,inside)
        for i,v in enumerate(g):
            node=trie.get(v)
            if node is None:continue
            j=i+1
            while node is not None:
                t=tuple(g[i:j])
                a[t]+=1
                seen.setdefault(t,(site,k,i+1))
                if not node or j==len(g):break
                node=node.get(g[j])
                j+=1
    with (root/"records.tsv").open(encoding="utf8")as f:
        for line in f:
            if not line.startswith(("BB","BH")):continue
            data=line.split()
            if data[1]==FOCUS: continue
            m=int(data[4])
            start=0
            g=list(map(int,data[6+m:]))
            for k,b in enumerate(map(int,data[5:5+m]),1):
                collect(g[start:b],data[0],k,True);start=b
    collect(tok,FOCUS,16,False)
    rows=[]
    for num,arm,name,p,t in examples:
        def trace(ct,seen):
            a=max((i for i in range(1,len(t)+1)if ct[t[:i]]),default=0)
            q=t[:a]
            return a,ct[q],*seen.get(q,("","",""))
        n,occ,site,para,word=trace(counts,first)
        m,times,_,_,pos=trace(checks,inside)
        rows.append(dict(arm=arm,path=num,part=name,
                         last=int(paths[num]["last"])if arm in ("actual","rival","mix")else "",
                         length=len(t),positions=string(p),longest=n,attestations=occ,
                         witness=site,paragraph=para,word=word,neighbors=sum(y==x+1 for x,y in zip(p[:n],p[1:n])),
                         target_longest=m,target_count=times,target_first_word=pos,
                         target_neighbors=sum(y==x+1 for x,y in zip(p[:m],p[1:m]))))
    stats=[]
    for arm in ("actual","rival","mix","plain","shuffle","neighbor"):
        for cut in (LIMITS if arm in ("actual","rival","mix") else ("",)):
            for name in ("pair","last","added"):
                g=[x for x in rows if x["arm"]==arm and x["part"]==name and (not cut or x["last"]<=cut)]
                length=g[0]["length"]
                for scope,field in [("other","longest"),("target","target_longest")]:
                    stats.append(dict(arm=arm,cut=cut,part=name,scope=scope,paths=len(g),
                                      **{f"at_least_{i}":sum(x[field]>=i for x in g)if i<=length else ""for i in range(1,9)}))
    savezip(out/"all.csv.gz",rows)
    save(out/"summary.csv",stats)
    save(out/"longer.csv",[t for t in rows if t["arm"]in ("actual","rival","mix")and
                           (t["longest"]>=3 or t["target_longest"]==t["length"])],list(rows[0]))
    print("Unique patterns",len(patterns))
    for r in stats:
        if r["scope"]=="other" and r["cut"]==5779: print(r["arm"],r["part"],[r[f"at_least_{i}"]for i in range(1,9)])
    own=[g for g in rows if g["part"]=="added"and g["arm"]=="neighbor"and g["path"]=="97"]
    assert len(own)==1 and own[0]["target_longest"]==6 and own[0]["target_first_word"]==98


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
