"""Which written stems return after a change of pattern?
See returns-plan.md. All paths relative to this folder. No implicit corrections.
python3 -B returns.py [WORK_DIRECTORY NEW_OUTPUT]
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,groupby,product
import csv,re,sys
# Pin this folder’s score module before imports add other research folders.
import score
from will_forecast import ONE,TWO
from transfer import chunks,text_units
from ending import normalize,stream
from eye import writed,KNOWN

D=Path("parallel-pages")
ALT={"بائه":"بهي","مامي":"تمم"}
FIRST="بهي جلل جمل عظم نور رحم تمم كمل كبر عزز علم قدر رضي حبب شرف سلط ملك علي كرم".split()
SECOND="بهي جلل جمل عظم نور رحم عزز تمم كمل كبر علم رضي شرف سلط ملك علي".split()
TEMPLATES={"later":SECOND,"familiar":FIRST[:11]+[FIRST[12]]+FIRST[14:18],
           "moved":"رحم عزز تمم كمل".split(),"still":"رحم تمم كمل كبر".split()}
assert Counter(TEMPLATES["familiar"])==Counter(SECOND)
S=set(FIRST)


def read(path):
    with path.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))


def policies():
    long=[r["subject"][2:] for r in read(Path("stems/names.csv")) if r["source"]=="print"]
    assert long==FIRST
    short=[r["stem"] for r in read(Path("stems/links.csv")) if r["source"]=="print"]
    m=set(map(normalize,ONE));n=set(map(normalize,TWO))
    return {"nineteen":S,"short":set(short),"months":m,"other":n,"union":m|n,
            "all":None,"none":set()}


POLICY=policies()


def put(dest,name,data,header=None):
    writed(dest,name,list(data[0]) if data else header,data)


@lru_cache(maxsize=120000)
def derivative(w,absolute=False):
    u=w[1:] if w.startswith(("و","ف")) else w
    if u.startswith("ال"):u=u[2:]
    elif not absolute:return
    if u.startswith("مت"):typ="VI";v=u[2:]
    elif u.startswith("مست"):typ="X";v=u[3:]
    else:return
    # A suffix may leave only one or two letters. In that case the token
    # does not match our plural template. It can still be a singular.
    pl=v.endswith("ات") and len(v)>=5
    if pl:v=v[:-2]
    if not 3<=len(v)<=5:return
    r=v if typ=="X" else v[:1]+v[2:] if v[1]=="ا" else ""
    k=r if len(r)==3 else ""
    return typ,("pl" if pl else "sg"),k,ALT.get(v,k) if typ=="VI" else k


def readings():
    q=defaultdict(list)
    for row in read(D/"pairs.csv"):
        ed=row["edition"]
        if ed.startswith("print"):continue
        q[ed].append(row["second"])
    p=read(D/"plural_photos.csv")
    for val in ("second","clear2"):
        for j in range(1,67):
            cols=[v for v in p if int(v["item"])==j]
            assert len(cols)==4
            votes=Counter(t[val]for t in cols if t[val])
            hit=next((k for k,v in votes.items()if v>=3),"")
            q["print" if val=="second" else "clear"].append(hit)
    return q


def strict_seq(a,b):
    # Only use distinct singletons to compare order. A repeated occurrence is
    # never resolved by picking the one that makes a run longer.
    x=[s for s in a if s and a.count(s)==b.count(s)==1]
    y=[s for s in b if s and a.count(s)==b.count(s)==1]
    p=[y.index(t)for t in x]
    wrong=[s+"-"+t for s,t in combinations(x,2)if y.index(s)>y.index(t)]
    opts=[]
    for i,k in enumerate(p):
        prior=[s for j,z in enumerate(p[:i])if z<k for s in opts[j]]or[()]
        opts.append([s+(x[i],)for s in prior if len(s)==max(map(len,prior))])
    n=max((len(s)for l in opts for s in l),default=0)
    sols=[s for l in opts for s in l if len(s)==n]
    return dict(common=len(x),unique=" ".join(x),order=" ".join(y),inversions=len(wrong),
                moves=" ".join(wrong),longest=n,solutions=len(sols),
                example=" ".join(sols[0])if sols else "")


def precedence(b,t):
    if not all(b.count(w)==1 for w in t):return ""
    return int(sorted(t,key=b.index)==list(t))


def accuracy(a,b,rule):
    # Counts and errors concern classifiable earlier spellings. Unparsed
    # later positions may conceal false negatives, never certain positives.
    have={k for k in a if k}
    pred=have if rule is None else have&rule
    truth=set(b)&have
    fp=pred-truth
    fn=truth-pred
    return dict(distinct=len(have),predicted=len(pred),returned=len(truth),yes=len(pred&truth),
                no=len(have-(pred|truth)),missing=" ".join(sorted(fp)),extra=" ".join(sorted(fn)),
                low_errors=len(fn)+max(0,len(fp)-b.count("")),
                high_errors=len(fn)+len(fp)+min(b.count(""),len(have-(pred|truth)))+a.count(""),
                clean=int(""not in a and ""not in b))


def seen(dest):
    letters=[];checks=[];orders=[]
    for ed,w in readings().items():
        for v,offset in (("formal",2),("interpretive",3)):
            parsed=[derivative(t)for t in w]
            a=[s[offset] if s and s[:2]==("VI","pl")else "" for s in parsed[:23]]
            b=[s[offset] if s and s[:2]==("X","pl")else "" for s in parsed[23:]]
            for i,st in enumerate(a,1):
                matches=[j+24 for j,r in enumerate(b)if r and r==st]
                letters.append(dict(edition=ed,method=v,item=i,term=w[i-1],stem=st,
                                    first19=FIRST.index(st)+1 if st in FIRST else "",
                                    matches=" ".join(map(str,matches)),
                                    chosen=" ".join(w[j-1] for j in matches)))
            for name,keys in POLICY.items():
                checks.append(dict(edition=ed,method=v,policy=name,unread1=a.count(""),unread2=b.count(""),
                                   **accuracy(a,b,keys)))
            for name,row,col in [("first/later",a,b),("litany/first",FIRST,a),("litany/later",FIRST,b)]:
                orders.append(dict(edition=ed,method=v,reference=name,**strict_seq(row,col)))
    put(dest,"items",letters);put(dest,"rules",checks);put(dest,"order",orders)


def series(words,absolute=False):
    for i,w in enumerate(words):
        t=derivative(w,absolute)
        if t:yield i,t


def blocks(entries,gap):
    out=[]
    for e in entries:
        if out and (e[0]-out[-1][0]>gap or e[1][:2]!=out[-1][1][:2]):
            yield out
            out=[]
        out.append(e)
    if out:yield out


@lru_cache(maxsize=120000)
def articles(w):
    v=w[1:] if w.startswith(("و","ف"))else w
    if not v.startswith("ال"):return ()
    # Several written patterns may fit a word. Keep all, don't choose one.
    st=set()
    if len(v)==5:st.add(v[2:])
    k=derivative(v)
    if k:st.add(k[3])
    if len(v)==7 and v.startswith("الم"):
        if v[5]=="و":st.add(v[3:5]+v[6:])
        if v[4]=="ت":st.add(v[3]+v[5:])
    return tuple(sorted(st))


def matches(seq,template):
    n=len(template)
    for i in range(len(seq)-n+1):
        if template[0]not in seq[i][1]:continue
        sub=seq[i:i+n]
        if (all(r in c for r,(j,c) in zip(template,sub))
             and all(y-x<=12 for (x,_),(y,_)in zip(sub,sub[1:]))):yield sub


def cases(w,loc,origin,totals,switches,tests,strings,runs):
    short=[(i,forms)for i,u in enumerate(w)if (forms:=articles(u))]
    for name,items in (("any",short),("panel",[(i,s)for i,s in short if S.intersection(s)])):
        totals[name+"_words"]+=len(items)
        for n,t in TEMPLATES.items():
            for hit in matches(items,t):
                strings.append(dict(**origin,scope=name,test=n,start=loc[hit[0][0]],stop=loc[hit[-1][0]],
                       words=" ".join(w[j] for j,s in hit),positions=" ".join(loc[j] for j,s in hit)))
    for trial,dist,absolute in (("primary",6,False),("wide",12,True)):
        seq=list(series(w,absolute))
        totals[trial+"_forms"]+=len(seq)
        all_runs=list(blocks(seq,dist))
        for ix,r in enumerate(all_runs):
            if len(r)<6:continue
            t=r[0][1][:2]
            info=dict(**origin,trial=trial,form=t[0],number=t[1],start=loc[r[0][0]],end=loc[r[-1][0]],n=len(r))
            totals[trial+"_runs"]+=1
            runs.append(dict(**info,assigned=sum(bool(v[3])for j,v in r),first=w[r[0][0]],last=w[r[-1][0]]))
            if ix+1==len(all_runs):continue
            q=all_runs[ix+1]
            if (len(q)<6 or q[0][0]-r[-1][0]>dist or q[0][1][1]!=t[1] or q[0][1][0]==t[0]):continue
            totals[trial+"_switches"]+=1
            for k,method in ((2,"formal"),(3,"interpretive")):
                a=[v[k]for j,v in r];b=[v[k]for j,v in q]
                distinct=set(a)-{""};on=len(distinct&S);off=len(distinct-S)
                pre=dict(**info,other_start=loc[q[0][0]],other_end=loc[q[-1][0]],m=len(b),method=method)
                clean=int(""not in a and ""not in b)
                switches.append(dict(**pre,inside=on,outside=off,incomplete1=a.count(""),incomplete2=b.count(""),
                          eligible=int(min(on,off)>=2),complete=int(clean and min(on,off)>=2),
                          power=precedence(b,["قدر","بهي"])if precedence(a,["بهي","قدر"])==1 else "",
                          might=precedence(b,["رحم","عزز","تمم"])if precedence(a,["رحم","تمم","عزز"])==1 else "",
                          first=" ".join(x or "-"for x in a),second=" ".join(x or "-"for x in b),
                          **strict_seq(a,b)))
                for name,keys in POLICY.items():
                    tests.append(dict(**pre,policy=name,**accuracy(a,b,keys)))


def survey(base,dest):
    seen(dest)
    switches=[];tests=[];strings=[];runs=[]
    counts=defaultdict(Counter)
    for panel,pin,family,paras in stream(base):
        if family==KNOWN:panel="calibration"
        totals=counts[panel];totals["records"]+=1
        units,_=chunks(text_units(paras))
        w=[];loc=[]
        for par,n,start,row,hard in units:
            for i,z in enumerate(row):
                if z!="انتهي":
                    w.append(z);loc.append(f"{n}.{start+i+1}")
            if hard and w:
                totals["words"]+=len(w)
                cases(w,loc,dict(panel=panel,pin=pin,family=family),totals,switches,tests,strings,runs)
                w=[];loc=[]
        if w:
            totals["words"]+=len(w)
            cases(w,loc,dict(panel=panel,pin=pin,family=family),totals,switches,tests,strings,runs)
    cols=sorted(set().union(*(set(v) for v in counts.values())))
    put(dest,"counts",[dict(panel=k,**{c:v[c]for c in cols})for k,v in sorted(counts.items())])
    put(dest,"series",runs);put(dest,"changes",switches);put(dest,"tests",tests)
    put(dest,"patterns",strings)
    print(len(runs),len(switches),len(strings))
    assert any(s["pin"]=="BB00005"and s["n"]==23 and s["m"]==41 for s in switches)


def check():
    for a,b,c in [("المتراحمات","رحم","رحم"),("المستعلمات","علم","علم"),
                  ("المتبائهات","بئه","بهي"),("المتماميات","ممي","تمم"),("المستجللات","جلل","جلل")]:
        m=derivative(a)
        assert m[2:]==(b,c),(a,m)
    assert derivative("متجاملات")==None and derivative("متجاملات",True)[2]=="جمل"
    assert "بهي" in articles("المبتهي") and "كمل" in articles("المكمول")
    stays=[(12*i,[x])for i,x in enumerate(SECOND)]
    assert len(list(matches(stays,SECOND)))==1 and not list(matches(stays,TEMPLATES["familiar"]))
    assert strict_seq(FIRST,SECOND)["longest"]==15
    example=readings()["PI"]
    assert [len(z) for z in blocks(series(example),6)]==[23,41]
    a=[derivative(x)[3]for x in readings()["print"][:23]]
    b=[derivative(x)[3]for x in readings()["print"][23:]]
    print("print",a,b,accuracy(a,b,S))
    print("Checks passed")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        here=Path(sys.argv[2]);here.mkdir()
        survey(Path(sys.argv[1]),here)
