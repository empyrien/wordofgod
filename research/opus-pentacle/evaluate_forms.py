"""Test ba8839b4 against the written text, score the other lists and look for further uses.
python3 -B evaluate_forms.py WORK_DIRECTORY NEW_OUTPUT
"""
import csv,sys,hashlib,re
from pathlib import Path
from collections import Counter,defaultdict
from next_forms import anchor,proposed
from twenty_find import stream,blocks,openings,back,writed
from twenty_score import sequence,movements,REG


def read(f):
    with Path(f).open(encoding="utf8",newline="")as src:return list(csv.DictReader(src))


def put(d,filename,rows):
    writed(d,filename,list(rows[0]),rows)


def changed(z):
    if len(z)==5 and z.startswith("ال")and z.endswith("ي"):return z[:4]+"ائين"
    return proposed(z)[0]


def surfaces(k):
    return k[1:] if k.startswith(("ف","و"))else k


def positions(r):
    return list(map(lambda x:int(x.split(".")[1]),r["positions"].split()))


def segment(w,loc,ops,number):
    r=read(REG)[number-1]
    assert r["pin"]in ("BB00005","BB00034")
    wanted=r["positions"].split()
    sites=[(i,j)for typ,i,j in ops if loc[i]in wanted and typ==r["formula"]]
    assert [loc[i]for i,j in sites]==wanted
    r["starts"]=int(r["starts"])
    return [u for u,p in sequence(r,sites,w,loc,ops)]


def compare(pairs,rot,key,a,b,limit):
    assert len(a)==len(b)
    pairs.extend(dict(test=key,slot=i,expected=x,read=y,hit=int(bool(x)and x==y))for i,(x,y) in enumerate(zip(a,b),1))
    r=list(movements(dict(test=key),a,b))
    rot.extend(r)
    base=r[0]["hits"];best=max(v["hits"]for v in r[1:])
    return dict(test=key,n=len(a),expected=limit,exact=base,best=best,clean=int(base>=limit and base>best))


def leading(u):
    return next((s for s in ("انا","انت","هو") if u.startswith(s)),"-")


def local(inventory,d):
    answers=read("next-forms.csv")
    assert hashlib.sha256(Path("next-forms.csv").read_bytes()).hexdigest()=="04cf16ffdf68a025c565f9166569e28fb71322e1411b4a5a44f238143a4480f7"
    assert [{k:str(v)for k,v in r.items()}for r in anchor(inventory/"collection")]==answers
    results=[];summary=[];pairs=[];rot=[]
    masks="target simple feminine other final_y".split()
    for p,t in inventory_data(inventory):
        if p=="BB00116":
            w,loc=t[0]
            for r in answers:
                j=loc.index("3."+r["start"])
                assert w[j+2]==r["subject"] and w[j:j+2]==["سبحان","الله"]
                r.update(final_y=changed(r["subject"]),actual2=w[j+3],actual3=w[j+4])
                for name in masks:
                    r[name+"_hit"]=int(bool(r[name])and r["particle"]==r["actual2"] and r[name]==r["actual3"])
                results.append(r)
            held=[v for v in results if int(v["tested"])]
            assert len(held)==32
            for k in masks:
                a=["ذي "+r[k] if r[k]else ""for r in held]
                b=[r["actual2"]+" "+r["actual3"]for r in held]
                summary.append(compare(pairs,rot,"32_"+k,a,b,24))
        if p=="BB00005":
            w,loc=t[2];ops=list(openings(w))
            b=segment(w,loc,ops,8)
            r=read(REG)[3]
            ci=[(i,j)for k,i,j in ops if k==r["formula"] and loc[i]in r["positions"].split()]
            assert len(ci)==53
            c=[]
            for (a,k),(b1,_)in zip(ci,ci[1:]):
                j=b1-1 if w[b1-1]=="الله"else b1
                c.append((w[j-1],leading(w[k]),w[k],loc[a],w[b1-1]))
            for tag,offset in (("aligned_dhi",17),("same_position",16)):
                summary.append(compare(pairs,rot,tag,[x[-1]for x in b[offset:offset+18]],[v[0]for v in c[16:34]],14))
            summary.append(compare(pairs,rot,"new_pronoun",[v[0]for v in c[16:34]],[v[0]for v in c[34:52]],14))
            pron=[dict(item=j,position=t[3],pronoun=t[1],written=t[2],before_next=t[4],scored_end=t[0],
                       guess=int(j>=35),correct=int(j>=35 and t[1]=="انا"))for j,t in enumerate(c,1)]
            put(d,"pronouns",pron)
        if p=="BB00034":
            w,loc=t[0];ops=list(openings(w))
            x=segment(w,loc,ops,11)
            y=segment(w,loc,ops,13)
            z=segment(w,loc,ops,12)
            a=[v[-1]for v in x]
            b=[v[-1]for v in y]
            c=[v[-1]for v in z]
            assert [len(a),len(b),len(c)]==[19,39,41]
            summary.append(compare(pairs,rot,"king1",a,b[:19],16))
            summary.append(compare(pairs,rot,"king2",b[19:],c[:20],16))
            # Entries 21–40 are the second twenty of the forty after setting
            # aside the last unmatched word. Also record any residual entry.
            summary.append(compare(pairs,rot,"king3",[v+"ات"for v in a],c[20:39],14))
            details=[dict(row=i,first=u[0],last=u[-1],mark=int("ذي"in u),length=len(u))for i,u in enumerate(z,1)]
            put(d,"kingship",details)
    put(d,"predictions",results);put(d,"comparisons",pairs)
    put(d,"rotations",rot);put(d,"results",summary)


