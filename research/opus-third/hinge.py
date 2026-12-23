"""The mirror of giving life and causing death. See hinge-plan.md.
python3 -B hinge.py [COLLECTION QURAN_JSON PRAYERS NEW_FOLDER]
Uses the previously scored address ledger. No text file is generated.
"""
from bisect import bisect_left
from collections import Counter,defaultdict
from pathlib import Path
import json,gzip,sys
from letterhead import (A,B,INTRO,block,pairs,pieces,strip,mask,streams,
                        inclusion,HERE,COUNT,position,writegz,lines,put,encoded,digest)

TURN=("يحيي","ويميت","ثم","يميت","ويحيي")
LABS=["turn","unturned","then","bare"]
VOTES=("mirror","straight","recent","first","fixed")
EXAMPLES={"BB00003","BB00312","BH07713"}


def article(w):
    return w.startswith("ال") and len(w)>2


def nouns(w):
    for i in range(len(w)-2):
        if strip(w[i]) in INTRO and article(w[i+1]) and article(w[i+2]):
            yield i


def places(w):
    """All starts, never renumbered. End is inclusive."""
    for i,t in enumerate(w):
        if t=="ثم":
            yield "then",i,i
        if strip(t)==TURN[0] and i+1<len(w) and w[i+1]==TURN[1]:
            if tuple(w[i+2:i+5])==TURN[2:]:
                yield "turn",i,i+4
            else:
                yield "unturned",i,i+1


def exterior(w,firsts,end):
    p=set(firsts)
    thirds=[j for j in firsts if j+3<len(w) and article(w[j+3])]
    one=[]
    two=[]
    starts=[]
    for i in range(firsts[0],end):
        if i+1>=len(w):
            break
        if i not in p and strip(w[i]) in INTRO and article(w[i+1]):
            one.append(i)
        if i-1 not in p and article(w[i]) and article(w[i+1]):
            two.append(i)
        if strip(w[i])=="شهد" and w[i+1]=="الله":
            starts.append(i)
    return dict(thirds=thirds,other_introductions=one,other_doubles=two,headers=starts)


def split(w,ps,a,b,hi):
    forward=bisect_left(ps,b+3)
    after=[i for i in ps[forward:forward+2] if i+2<hi]
    return [a,b]+after


def evaluate(w,anchors):
    data=[w[i+1:i+3] for i in anchors]
    x,y=data[:2]
    results=data[2:]
    calls=[[y,x],[x,y],[y,y],[x,x],[list(B),list(A)]]
    return dict(zip(VOTES,[results==target for target in calls]))


def column(w,ps,wide,marks,r):
    a,b=r["at"]
    limit=r["bound"]
    orig=split(w,ps,a,b,limit)
    assert limit==a+100 and b+2<limit and a<b
    assert w[a+1:a+3]==r['A'] and w[b+1:b+3]==r['B']
    expected=evaluate(w,orig)
    assert [p[0] for p in r["where"]]==orig[2:]
    assert r["got"]==[w[i+1:i+3] for i in orig[2:]]
    assert expected["mirror"]==r["mirror"] and expected["straight"]==r["repeat"]
    broader=[j for j in wide[bisect_left(wide,a):bisect_left(wide,a)+4] if j+2<limit]
    checks=exterior(w,orig,orig[-1]+2 if len(orig)==4 else min(limit,len(w))-1)
    distinct=broader==orig and not checks["thirds"]
    clean=distinct and not checks["other_introductions"] and not checks["other_doubles"]
    gaps=[]
    for i,j in zip(orig,orig[1:]+[limit]):
        gaps.append([(key,start,end) for key,start,end in marks if i+2<start and end<j])
    return dict(id=r["id"],pos=orig,wide=broader,all_pairs=distinct,
                strict=clean,gaps=gaps,checks=checks,**expected)


def doors(w,ps,lookup,marks):
    """Independently find entries by looking only backwards from a marker.
    A word of the marker cannot itself introduce a qualifying pair.
    """
    for key,i,j in marks:
        k=bisect_left(ps,i)
        if k<2:
            continue
        a,b=ps[k-2:k]
        if b+2>=i or a+100<=j or w[a+1:a+3]==w[b+1:b+3]:
            continue
        yield lookup[a,b],key,i,j


