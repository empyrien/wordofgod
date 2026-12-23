"""Does قل call back the preceding pair? See say-plan.md. No arguments for tests."""
from collections import Counter,defaultdict
from pathlib import Path
import json,gzip,sys

from hinge import (A,B,HERE,EXAMPLES,COUNT,block,pieces,streams,strip,position,
                   lines,writegz,mask,inclusion,put,encoded,digest)

WORD="قل"
EMPTY="∅"
PRON=set("هو هي نحن انا انتم انت اني انه انهم".split())


def data(name,key):
    return [json.loads(line) for line in gzip.open(HERE/"trial"/name/key)]


def add(r,h,seg):
    a,b=r["at"]
    i=b+3
    assert position(seg,i-1)==r["cut"]
    assert h["pos"]==[a,b]+[k[0] for k in r["where"]]
    assert h["par_end"][1]==seg[i-1].par
    nextword=seg[i].norm if i<len(seg) else EMPTY
    opt=strip(nextword) in PRON and i+1<len(seg) and seg[i+1].norm==WORD
    got=r["got"]
    actual=got[:1]
    x,y=r["A"],r["B"]
    observed=got in ([x,y],[y,x])
    at=i<len(seg) and seg[i].par!=seg[i-1].par
    start=(r["seg"],a)
    room=max(0,r["bound"]-1-i)
    spec={"flag":nextword==WORD,"word":nextword,"pos":position(seg,i)[:3] if i<len(seg) else None,
          "pronoun":opt,"paragraph":at,"distance":room,"X":x,"Y":y,"id":r['id'],
          "pin":r["pin"],"family":r["family"],"panel":r["panel"],"span":[*start,r["bound"]],
          "extra":h["all_pairs"],"unambiguous":h["strict"],
          "slots":len(got),"returns":observed,"M":y==list(B),"A":y==list(A),
          "ym":actual==[list(B)],"ya":actual==[list(A)],
          "y":actual==[y],"x":actual==[x],"reverse":got==[y,x],"direct":got==[x,y],
          "xx":got==[x,x],"yy":got==[y,y],"ma":got==[list(B),list(A)],
          "am":got==[list(A),list(B)]}
    assert (spec["reverse"],spec["direct"])==(r['mirror'],r['repeat'])
    return spec


def intervals(rows):
    keep=[]
    ends={}
    for r in rows:
        s,i,j=r["span"]
        if ends.get((r['pin'],s),-1)<=i:
            keep.append(r)
            ends[r['pin'],s]=j
    return keep


def first(rows):
    group={}
    for r in rows:
        group.setdefault(r['family'],r)
    return list(group.values())


def numbers(rows):
    keys="y x ya ym reverse direct yy xx am ma returns paragraph".split()
    stats={k:sum(q[k] for q in rows) for k in keys}
    stats.update(n=len(rows),zero=sum(q["slots"]==0 for q in rows),
                 one=sum(q["slots"]==1 for q in rows),
                 insufficient=sum(q["distance"]<6 for q in rows),
                 y_other_than_M=sum(q["y"] and not q["M"] for q in rows),
                 y_outside_both=sum(q["y"] and not (q["M"] or q["A"]) for q in rows),
                 wide_reverse=sum(q["reverse"] and q["extra"] for q in rows),
                 wide_y=sum(q["y"] and q["extra"] for q in rows),
                 different_Y=len({tuple(q["Y"]) for q in rows if q["y"]}))
    return stats


def describe(rows,skip):
    eligible=[q for q in rows if q['family'] not in skip]
    prim=first(eligible)
    return {"all":numbers(rows),"change":numbers([r for r in rows if r['paragraph']]),
            "within":numbers([r for r in rows if not r['paragraph']]),
            "family":numbers(first(rows)),"new":numbers(prim),
            "nonoverlap":numbers(intervals(rows)), "primary":[r['id'] for r in prim],
            "M_earlier_A_last":numbers([r for r in rows if r['X']==list(B) and r['A']]),
            "A_earlier_M_last":numbers([r for r in rows if r['X']==list(A) and r['M']]),
            "conditional":numbers([r for r in rows if r['returns']])}


def rotation(book):
    n=len(book)
    hits=[i for i,r in enumerate(book) if r["reverse"]]
    shifts=[]
    for j in range(n):
        counts=Counter(book[(i+j)%n]["word"] for i in hits)
        shifts.append([j,counts[WORD],max(counts.values(),default=0)])
    return dict(table=shifts,n=n,
                ge=[sum(s[k]>=shifts[0][1] for s in shifts) for k in (1,2)],
                eq=[sum(s[k]==shifts[0][1] for s in shifts) for k in (1,2)])


