"""Reconstruct the F.20 neighbors blind to title and content selection.
Use double_nine.py first. See f20-plan.md and f20-method.md.
"""
from collections import Counter, defaultdict
from itertools import groupby
from bisect import bisect_right
from pathlib import Path
import sys, csv, re

from double_nine import marks, flatten, split, path, sequence, EXACT
from five_numbers import SPELLINGS, TAGS, write, digest
from ending import inclusion, normalize, attach

HITS=set("BB00592 BB00323 BB00397 BB00401 BB00405 BB00406 BB00429".split())
MOTIVE=HITS|set("BB00126 BB00312 BB00483 BB00490 BB00500 BB00530 BB00003 BB00004".split())
OBJECTS="ملك خزائن بدع حكم مقادير مفاتيح".split()
SKY="السموات والارض وما بينهما".split()
DIRECTIONS="ايدينا خلفنا رؤسنا ايماننا شمائلنا ارجلنا".split()
FREF=re.compile(r"CMB_F(\d+)(?:\.([^- .,;<>]+)(?:-([^ .,;<>]+))?)?")
PAGE=re.compile(r"(\d+)([rv])(\d*)$")
TYPES="A B AB".split()


def ordinal(page, end):
    p=PAGE.fullmatch(page)
    if not p:
        return -1
    n,s,j=p.groups()
    return 200*int(n)+100*int(s=="v")+(int(j) if j else (99 if end else 0))


def refs(catalog):
    for k,v in sorted(catalog.items()):
        if k[:2] not in ("BB","BH"):
            continue
        src=re.sub("<[^>]*>","",v.get("Manuscripts") or "")
        for m in FREF.finditer(src):
            codex,a,b=m.groups()
            i=ordinal(a or "",False)
            j=ordinal(b or a or "",True)
            yield k,int(codex),m[0],i,j


def classified(catalog):
    seen=defaultdict(set)
    spans=[]
    for k,c,name,a,b in refs(catalog):
        seen[k].add(c)
        if c==20:
            spans.append((k,name,a,b))
    held={inclusion.GROUPS[k]["main"] for k in MOTIVE}
    block=[(a,b) for k,name,a,b in spans if k in MOTIVE and 0<=a<=b]
    checks={}
    for k,name,a,b in spans:
        if k not in inclusion.GROUPS:
            why="unavailable"
        elif k in MOTIVE:
            why="seen"
        elif inclusion.GROUPS[k]["main"] in held:
            why="family"
        elif a<0 or b<a:
            why="uncertain"
        elif any(a<=y and b>=x for x,y in block):
            why="overlap"
        else:
            why="test"
        if k not in checks or checks[k]=="test":
            checks[k]=why
    return seen,spans,checks


def runs(letters, points):
    for a,b in split(points):
        for k,n,i,j in sequence(letters[a:b]):
            if k=="AB":
                yield k,n,points[a+i],points[a+j-1]
    for k in ("A","B"):
        p=[p for p,c in zip(points,letters) if c==k]
        for i,j in split(p,3):
            yield k,j-i,p[i],p[j-1]


def occurrences(tokens,what):
    return [j for j,t in enumerate(tokens) if t==what[0] and tokens[j:j+len(what)]==what]


def ordered(v,reference,interval):
    """All six in order at the specified steps. Can skip intervening non-target words."""
    q=defaultdict(list)
    for i,x in enumerate(v):
        if x in reference:
            q[x].append(i)
    best=[]
    for i in q[reference[0]]:
        s=[i]
        for z in reference[1:]:
            j=bisect_right(q[z],s[-1])
            if j>=len(q[z]) or q[z][j]>s[-1]+interval:
                break
            s.append(q[z][j])
        if len(s)>len(best):
            best=s
    return best


def compare_objects(ws,starts):
    ans = [ws[j+1] if j+1<len(ws) else "" for j in starts]
    found = []
    for i in range(len(starts)):
        if ans[i] not in OBJECTS and len(ans)<6:
            continue
        r=starts[i:i+6]
        u=ans[i:i+6]
        if len(r)==6:
            score = sum(a==b for a,b in zip(u,OBJECTS))
            if score>=3:
                found.append(("six",i,i+6,score))
        if ans[i] in OBJECTS:
            p=OBJECTS.index(ans[i])
            j=1
            while j<len(u) and j+p<6 and u[j]==OBJECTS[j+p]:
                j+=1
            if j>=2:
                found.append(("part"+str(p+1),i,i+j,j))
    return found


