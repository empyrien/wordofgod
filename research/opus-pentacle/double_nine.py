"""Tests from double-nine-plan.md. No original scriptures are saved in the output."""
from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
from pathlib import Path
from itertools import product, groupby
import csv, json, sys, re

from ending import stream, normalize, attach
from five_numbers import TAGS, SPELLINGS, write, digest
from body_prayer import versions, spell, words


def path(n):
    return "A"+"AB"*(n-1)+"XB"


EXACT = path(9)
LONG = re.compile("A(?:AB)+XB")
SHORT = re.compile("AXB")
ALTERNATE = re.compile("(?:AB)+")
WIDE = re.compile("[وف]?(?:[بتك]?الله|لله)")
NEAR = {}


def alterations():
    for i in range(len(EXACT)):
        yield EXACT[:i]+EXACT[i+1:]
        for u in "ABX":
            if u != EXACT[i]:
                yield EXACT[:i]+u+EXACT[i+1:]
    for i in range(len(EXACT)+1):
        for u in "ABX":
            yield EXACT[:i]+u+EXACT[i:]


for k in alterations():
    NEAR.setdefault(len(k),set()).add(k)


def tag(w,prev):
    if w in ("لله","ولله"):
        return "A"
    if w=="الله":
        return "B" if prev in ("كان","وكان") else "X"
    if w in ("اللهم","واللهم"):
        return "H"
    if "لله" in w and WIDE.fullmatch(w):
        return "E"
    return ""


def split(x,nearest=1,furthest=45):
    a=0
    for j in range(1,len(x)):
        if not nearest<=x[j]-x[j-1]<=furthest:
            yield a,j
            a=j
    if len(x):
        yield a,len(x)


def protected(s,a,b):
    return int(not (s[max(0,a-2):a].endswith(("A","AB")) or s[b:b+2].startswith(("B","AB"))))


def adjacent(s):
    for width,words in NEAR.items():
        for i in range(len(s)-width+1):
            g=s[i:i+width]
            if g in words:
                yield i,i+width


def sequence(s):
    for kind,form in (("offset",LONG),("offset",SHORT),("AB",ALTERNATE)):
        for m in form.finditer(s):
            i,j=m.span()
            n=(j-i)//2
            if kind=="offset":
                assert s[i:j]==path(n)
            yield kind,n,i,j
    for i,j in adjacent(s):
        yield "near",9,i,j


def flatten(rows,t):
    data=[]
    ends=[]
    anchors=[]
    for n,ws in rows:
        if t=="fold":
            anchors.extend(range(1,len(ws)+1))
            data.extend(ws)
        elif ws:
            joined,points=spell(ws)
            data.extend(joined)
            anchors.append(1)
            anchors.extend(1+j for j in points[:-1])
        ends.append(len(data))
    assert len(anchors)==len(data)
    def position(j):
        m=bisect_right(ends,j)
        return [rows[m][0],j+1-(ends[m-1] if m else 0),anchors[j]]
    return data,position


def marks(tokens):
    out=defaultdict(list)
    for i,t in enumerate(tokens):
        if "لله" not in t:
            continue
        z=tag(t,tokens[i-1] if i else "")
        if z:
            out[z].append(i)
    return out


