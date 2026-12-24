"""Follow up the two ordinary comparisons. See hearing-plan.md and shorter-plan.md.
python3 -B hearing.py COLLECTION EDITIONS_DIRECTORY NEW_OUTPUT
"""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,combinations,groupby
import sys,csv,hashlib
from fragments import X,W,read,put

HOME=Path(__file__).resolve().parent
LEARNED={"BH00118":(1409,1556),"BH00126":(487,527)}
TYPES={"first":{"جريراتي"},"second":{"خطيئاتي"},"added1":{"جرائري","جريرتي"},"added2":{"خطاياي","خطيئتي"}}


def folded(w):
    v=W.forms(w)
    assert len(v)==1,w
    return W.plain(v[0])


def tokens(words):
    return {v for w in words for v in (folded(w),"و"+folded(w),"ف"+folded(w))}


forms={k:tokens(v)for k,v in TYPES.items()}
assert len(set.union(*forms.values()))==sum(len(y)for y in forms.values())
kind={w:k for k,v in forms.items()for w in v}
hearing=tokens(["اصغاء","اصغا"]);vision=tokens(["مشاهدة"])
confess=tokens(["اعترف"]);block=tokens(["منعتني","حالت"])
leave=tokens(["لتدع","تدع"]);world=tokens(["العالم"])
arise=tokens(["تقوم"]);turn=tokens(["تبت"]);toward=tokens(["اليك"])
cond=tokens(["لو"])


