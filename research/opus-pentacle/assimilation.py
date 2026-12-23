"""Apply the secondary, fixed spelling rules. See assimilation-plan.md.
python3 -B assimilation.py COLLECTION NEW_FOLDER [panjOOL.pdf]
"""
from collections import defaultdict,Counter
from pathlib import Path
import sys
import stem_crossing as ears
from stem_crossing import inclusion,normalize,save,invert,vote,PAST

def vi(r):
    return "المت"+r[0]+"ا"+r[1:] if r else ""


def viii(r,change=True):
    if not r:
        return ""
    c,t=r[0],"ت"
    if change:
        if c in "تدط": t=""
        if c in "زذ": t="د"
        if c in "صضظ": t="ط"
    return "الم"+c+t+r[1:]


def conditions(rows,n):
    # Require agreement on the identical pair in the *same* readings.
    return dict(
        middle=vote([r[1]for r in rows if r[1].startswith("الم")],n),
        last=vote([r[2]for r in rows if r[2].startswith("المت")],n),
        pair=vote([" ".join(r[1:3])for r in rows if r[1].startswith("الم")and r[2].startswith("المت")],n))


def reader(s,t,n):
    a,b=ears.channel(s,t,n)
    for z,rows in zip(b,zip(*t)):
        z.update(conditions(rows,n))
    return a,b


def all_positions(name,a,b):
    out=[]
    for j,row in enumerate(b,1):
        r=row["sixth"]
        old=viii(r,False)
        new=viii(r)
        initial=r[0]if r else ""
        test=bool(row["middle"] and r)
        out.append(dict(source=name,item=j,paired=int(j in PAST),head=row["head"],last=row["last"],
                        r=r,initial=initial,weak=int(any(c in r for c in "اويى")),middle=row["middle"],
                        old=old,new=new,available=int(test),
                        old_fit=int(test and old+" "+vi(r)==row["pair"]),
                        new_fit=int(test and new+" "+vi(r)==row["pair"])))
    pairs=[]
    for i,(h,j) in enumerate(zip(a,PAST),1):
        r=h["both"]
        row=dict(source=name,item=i,expected=j or "",head=h["head"],r=r,first=viii(r),last=vi(r))
        for key,chg in (("old",False),("new",True)):
            found=[p for p,c in enumerate(b,1) if r and c["pair"]==viii(r,chg)+" "+vi(r)]
            hit=found[0] if len(found)==1 else 0
            row[key]=" ".join(map(str,found))
            row[key+"_unique"]=hit or ""
            row[key+"_fit"]=int(hit and hit==j)
        pairs.append(row)
    return out,pairs


def summary(name,key,subset):
    return dict(source=name,group=key,rows=len(subset),
                full=sum(z["available"]for z in subset),
                strict=sum(z["old_fit"]for z in subset),secondary=sum(z["new_fit"]for z in subset),
                gain=sum(z["new_fit"]>z["old_fit"]for z in subset),
                loss=sum(z["new_fit"]<z["old_fit"]for z in subset))


def transfer(src):
    groups=defaultdict(Counter)
    hits=[]
    for pin,family,paras in inclusion.readings(src):
        if pin[:2] not in ("BB","BH"):
            continue
        c=groups[pin[:2]]
        c["records"]+=1
        for p,text in paras:
            tokens=normalize(text).split()
            c["tokens"]+=len(tokens)
            for j in range(len(tokens)-2):
                x=tokens[j]
                if not (len(x)==5 and x[:2]=="ال"):
                    continue
                c["heads"]+=1
                if not tokens[j+1].startswith("الم"):
                    continue
                c["heads_plus_m"]+=1
                r=x[2:]
                if tokens[j+2]!=vi(r):
                    continue
                c["agreed"]+=1
                status="other"
                if family==inclusion.GROUPS["BB00005"]["main"]:
                    status="known"if (pin=="BB00005" and (p in (488,489) or 1205<=p<=1300))else "in_family"
                w=tokens[j+1]
                frame=" ".join(tokens[max(0,j-2):j]) if j>=2 else ""
                hits.append(dict(pin=pin,family=family,paragraph=p,word=j+1,status=status,frame=frame,
                                 initial=r[0],weak=int(any(c in r for c in "اويى")),head=x,middle=w,last=tokens[j+2],
                                 old=viii(r,False),new=viii(r),
                                 old_fit=int(viii(r,False)==w),new_fit=int(viii(r)==w)))
    return [dict(author=k,**u) for k,u in sorted(groups.items())],hits


def run(src,dest,f=None):
    dest.mkdir()
    positions=[]
    pairs=[]
    totals=[]
    for name,(a,b)in ears.data(src,f,reader):
        out,linked=all_positions(name,a,b)
        positions.extend(out);pairs.extend(linked)
        for key,subset in (("all",out),("paired",[x for x in out if x["paired"]]),
                           ("other",[x for x in out if not x["paired"]]),
                           ("weak",[x for x in out if x["weak"]])):
            totals.append(summary(name,key,subset))
        for c in sorted(set(x["initial"]for x in out)):
            totals.append(summary(name,c or "unread",[x for x in out if x["initial"]==c]))
        print(name,*(sum(x[k]for x in seq)for seq in (out,linked)for k in ("old_fit","new_fit")))
    counts,hits=transfer(src)
    print(counts)
    print(Counter((x["status"],x["pin"][:2],x["old_fit"],x["new_fit"])for x in hits))
    for k,v in (("middle",positions),("pairs",pairs),("totals",totals),("denominators",counts),("outside",hits)):
        save(dest,k,v)


if __name__=="__main__":
    assert viii("طرد")=="المطرد" and viii("تمم")=="المتمم"
    assert viii("صلح")=="المصطلح" and viii("زهر")=="المزدهر"
    assert viii("ملك")==viii("ملك",False)=="الممتلك"
    assert vi("قرب")=="المتقارب" and vi("")==viii("")==""
    run(*(Path(x)for x in sys.argv[1:]))