def audit(seg,raw,opportunities):
    w=block(seg)
    ps=list(pairs(w))
    marks=list(places(w))
    candidates=[(a,b) for a,b in zip(ps,ps[1:]) if b+2<a+100 and w[a+1:a+3]!=w[b+1:b+3]]
    index={tuple(r["at"]):r["id"] for r in raw}
    assert sorted(index)==candidates and len(index)==len(raw)
    opportunities.update(m[0] for m in marks)
    if not raw:
        return []
    fwd=list(doors(w,ps,index,marks))
    wide=list(nouns(w))
    data=[]
    back=[]
    for r in raw:
        c=column(w,ps,wide,marks,r)
        back.extend((c["id"],*m) for m in c["gaps"][1])
        positions={j for g in c["gaps"] for _,i,u in g for j in (i,u)}
        positions.update(c["pos"])
        positions.update(c["wide"])
        c["where"]=[position(seg,j) for j in sorted(positions)]
        c["wider"]=[w[j+1:j+3] for j in c["wide"]]
        c["starts"]=[w[i] for i in c["pos"]]
        c["par_end"]=[seg[j+2].par for j in c["pos"]]
        data.append(c)
    assert sorted(back)==sorted(fwd)
    return data


def categories(row,c):
    yield "bare",row["cut"][0]
    seen=set()
    for kind,i,j in c["gaps"][1]:
        if kind not in seen:
            seen.add(kind)
            yield kind,j


def intervals(records):
    keep=[]
    limit={}
    for r in sorted(records,key=lambda x:(x["pin"],x["seg"],x["where"][1][0])):
        key=r["pin"],r["seg"]
        if limit.get(key,-1)<r['at'][0]:
            keep.append(r['id'])
            limit[key]=r["where"][1][0]+2
    return keep


def digest_rows(rows):
    res=Counter()
    for r,c,left in rows:
        res["n"]+=1
        res["enough"]+=len(c["pos"])==4
        res["one"]+=len(c["pos"])>=3
        res["unfiltered"]+=c["all_pairs"]
        res["hard"]+=c["strict"]
        res["mirror_ok"]+=c["mirror"] and c["all_pairs"]
        res["mirror_hard"]+=c["mirror"] and c["strict"]
        res["central"]+=any(key=="turn" for key,i,j in c["gaps"][1])
        for key in VOTES:
            res[key]+=c[key]
    res['ordered']=len({(tuple(r['A']),tuple(r['B'])) for r,c,left in rows})
    res['works']=len({r['family'] for r,c,left in rows})
    res['n']=len(rows)
    return dict(res)


def first(rows):
    taken=set()
    for r,c,left in rows:
        if r['family'] not in taken:
            taken.add(r['family'])
            yield r,c,left