def parallels(a,b):
    by=defaultdict(list)
    def frame(r):
        return r['pin'],tuple(r['X']),tuple(r['Y']),r['paragraph'],r['distance']//10
    for r in b:
        by[frame(r)].append(r)
    for r in a:
        s,i,j=r["span"]
        controls=[o for o in by[frame(r)] if o["span"][0]!=s or o["span"][2]<=i or o["span"][1]>=j]
        yield [r['id'],[o['id'] for o in intervals(controls)]]


def groups(rows,skip):
    map_=defaultdict(list)
    for r in rows:
        map_[r['word']].append(r)
    a=map_[WORD]
    b=[r for r in rows if not r["flag"]]
    c=[r for r in rows if r["pronoun"]]
    by_word={w:numbers(v) for w,v in map_.items() if len(v)>=5}
    pos={}
    for measure in ("reverse","y"):
        if WORD in by_word:
            here=by_word[WORD]
            pos[measure]=dict(
                count_ahead=sum(v[measure]>here[measure] for v in by_word.values()),
                count_equal=sum(v[measure]==here[measure] for v in by_word.values()),
                rate_ahead=sum(v[measure]*here['n']>here[measure]*v['n'] for v in by_word.values()),
                rate_equal=sum(v[measure]*here['n']==here[measure]*v['n'] for v in by_word.values()))
    return {"yes":describe(a,skip),"other":describe(b,skip),"by_word":by_word,"ranks":pos,
            "matched":list(parallels(a,b)),"pronoun":numbers(c),
            "waw":numbers(map_["وقل"]),"fa":numbers(map_["فقل"])}


def passed(stats):
    return (stats["n"]>=6 and stats["y"]>stats["n"]/2 and stats["different_Y"]>1 and
            stats["y"]>max(stats["ym"],stats["ya"],stats["x"]) and stats["wide_y"]==stats["y"])


def run(collection,quran,prayers,out):
    prior=[r for r in data("letterhead","after.jsonl.gz") if r["rule"]=="rolling"]
    cols={r["id"]:r for r in data("hinge","gaps.jsonl.gz")}
    index=defaultdict(list)
    for r in prior:
        index[r['panel'],r['pin'],r['seg']].append(r)
    need={k[:2] for k in index}
    rows=[]
    sizes=Counter()
    for lab,pin,g,paras in streams(collection,quran,prayers):
        sizes[lab]+=1
        if (lab,pin) in need:
            for j,seg in enumerate(pieces(paras),1):
                for r in index.pop((lab,pin,j),[]):
                    assert g==r['family']
                    rows.append(add(r,cols[r["id"]],seg))
    assert not index and len(rows)==len(prior)==len(cols)==5082 and sizes==COUNT
    assert len(set(r["id"] for r in rows))==len(rows)
    rows.sort(key=lambda r:(r['panel'],r['pin'],r['span']))
    book=[r for r in rows if r['pin']=="BB00003"]
    assert len(book)==221 and sum(q["reverse"] for q in book)==5
    skip=mask()|{inclusion.GROUPS[x]["main"] for x in EXAMPLES}
    report={p:groups([r for r in rows if r['panel']==p],skip) for p in COUNT}
    report["book"]=groups(book,skip)
    report["rotation"]=rotation(book)
    b=report["book"]["yes"]["all"]
    report["book_rule"]=b['n']>0 and 2*b['reverse']>=b['n'] and b['y']>max(b['ya'],b['ym'])
    report["follow_y"]=all(passed(report[k]["yes"]["new"]) for k in ("BB","BH"))
    payload=lines(rows)
    report["sha256"]=digest(payload)
    report["source"]=digest(Path(__file__).read_bytes())
    out.mkdir(parents=True,exist_ok=False)
    writegz(out/"cues.jsonl.gz",payload)
    put(out/"comparison.json",encoded(report))
    print(report["book_rule"],report["follow_y"],report["sha256"])


def check():
    a=[dict(word=v,reverse=k%2==1) for k,v in enumerate(("ا",WORD,"ب",WORD))]
    assert rotation(a)==dict(table=[[0,2,2],[1,0,1],[2,2,2],[3,0,1]],n=4,ge=[2,2],eq=[2,2])
    b=[dict(pin='P',span=[1,i,i+100],X=A,Y=B,paragraph=False,distance=6,id=i) for i in [0,99,100,199]]
    assert list(parallels(b[:1],b[1:]))==[[0,[100]]]
    assert intervals(b)==[b[0],b[2]] and len(intervals(b[1:]))==2
    assert not passed(numbers([]))


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        assert len(sys.argv)==5 and __debug__
        run(*map(Path,sys.argv[1:]))