def records(base,ref):
    s=X.Source(base)
    for label in ("counted","aside","third"):
        for p,f,l,pars in s.records(label):
            yield (p[:2] if label!="third"else "AB"),p,f,pars
    manifest=read(HOME/"manifest.csv")
    assert set(z["name"] for z in manifest)=={p.name for p in ref.glob("*.txt")}
    for r in manifest:
        name=r["name"];raw=(ref/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r["sha256"]
        pars=list(enumerate(raw.decode("utf-8-sig").splitlines(),1))
        assert len(pars)==int(r["lines"])
        yield "outside",name,name,pars


def near(w,i,j,t):
    return [q for q in range(max(0,i),min(len(w),j+1))if w[q] in t]


def chain(w,right):
    prev=right-160
    found=[]
    for items,second in ((cond,None),(leave,world),(arise,None),(turn,toward)):
        stops=near(w,prev,right-1,items)
        if second:stops=[s for s in stops if s+1<right and w[s+1] in second]
        if not stops:break
        found.append(stops[0])
        prev=stops[0]+(1+bool(second))
    return found


def link(x):
    return " ".join(str(y+1)for y in x)


def index(w):
    tab=defaultdict(list)
    for j in range(len(w)-11):
        tab[tuple(w[j:j+12])].append(j+1)
    return tab


def narratives(w,a,b,idx):
    u,v=sorted((a,b))
    adj=near(w,u+1,v-1,block)
    closing=near(w,v+1,v+40,confess)
    opening=chain(w,u)
    hear=near(w,u,v+80,hearing);see=near(w,u,v+80,vision)
    margin=w[max(0,u-160):v+81]
    # A window overlapping the seed itself is retained as the calibration case.
    shared=sorted(k for k,z in idx.items()if any(tuple(margin[j:j+12]) in z for j in range(len(margin)-11)))
    ok=(a<b and bool(adj) and bool(closing))
    return dict(earlier=int(a<b),obstruction=link(adj),admit=link(closing),strict=int(ok),
                lead=link(opening),chain=int(len(opening)==4 and a<b),
                whole=int(ok and len(opening)==4),hearing=link(hear),seeing=link(see),
                hearing_first=int(any(0<j-i<=40 for i,j in product(hear,see))),
                seeing_first=int(any(0<i-j<=40 for i,j in product(hear,see))),
                shared_with=" ".join(shared),left_room=int(u>=160),right_room=int(v+80<len(w)))


def evidence(w,table):
    """All short windows with at least four distinct sought forms; no intervening-word condition."""
    seen=defaultdict(list)
    for i,x in enumerate(w):
        if x in table:
            for name,rank in table[x]:
                vec=seen[name]
                while vec and i-vec[0][0]>=40:vec.pop(0)
                vec.append((i,rank))
                if len({k for j,k in vec})<4:continue
                m=0;sub=set()
                for loc,r in reversed(vec):
                    sub.add(r);m+=1
                    if len(sub)==4:break
                # Also give the shortest span with all five where it exists.
                num=len(set(k for j,k in vec))
                if num>4:
                    s=set()
                    for j,(loc,r)in enumerate(reversed(vec),1):
                        s.add(r)
                        if len(s)==5:break
                    lens=(m,j)
                else:lens=(m,)
                for length in lens:
                    group=vec[-length:]
                    yield dict(source=name,unique=len({k for j,k in group}),places=link(j for j,k in group),
                               ranks=" ".join(str(k)for j,k in group),span=i-group[0][0]+1)


def check():
    z=[folded(x)for x in "لو تدع العالم وتقوم وقد تبت اليك جريراتي منعتني عن اصغاء ندائك وخطيئاتي حالت بيني وبينك اعترف مشاهدة".split()]
    assert narratives(z,7,12,{})["whole"] and narratives(z,7,12,{})["hearing_first"]
    assert not narratives(z,12,7,{})["strict"]
    m={"a":[("x",1)],"b":[("x",2)],"c":[("x",3)],"d":[("x",4)],"e":[("x",5)]}
    assert [a["unique"] for a in evidence("a"+" "*36+"bcde",m)]==[4,4]
    assert [a["unique"] for a in evidence("a"+" "*35+"bcde",m)]==[4,4,5]


def main(base,ref,dest):
    check()
    tested=read(HOME/"shorter/fragments.csv");targets=[i for i in tested if i["arm"]=="selected"]
    work=X.Source(base)
    known=X.written_words(work,"counted",{r["pin"]for r in targets})
    groups={};tab={mode:defaultdict(list)for mode in ("raw","form","folded")}
    for r in targets:
        pin=r["pin"]
        line=[known[pin][int(p)-1]for p in r["places"].split()]
        assert hashlib.sha256(" ".join(line).encode()).hexdigest()==r["sha256"]
        for mode,words in zip(tab,(line,[W.forms(v)[0] for v in line],[folded(v)for v in line])):
            assert len(set(words))==5
            for j,x in enumerate(words,1):tab[mode][x].append((pin,j))
    idx={p:index([folded(v)for v in known[p][max(0,l-161):r+80]]) for p,(l,r)in LEARNED.items()}
    occ=[];pairs=[];retrieved=[];den=defaultdict(Counter)
    for panel,pin,family,paras in records(base,ref):
        form=[];paragraph=[]
        for n,x in paras:
            t=W.forms(x);form.extend(t);paragraph.extend([n]*len(t))
        folded_words=[W.plain(v)for v in form]
        w=folded_words
        info=dict(panel=panel,pin=pin,work=family)
        den[panel].update(records=1,words=len(form))
        for mode,table in tab.items():
            if mode=="raw":
                # Work from the typed tokens only if four stripped forms occur in the record.
                if len(set(form)&set(tab["form"]))<4:continue
                v=[t for n,x in paras for t in W.written(x)]
                assert len(v)==len(form)
            else:v=form if mode=="form"else folded_words
            for r in evidence(v,table):
                retrieved.append(dict(**info,mode=mode,**r))
        hits=defaultdict(list)
        for i,v in enumerate(w):
            if v in kind:hits[kind[v]].append(i)
        if not hits:continue
        den[panel]["any"]+=1
        for typ,one,two in (("original","first","second"),("variants","added1","added2"),
                            ("mixed_left","added1","second"),("mixed_right","first","added2")):
            for x,y in product(hits[one],hits[two]):
                if abs(x-y)>40:continue
                result=narratives(w,x,y,idx)
                pairs.append(dict(**info,combination=typ,first=x+1,second=y+1,
                    p1=paragraph[x],p2=paragraph[y],firstword=form[x],secondword=form[y],
                    learned=int(family in LEARNED),**result))
        for k,positions in hits.items():
            for i in positions:
                den[panel][k]+=1
                side=0 if k in ("first","added1")else 1
                others=hits["first"]+hits["added1"]if side else hits["second"]+hits["added2"]
                occ.append(dict(**info,kind=k,word=form[i],paragraph=paragraph[i],position=i+1,
                         partner=link(sorted(x for x in others if abs(x-i)<=40)),before=link(chain(w,i)),
                         prevent=link(near(w,i+1,i+40,block)),admit=link(near(w,i+1,i+40,confess)),
                         hear=link(near(w,i,i+80,hearing)),see=link(near(w,i,i+80,vision))))
    assert {x['pin']for x in pairs if x["whole"] and x["learned"]}==set(LEARNED)
    dest.mkdir()
    put(dest,"coverage",[dict(panel=k,**{c:v[c]for c in ("records","words","any",*forms)})for k,v in sorted(den.items())])
    put(dest,"nouns",occ);put(dest,"relations",pairs)
    if retrieved:put(dest,"parallels",retrieved)
    else:(dest/"parallels.csv").write_text("panel,pin,work,mode,source,unique,places,ranks,span\n")
    for group in sorted(den):print(group,dict(den[group]))
    print("paired",Counter((x["panel"],x["combination"],x["earlier"],x["strict"])for x in pairs))
    print("short passages",Counter((x["mode"],x["panel"],x["unique"])for x in retrieved))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