def matched(tests,control):
    # Earliest comparison in same work, same X and Y and same ten-word band.
    # An overlapping opportunity and a second marker in the identical gap are excluded.
    hits=[]
    for r,c,left in first(tests):
        if not c["gaps"][1]:
            continue
        picks=[]
        for u,v,t in control:
            if not (r["pin"]==u["pin"] and r["A"]==u["A"] and r["B"]==u["B"] and left//10==t//10):
                continue
            if r['seg']==u['seg'] and max(r["at"][0],u["at"][0])<min(r["bound"],u["bound"]):
                continue
            if any(h[0]=="turn" for h in v["gaps"][1]):
                continue
            picks.append([u["id"],int(v["mirror"])])
        hits.append([r["id"],int(c["mirror"]),picks[0] if picks else None])
    return hits

def finish(records,cols,tally):
    banned=mask()|{inclusion.GROUPS[x]["main"] for x in EXAMPLES}
    groups=defaultdict(list)
    returns=[]
    for r in records:
        c=cols[r["id"]]
        if r["pin"]=="BB00003" and (r['mirror'] or r['repeat']):
            returns.append(r)
        for k,end in categories(r,c):
            left=r["bound"]-1-end
            groups[r['panel'],k].append((r,c,left))
    out=dict(tally=tally)
    for k,col in (("mirror","mirror"),("straight","repeat")):
        relevant=[r for r in returns if r[col]]
        non=intervals(relevant)
        cases=[(r,cols[r["id"]],-1) for r in relevant]
        other=[v for v in cases if v[0]["id"]!=444]
        out[k]=dict(raw=digest_rows(cases),ids=[r["id"] for r in relevant],
                    separated=non,stretches=digest_rows([v for v in cases if v[0]['id'] in non]),
                    without_origin=digest_rows(other))
    keepgroup=out["mirror"]["without_origin"].get('central',0)>=3 and out["straight"]["raw"].get("central",0)<=2
    out["diagnosis"]=keepgroup
    by_author={}
    for panel in COUNT:
        tables={}
        for k in LABS:
            raw=groups[panel,k]
            sel=[(r,c,left) for r,c,left in raw if r["family"] not in banned]
            fresh=list(first(sel))
            stats=digest_rows(fresh)
            success=(stats.get("mirror",0)>=6 and stats["mirror"]*2>stats["n"] and
                     stats["mirror_ok"]==stats["mirror"] and
                     all(stats[z]<stats["mirror"] for z in VOTES[1:]) and stats['ordered']>=2)
            tables[k]=dict(raw=digest_rows(raw),family=digest_rows(list(first(raw))),
                           new=digest_rows(sel),primary=stats,
                           ids=[r["id"] for r,c,left in fresh],exceeds=success)
            if k!='turn':
                tables[k]['paired']=matched(groups[panel,"turn"],raw)
        by_author[panel]=tables
    out["panels"]=by_author
    out["meets"]=keepgroup and all(by_author[q]["turn"]["exceeds"] for q in ("BB","BH"))
    return out


def main(collection,quran,prayers,out):
    src=HERE/"trial"/"letterhead"/"after.jsonl.gz"
    records=[r for r in (json.loads(line) for line in gzip.open(src)) if r['rule']=='rolling']
    old=defaultdict(list)
    for r in records:
        old[r["panel"],r["pin"],r["seg"]].append(r)
    tally=defaultdict(Counter)
    counts=Counter()
    cols={}
    for lab,pin,g,paras in streams(collection,quran,prayers):
        counts[lab]+=1
        c=tally[lab]
        for j,seg in enumerate(pieces(paras),1):
            rows=old.pop((lab,pin,j),[])
            for rec in rows:
                assert g==rec['family']
            for col in audit(seg,rows,c):
                assert col["id"] not in cols
                cols[col["id"]]=col
    assert counts==COUNT and not old and len(cols)==len(records)
    report=finish(records,cols,tally)
    data=lines([cols[k] for k in sorted(cols)])
    report.update(rows=len(cols),parent=digest(gzip.decompress(src.read_bytes())),
                  sha256=digest(data),script=digest(Path(__file__).read_bytes()))
    out.mkdir(parents=True,exist_ok=False)
    writegz(out/"gaps.jsonl.gz",data)
    put(out/"readings.json",encoded(report))
    print(report["diagnosis"],report["meets"],report["rows"],report["sha256"])


def check():
    x,y="هو "+" ".join(A),"هو "+" ".join(B)
    q=" ".join(TURN)
    for t in (q,"و"+q,"ف"+q):
        w=" ".join((x,y,t,y,x)).split()
        ps=list(pairs(w))
        assert ps==[0,3,11,14]
        assert list(doors(w,ps,{(0,3):0},places(w)))==[(0,"turn",6,10),(0,"then",8,8)]
        assert evaluate(w,ps)["mirror"]
        assert not exterior(w,ps,16)["other_doubles"]
    missing=(x+" "+y+" "+q).split()
    assert not evaluate(missing,[0,3])["mirror"]
    assert list(places(TURN[:2]))==[("unturned",0,1)]
    assert list(places("يحيي ويميت ثم ثم يميت ويحيي".split()))==[("unturned",0,1),("then",2,2),("then",3,3)]
    for g in (89,90):
        w=(x+" "+y+" ثم"*g+" "+q).split()
        d=list(doors(w,list(pairs(w)),{(0,3):0},places(w)))
        assert sum(a[1]=="turn" for a in d)==int(g==89)
    h=" ".join((x,y,"هو المهيمن السبوح",q,y,x)).split()
    assert len(list(pairs(h)))==4 and len(list(nouns(h)))==5
    h=" ".join((x,y,"الحكيم",q,y,x)).split()
    assert exterior(h,list(nouns(h)),len(h)-1)["thirds"]==[3]


if __name__=='__main__':
    check()
    if len(sys.argv)>1:
        assert len(sys.argv)==5 and __debug__
        main(*map(Path,sys.argv[1:]))