def score(ws,p,paragraphs):
    s=marks(ws)
    seq=sorted((p,x) for x in "ABX" for p in s[x])
    letters="".join(x for _,x in seq)
    points=[a for a,x in seq]
    counts=Counter()
    for char in "ABXHE":
        counts["total-"+char]=len(s[char])
    counts["mentions"]=len(seq)
    counts["sky"]=len(occurrences(ws,SKY))
    dirs=ordered(ws,DIRECTIONS,5)
    counts["directions"]=len(dirs)
    events=[]
    for char,n,i,j in runs(letters,points):
        events.append([char,n,i,j])
    for name,i,j,n in compare_objects(ws,s["A"]):
        a=s["A"][i]
        b=s["A"][j-1]+1
        events.append([name,n,a,b])
    for a in occurrences(ws,SKY):
        events.append(["sky",1,a,a+len(SKY)-1])
    if dirs:
        events.append(["directions",len(dirs),dirs[0],dirs[-1]])
    # Segment independently. A long paragraph may include several units.
    # Count complete paragraphs whose first word is A. Echoes in them are not starts.
    para=defaultdict(list)
    for j,c in seq:
        n,t,_=p(j)
        para[n].append((c,t))
    by=[]
    for n,_ in paragraphs:
        keys=para[n]
        v="".join(c for c,t in keys)
        by.append((n,int(bool(keys) and keys[0]==("A",1)),v))
    j=0
    for same,z in groupby(by,key=lambda v:v[1]):
        parts=list(z)
        if same:
            assert parts[0][0]==j+1
            events.append(["paragraph",len(parts),None,None,parts[0][0],parts[-1][0],
                           "".join(t[2] for t in parts)])
        j+=len(parts)
    return counts,events,by


def events_table(items,at):
    for event in items:
        name,n,a,b=event[:4]
        if a is not None:
            p,i,q=at(a)
            r,j,l=at(b)
            yield [name,n,a+1,b+1,p,i,q,r,j,l,""]
        else:
            p,r,marks0=event[4:]
            yield [name,n,"","",p,1,1,r,"","",marks0]


def prior(directory):
    def read(x):
        with (directory/("double-nine-"+x+".csv")).open(encoding="utf8") as f:
            yield from csv.DictReader(f)
    assert digest(directory/"double-nine-local.csv")==next(read("check"))["sha256"]
    loc=defaultdict(set)
    for item in read("positions"):
        if item["panel"]=="BB" and item["kind"]=="near":
            loc[item["pin"],item["spelling"]].add((int(item["p1"]),int(item["p2"])))
    for spelling in SPELLINGS:
        loc["BB00592",spelling].add((6,7))
    for key,ranges in sorted(loc.items()):
        areas=[]
        for a,b in sorted(ranges):
            if not areas or a>areas[-1][1]:
                areas.append([a,b])
            else:
                areas[-1][1]=max(b,areas[-1][1])
        yield key,areas