def study(tokens):
    mm=marks(tokens)
    z=sorted((p,kind) for kind in "ABX" for p in mm[kind])
    h,e=mm["H"],mm["E"]
    pos=[t[0] for t in z]
    letters="".join(t[1] for t in z)
    def between(locs,a,b):
        return bisect_right(locs,b)-bisect_left(locs,a)
    for first,last in split(pos):
        s=letters[first:last]
        for kind,n,a,b in sequence(s):
            v=pos[first+a:first+b]
            begin,end=v[0],v[-1]
            g=s[a:b]
            x=int(kind=="offset" and tokens[v[-2]-2:v[-2]]==["قل","حسبي"])
            ok=protected(s,a,b)
            value=int(kind=="offset" and n==9 and ok and x)
            yield [kind,n,begin,end,g,ok,x,value,between(h,begin,end),between(e,begin,end),
                   " ".join(str(j-i) for i,j in zip(v,v[1:]))]
    sets={}
    for cue in "AB":
        p=mm[cue]
        sets[cue]=[]
        for i,j in split(p,3,45):
            if j-i<2:
                continue
            v=p[i:j]
            sets[cue].append((v[0],v[-1],len(v)))
            yield [cue,len(v),v[0],v[-1],"",0,0,0,between(h,v[0],v[-1]),between(e,v[0],v[-1]),
                   " ".join(str(y-x) for x,y in zip(v,v[1:]))]
    for a,b in product(sets["A"],sets["B"]):
        yield ["same",a[2],a[0],b[0],str(b[2]),int(b[0]<=a[1] and a[0]<=b[1]),0,0,0,0,str(b[0]-a[0])]


COLS = "panel pin family tag spelling kind n first last signs guard X_exact path H E gaps".split()
POS = "p1 w1 raw1 p2 w2 raw2".split()


def run(base,out):
    raw = versions(base)
    def texts():
        yield from stream(base)
        for k in ("pi","brl"):
            yield "readings",k,k,list(enumerate(raw[k],1))
    counts=defaultdict(Counter)
    groups=defaultdict(set)
    events=defaultdict(set)
    known=defaultdict(set)
    scans=defaultdict(Counter)
    paths=[]
    with (out/"double-nine-local.csv").open("x",newline="",encoding="utf8") as f:
        emit=csv.writer(f,lineterminator="\n").writerow
        emit(COLS+POS)
        for panel,pin,fam,source in texts():
            parsed=[(n,normalize(s).split()) for n,s in source]
            label=TAGS.get(pin,"") or ("version" if panel=="readings" else "")
            if label:
                known[panel].add(fam)
            for m in SPELLINGS:
                w,p=flatten(parsed,m)
                q0=scans[panel,m]
                q0["works"]+=1
                q0["words"]+=len(w)
                pmark=marks(w)
                q0.update({k:len(pmark[k]) for k in "ABXHE"})
                for row in study(w):
                    kind,n,a,b,signs,ok,x,value,nH,nE,gaps=row
                    details=[panel,pin,fam,label,m,kind,n,a+1,b+1,signs,ok,x,value,nH,nE,gaps,*p(a),*p(b)]
                    emit(details)
                    if kind=="near" or n>=5 or (kind=="offset" and n>=2) or (kind=="same" and int(signs)>=5):
                        if not (kind=="same" and not ok and n<9 and int(signs)<9):
                            paths.append(details)
                    cases=[kind]
                    if kind=="offset":
                        if ok:
                            cases.append("guard")
                        if x:
                            cases.append("specific")
                        if x and ok:
                            cases.append("strict")
                    if kind=="same":
                        cases=["pair-"+str(signs)]
                        if ok:
                            cases.append("overlap-"+str(signs))
                    for name in cases:
                        key=(panel,m,name,n)
                        counts[key]["occ"]+=1
                        groups[key].add(fam)
                        events[key].add((pin,p(a)[0],p(a)[2],p(b)[0],p(b)[2]))
    write(out/"double-nine-positions.csv",COLS+POS,sorted(paths))
    hist=[]
    for key,z in sorted(counts.items()):
        g,m,t,n=key
        alt=(g,"attach" if m=="fold" else "fold",t,n)
        hist.append([*key,z["occ"],len(groups[key]),len(groups[key]-known[g]),
                     len(groups[key]&groups[alt]),len(events[key]&events[alt])])
    write(out/"double-nine-counts.csv","panel spelling case size cases families other both same_ends".split(),hist)
    write(out/"double-nine-panels.csv","panel spelling works words A B X H E".split(),
          [[*k,v["works"],v["words"],*[v[s] for s in "ABXHE"]] for k,v in sorted(scans.items())])
    write(out/"double-nine-check.csv",["local","sha256"],
          [["double-nine-local.csv",digest(out/"double-nine-local.csv")]])

