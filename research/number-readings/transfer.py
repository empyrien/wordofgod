"""Aggregate across the whole search and reproduce every retained top score."""
import sys,gzip,shutil
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import accumulate
from fractions import Fraction

from positions import load,save,HERE,lex,corpus,train,edges,score,h
from whole import variants,direct
from reverse import string


def order(r):
    return -int(r["score"]),r["target"],r["source"],int(r["start"])


def location(r,anchor=False):
    return r["target"],r["source"],int(r["start"])


def aggregate(work,dst,variant=False):
    table=load(work/"extent.csv")
    indexed={r["target"]:r for r in table}
    count,bb,bh=(map(int,(work/"expected.tsv").read_text().split()) if variant else (416,22192230,40485272))
    assert len(indexed)==len(table)==count
    assert [sum(int(t[k])for t in table)for k in ("bb","bh")]==[bb,bh]
    trial=defaultdict(list)
    for row in load(work/"by-target.csv"):
        t=row["target"]
        a=indexed[t]
        assert 0<int(row["total"])<=int(a["words"]) and int(row["tied"])>=1
        if row["trial"]=="real":
            group=row["source"][:2].lower()
            assert all(row[k]==a[group+"_"+k]for k in ("source","start","score","tied"))
            assert max(int(a[x+"_score"])for x in ("bb","bh")if a[x+"_score"])==int(row["score"])
        trial[row["trial"],int(row["order"])].append(row)
    assert len(trial)==399
    leaders=[]
    best={}
    for name,index,p in variants():
        z=sorted(trial[name,index],key=order)
        assert {r["target"]for r in z}==set(indexed)and len(z)==count
        for i,r in enumerate(z[:8],1):
            leaders.append(dict(rank=i,**r))
        best[name,index]=int(z[0]["score"])
    observed=best["real",0]
    tops=[r for r in leaders if r["rank"]==1]
    ranks=[]
    for kind in ("singles","pairs"):
        out=[a for a in tops if a["trial"]==kind]
        high=sum(int(r["score"])>=observed for r in out)
        ranks.append(dict(kind=kind,maximum=observed,control_max=max(int(r["score"])for r in out),
            at_least=high,tied=sum(int(r["score"])==observed for r in out),total=len(out),
            rank=high+1,denominator=len(out)+1))
    controls=load(HERE/"whole/sensitivity.csv")
    sensitivity=[]
    plants=load(work/"planted.csv")
    actual=sorted(trial["real",0],key=order)
    assert len(plants)==count and {r["target"]for r in plants}==set(indexed)
    for t in plants:
        k=t["target"]
        q=controls[int(h("transfer-insert-v1/"+k),16)%len(controls)]
        assert (t["control"],t["control_start"],t["control_score"])==(q["record"],q["first"],q["score"])
        outside=next(r for r in actual if r["target"]!=k)
        local=dict(target=k,source=t["local_winner"],start=t["local_start"],score=t["local_score"])
        win=min((outside,local),key=order)
        ok=location(win)==location(t)
        if ok:assert int(t["same_steps"])==1
        sensitivity.append(dict(**t,rival=outside["target"],rival_score=outside["score"],winner=win["target"],
                    source_win=win["source"],start_win=win["start"],strict=int(ok),
                    unique=int(ok and t["tied"]=="1"and int(t["local_score"])>int(outside["score"])),
                    same_path=int(k==win["target"]and t["same_steps"]=="1")))
    print("Search comparison",ranks,flush=True)
    print("Intact controls clearing best",sum(int(q["score"])>observed for q in controls),len(controls))
    print("Planted",Counter((x["strict"],x["unique"],x["same_path"]) for x in sensitivity),flush=True)
    dst.mkdir()
    with gzip.GzipFile(str(dst/"by-target.csv.gz"),"wb",compresslevel=9,mtime=0)as out:
        out.write((work/"by-target.csv").read_bytes())
    shutil.copyfile(work/"extent.csv",dst/"extent.csv")
    save(dst/"sensitivity.csv",sensitivity)
    save(dst/"searches.csv",leaders)
    save(dst/"ranks.csv",ranks)


def check(root,dst,changed=None):
    leaders=load(dst/"searches.csv")
    select=load(dst/"sensitivity.csv")
    indexed={z["target"]:z for z in load(dst/"extent.csv")}
    ids={r[k]for r in leaders+select for k in ("target","source")}
    ids|={t["local_winner"]for t in select}|{t["control"]for t in select}
    codes,values=lex(root)
    db={b.pin:b for b in corpus(root,values,ids.__contains__)}
    assert len(db)==len(ids)
    if changed:
        for k,v in changed.items():
            if k in db:db[k].v=v
    perm={(k,str(i)):p for k,i,p in variants()}
    needed=set()
    examples=[]
    for r in leaders:
        b=db[r["source"]];d=db[r["target"]]
        assert d.pin==d.fam and d.fam!=b.fam
        start=int(r["start"])-1
        p=perm[r["trial"],r["order"]]
        v=[b.v[start+j]for j in p]
        a=direct(v,len(d.words))
        assert len(a)==38 and a[-1]==int(r["total"])and sum(v)==int(r["total"])
        ws=tuple(d.words[i-1]for i in a)
        needed.update(edges(ws))
        examples.append((r,v,a,ws))
    artificial=[]
    for t in select:
        b=db[t["source"]];d=db[t["target"]]
        assert len(d.words)==int(indexed[d.pin]["words"]) and b.fam!=d.fam
        first=int(t["start"])-1
        ex_first=int(t["control_start"])-1
        inserted=db[t["control"]].words[ex_first:ex_first+38]
        assert len(inserted)==38 and db[t["control"]].split==0
        positions=direct(b.v[first:first+38],len(d.words))
        assert len(positions)==38
        changed=dict(zip(positions,inserted))
        win=db[t["local_winner"]]
        i=int(t["local_start"])-1
        p=direct(win.v[i:i+38],len(d.words))
        assert len(p)==38 and int(p==positions)==int(t["same_steps"]) and win.fam!=d.fam
        result=[changed.get(j,d.words[j-1]) for j in p]
        needed.update(edges(inserted));needed.update(edges(result))
        artificial.append((t,inserted,result))
    link=lru_cache(None)(train(root,codes,values,needed))
    for t,ws,res in artificial:
        assert score(ws,link)==int(t["control_score"])
        assert score(res,link)==int(t["local_score"])
    fixed=[]
    for r,v,a,ws in examples:
        assert score(ws,link)==int(r["score"]),(r,score(ws,link))
        if (r["trial"],r["order"]) not in (("real","0"),("singles","1")):continue
        s=db[r["source"]];d=db[r["target"]]
        start=int(r["start"])-1
        more=s.v[start+38:start+57]
        tail=[x+a[-1]for x in direct(more,len(d.words)-a[-1])]
        size=len(tail)
        why=("complete" if size==19 else "source_end"if size==len(more)
             else "unknown"if more[size]<1 else "outside")
        plain=1+int(h("transfer-plain-v1/"+d.pin),16)%(len(d.words)-37)
        fixed.append(dict(**r,language=d.lang,source_family=s.fam,
            first=score(ws[:19],link),last=score(ws[19:],link),directions=string(v),positions=string(a),
            extra=len(tail),stop=why,following=string(tail),plain=plain))
    assert len(fixed)==16
    save(dst/"fixed.csv",fixed)
    print("Independent check",len(leaders),"leaders",len(select),"insertions",len(needed),"ordered joins")


if __name__=="__main__":
    src,work,dst=map(Path,sys.argv[1:])
    aggregate(work,dst)
    check(src,dst)