def inventory_data(base):
    wanted={"BB00116","BB00034","BB00005"}
    for p,pin,group,paras in stream(base):
        if pin in wanted:
            yield pin,list(blocks(paras))
            wanted.remove(pin)
            if not wanted:return


def scan(source,d):
    sought={}
    for h in "الكفي النهي الرضي البقي".split():
        for k,target in (("unchanged",proposed(h)[0]),("changed",changed(h))):
            for c in ("","و","ف"):sought[c+target]=(h,k)
    rows=[];examples=[];totals=defaultdict(Counter)
    from ending import inclusion
    known=inclusion.GROUPS["BB00116"]["main"]
    for panel,pin,work,paras in stream(source):
        if work==known:panel="familiar"
        totals[panel]["records"]+=1
        for w,loc in blocks(paras):
            totals[panel]["words"]+=len(w)
            for i,m in enumerate(w):
                if m in sought:
                    head,variant=sought[m]
                    examples.append(dict(panel=panel,pin=pin,family=work,loc=loc[i],subject=head,
                        version=variant,word=m,preceded_by_dhi=int(i>0 and w[i-1]=="ذي"),
                        formula=int(i>=4 and w[i-4:i-2]==["سبحان","الله"])))
                if m!="ذي" or i==0 or i+1==len(w):continue
                totals[panel]["dhi"]+=1
                word=w[i-1];nxt=w[i+1]
                z=surfaces(word)
                if z.startswith(("بال","كال")):z=z[1:]
                elif z.startswith("لل"):z="ال"+z[1:]
                if len(z)!=5 or not z.startswith("ال"):continue
                expected=proposed(z)[0];new=changed(z)
                expression=w[max(i-3,0):i-1]
                flanked=len(expression)==2 and surfaces(expression[0])=="سبحان" and expression[1]=="الله"
                rows.append(dict(panel=panel,pin=pin,family=work,coord=loc[i],head=word,
                  root=z[2:],spelling="bare"if z==word else "extended",formula=int(flanked),
                  actual=nxt,ordinary=expected,alt=new,bounded=int(nxt.startswith("ال")and nxt.endswith("ين")),
                  ya=int(z[-1]=="ي"),plain=int(nxt==expected),second=int(nxt==new),
                  gain=int(nxt==new)-int(nxt==expected)))
    put(d,"occurrences",rows);put(d,"four",examples)
    sums=[]
    for name,v in sorted(totals.items()):
        for branch in ("bare","all"):
            for direction in ("all","narrow"):
                for local in ("all","glory","without"):
                    r=[x for x in rows if x["panel"]==name and (branch=="all"or x["spelling"]==branch)
                       and (direction=="all"or x["bounded"])and (local=="all"or x["formula"]==(local=="glory"))]
                    sums.append(dict(panel=name,scope=branch,endings=direction,context=local,records=v["records"],
                        words=v["words"],dhi=v["dhi"],n=len(r),works=len({x["family"]for x in r}),
                        subjects=len({x["root"]for x in r}),hits=sum(x["plain"]for x in r),
                        new=sum(x["second"]for x in r),new_works=len({x["family"]for x in r if x["second"]}),
                        types=len({x["root"]for x in r if x["second"]}),ya=sum(x["ya"]for x in r),
                        helped=sum(x["gain"]>0 for x in r),hurt=sum(x["gain"]<0 for x in r),
                        up=len({x["family"] for x in r if x["gain"]>0}),
                        down=len({x["family"] for x in r if x["gain"]<0})))
    put(d,"transfer",sums)
    print("Rows with subjects",len(rows),"four predicted spellings",len(examples))


def main(source,d):
    d.mkdir()
    local(source,d)
    print((d/"results.csv").read_text().strip(),flush=True)
    scan(source,d)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