def run(base, out):
    out.mkdir(exist_ok=False)
    cat=inclusion.inv.catalog(base/"collection")
    catalog,spans,checks=classified(cat)
    write(out/"f20-citations.csv","pin book reference start end".split(),refs(cat))
    windows=dict(prior(base/"double-nine"))
    data={}
    local=[]
    allrows=[]
    total=Counter()
    denoms=defaultdict(set)
    lengths=defaultdict(set)
    keys=defaultdict(set)
    positions=defaultdict(set)
    for k,fam,source in inclusion.readings(base/"collection"):
        months=sorted(catalog[k])
        in20=k in checks
        group=checks.get(k,"other")
        books=["all","F20" if in20 else "outside"]+(["eligible"] if group=="test" else [])
        books+=["F"+str(v) for v in months if v!=20]
        for c in books:
            denoms[k[:2],c].add(fam)
            total[k[:2],c]+=1
        parsed=[(n,normalize(s).split()) for n,s in source]
        for m in SPELLINGS:
            w,at=flatten(parsed,m)
            counts,events,by=score(w,at,parsed)
            prefix=[k,fam,group,m]
            for n,t in counts.items():
                if n.startswith("total") or n=="mentions":
                    for c in books:
                        lengths[k[:2],c,m,n,t].add(fam)
            maxima=Counter()
            for event in events_table(events,at):
                name,n,a,b,p,i,q,r,j,l,sign=event
                maxima[name]=max(maxima[name],n)
                if in20 or k in MOTIVE or (name in ("A","B","AB","paragraph") and n>=4) or (
                         name in ("six","directions") or name.startswith("part") or name=="sky"):
                    if name!="sky" or k in MOTIVE or in20 or counts["sky"]>=3:
                        allrows.append([*prefix,*event])
                for c in books:
                    key=k[:2],c,m,name,n
                    lengths[key].add(fam)
                    keys[key].add(k)
                    positions[key].add((k,p,q,r,l))
            data[k,m]=[len(w),len(parsed),*[counts[f] for f in
                                  ("total-A","total-B","total-X","total-H","total-E","mentions","sky","directions")],
                       *[maxima[typ] for typ in ("A","B","AB","paragraph","six")]]
            if (k,m) in windows:
                for a,b in windows[k,m]:
                    span=by[a-1:b]
                    assert span and span[0][0]==a and span[-1][0]==b
                    text="".join(x[2] for x in span)
                    local.append([*prefix,a,b,len(text),*[text.count(i) for i in "ABX"],
                                  sum(d[1] for d in span),text])
    cols="pin family role spelling".split()
    write(out/"f20-paragraphs.csv",cols+"first last mentions A B X a_initial signs".split(),sorted(local))
    write(out/"f20-events.csv",cols+"kind n start end p1 word1 raw1 p2 word2 raw2 signs".split(),sorted(allrows))
    detail=[]
    q="words paras A B X H E counted sky direction maxA maxB maxAB maxparagraph maxsix".split()
    for k in sorted(set(checks)|MOTIVE):
        src=" ".join(s for code,s,a,b in spans if k==code)
        for m in SPELLINGS:
            row=data.get((k,m),[""]*len(q))
            detail.append([k,inclusion.GROUPS.get(k,{}).get("main",""),checks.get(k,"motive"),m,src,*row])
    write(out/"f20-inventory.csv",cols+["source"]+q,detail)
    fields="author panel spelling kind n records families same_families same_records same_places".split()
    hist=[]
    for k,v in sorted(lengths.items()):
        typ,c,m,name,n=k
        alt=(typ,c,"fold" if m=="attach" else "attach",name,n)
        hist.append([*k,len(keys[k]) if k in keys else "",len(v),len(v&lengths.get(alt,set())),
                 len(keys[k]&keys.get(alt,set())) if k in keys else "",
                 len(positions[k]&positions.get(alt,set())) if k in positions else ""])
    write(out/"f20-counts.csv",fields,hist)
    write(out/"f20-denominators.csv","author panel records families".split(),
          [[*k,total[k],len(v)] for k,v in sorted(denoms.items())])


def test():
    assert ordinal("003r02",False)==602 and ordinal("003v19",True)==719
    assert ordinal("3r",False)==600 and ordinal("3v",True)==799
    assert list(refs({"BB00000":{"Manuscripts":" CMB_F20.003r08-004r01, CMB_F14.002r01-005v05, "}}))==[
        ("BB00000",20,"CMB_F20.003r08-004r01",608,801),("BB00000",14,"CMB_F14.002r01-005v05",401,1105)]
    a=[(i+1,["لله",x,"كان","الله"]) for i,x in enumerate(OBJECTS)]
    w,at=flatten(a,"fold")
    counts,events,by=score(w,at,a)
    asserts={(k[0],k[1]) for k in events}
    assert {(t,6) for t in ("A","B","AB","paragraph","six")}<=asserts
    assert len(ordered(DIRECTIONS,DIRECTIONS,5))==6
    assert len(ordered(DIRECTIONS[::-1],DIRECTIONS,5))==1
    assert occurrences(SKY+["هي"]+SKY,SKY)==[0,5]
    print("F.20 checks passed")


if __name__=="__main__":
    test()
    if len(sys.argv)==3:
        run(*map(Path,sys.argv[1:]))
    elif len(sys.argv)!=1:
        raise SystemExit("Use f20.py INPUT NEW_OUTPUT")