def local(base,out):
    results={}
    key = Path(__file__).parent/"body-votes.json"
    votes=json.loads(key.read_text())["summary"]
    d=versions(base)
    unit_rows=[]
    boundary_rows=[]
    for k in ("pi","brl"):
        para=d[k]
        old=words(para)
        joined,loc=spell(old)
        v=votes[k]["all"]
        ends = [i+1 for i,n in enumerate(v["strong"]["counts"]) if n>=6]+[len(old)]
        assert all(t in loc for t in ends)
        nums=[loc.index(t)+1 for t in ends]
        cuts=[0]+nums
        starts=marks(joined)
        def count(a,b):
            return {c:sum(a<=p<b for p in starts[c]) for c in "ABXHE"}
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            z=count(a,b)
            pp=[c for c in "ABXHE" if z[c]]
            pos=sorted((n+1,c) for c in pp for n in starts[c] if a<=n<b)
            unit_rows.append([k,i+1,a+1,b,b-a,"".join(t for n,t in pos)," ".join(str(n) for n,t in pos)])
        for i,j in product(range(len(cuts)),repeat=2):
            if j<=i:
                continue
            a,b=cuts[i],cuts[j]
            z=count(a,b)
            main=sum(z[c] for c in "ABX")
            extra=main+z["E"]
            boundary_rows.append([k,i+1,j,a+1,b,main,extra,extra+z["H"]])
        rows=[]
        n=0
        for line0 in para:
            q=n+len(attach(words([line0])))
            rows.append(count(n,q))
            n=q
        assert n==len(joined)
        results[k]=dict(paragraphs=rows,joined={c:[j+1 for j in a] for c,a in sorted(starts.items())},
                        total=count(0,len(joined)),since_first_possessive=count(starts["A"][0],starts["H"][0]))
    write(out/"double-nine-prayer.csv","version speech first last words signs where".split(),unit_rows)
    write(out/"double-nine-boundaries.csv","version from_speech to_speech first last ordinary broader with_invocation".split(),boundary_rows)
    with (out/"double-nine-versions.json").open("x",encoding="utf8") as f:
        json.dump(results,f,indent=1,sort_keys=True)
        f.write("\n")


def test():
    assert EXACT=="AABABABABABABABABXB" and len(EXACT)==19
    assert protected(EXACT,0,len(EXACT))
    assert not protected("AB"+EXACT,2,len(EXACT)+2)
    assert not protected(EXACT+"AB",0,len(EXACT))
    assert list(split([0,3,48,94,97],3))==[(0,3),(3,5)]
    assert set(NEAR)=={18,19,20}
    assert all((0,len(s)) in adjacent(s) for s in alterations())
    assert (0,19) not in adjacent(EXACT)
    assert list(marks(["الله","فو","لله","والله","اللهم","كان","الله"]).keys())==list("XAEHB")
    sample=("لله امر خاص "+"ولله حكم امر وكان الله عليه "*8+"قل حسبي الله الذي كان الله رقيبا").split()
    rows=list(study(sample))
    assert [r[7] for r in rows if r[0]=="offset"]==[1]
    assert [r[1] for r in rows if r[0]=="AB"]==[8]
    assert [r[1] for r in rows if r[0] in ("A","B")]==[9,9]
    for changed in (["لله"]+sample, sample+["كان","الله"], sample[:-6]+sample[-5:]):
        assert not any(r[7] for r in study(changed))
    frame=["لله","اللهم","الله","كان","الله"]
    result=next(x for x in study(frame) if x[0]=="offset")
    assert result[8]==1 and result[1]==1
    print("Double-nine synthetic examples passed")


if __name__=="__main__":
    test()
    if len(sys.argv)==3:
        base,out=map(Path,sys.argv[1:])
        out.mkdir(exist_ok=False)
        local(base,out)
        run(base,out)
    elif len(sys.argv)!=1:
        raise SystemExit("Use python3 -B double_nine.py SOURCE NEW_OUTPUT")
