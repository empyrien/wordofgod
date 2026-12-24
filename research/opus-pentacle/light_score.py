"""Compare the two n-w-r series, the beauty series, and the page counts.
python3 -B light_score.py COLLECTION NEW_OUTPUT [PLATES]
Optional PLATES verifies the two Ocean of Lights extracts by their saved windows.
"""
from pathlib import Path
from itertools import groupby
from collections import Counter,defaultdict
from hashlib import sha256
import sys,html,re
from root_forecast import read,put,normalize,FOLD,inclusion
from reader_check import load,words,ballot
import light_pages

A=["بسم","الله"]
B=["بالله","الله"]
T=["لا","اله","الا"]
J="الجمل"
N="النور"


def locate(w):
    for i,z in enumerate(w):
        if z=="بسم"and w[i:i+2]==A:yield i,i+2,"A"
        if z=="بالله"and w[i:i+2]==B:yield i,i+2,"B"
        if z=="لا"and w[i:i+3]==T and i+3<len(w):
            u=w[i+3]
            v=next((a for a in ("هو","انا","انت")if u==a or u.startswith(a+"ال")),"")
            yield i,i+4,{"هو":"H","انا":"I","انت":"Y","":"?"}[v]


def summarize(tag,w):
    formula=list(locate(w))
    shape=[v for i,j,v in formula]
    runs=[k+str(len(list(a)))for k,a in groupby(shape)]
    return dict(origin=tag,**{v:shape.count(v)for v in "ABHIY?"},segments=" ".join(runs))


def terms(w,head):
    return [(j,w[j+1])for j,s in enumerate(w[:-1])if j>0 and s=="ذي"and w[j-1]==head]


def oracle(d,plates):
    if plates is not None:
        digest=[];rows=[]
        for label,head in (("08",J),("10",N)):
            page=(plates/("japa"+label+".html")).read_text()
            s=re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>","",page)
            t=normalize(html.unescape(re.sub("<[^>]*>"," ",s))).split("شان الايات",1)[1].split()
            end=next(j for j,z in enumerate(t)if z=="ولله"and j>110)
            used=t[:end]
            digest.append(dict(record=label,terms=end,hash=sha256(" ".join(used).encode()).hexdigest(),
                               **summarize("Ocean "+label,used)))
            for k,(j,v)in enumerate(terms(used,head),1):
                rows.append(dict(record=label,number=k,particle=j+1,head=head,last=v))
        put(d,"ocean-heads",rows);put(d,"ocean-blocks",digest)
    else:
        rows=read("light-checks/ocean-heads.csv");digest=read("light-checks/ocean-blocks.csv")
        put(d,"ocean-heads",rows);put(d,"ocean-blocks",digest)
    return {(r["head"],int(r["number"])):r["last"]for r in rows}


def main(collection,d,plates=None):
    d.mkdir()
    pages=load(d,"light",light_pages)
    oracle_data=oracle(d,plates)
    actual=next(dict(ps)for pin,_,ps in inclusion.readings(collection)if pin=="BB00005")
    pi={head:normalize(" ".join(actual[i]for i in pars)).split()for head,pars in [(J,(837,838)),(N,range(968,974))]}
    bases={(h,k):v for h,w in pi.items()for k,(j,v)in enumerate(terms(w,h),1)}
    shapes=[];details=[];score=[];alignment=[];mirrors=[];gaps=[]
    for head,w in pi.items():
        shapes.append(summarize("inventory "+head,w))
    for i,data in sorted(pages.items()):
        keys=defaultdict(list);seqs=defaultdict(list)
        for tag,raw,ok,clear in data:
            v,m=words(i,raw)
            w=[q.text for q in v]
            shapes.append(summarize(tag,w))
            events=list(locate(w))
            if i in (0,1):
                for idx,(j,z,c)in enumerate(events,1):
                    # For page 291 compare the first 19 plus the next 19
                    # without re-segmenting a block to improve a parallel.
                    if i==0 and idx<=46:
                        nxt=events[idx][0]
                        a=v[z:nxt]
                        phrase=" ".join(q.text for q in a)
                        certain=all(q.clear for q in v[j:nxt])
                        seqs[idx].append((c,phrase,certain))
                    if c in "HIY":
                        gaps.append(dict(reader=tag,printed=291+i,line=v[j].line,position=idx,
                                         prefix=" ".join(w[max(0,j-3):j]),voice=w[z-1],first=w[z],second=w[z+1]))
            if i==1:continue
            head=N if i==0 else J
            a=terms(w,head)
            for k,(j,s)in enumerate(a,1):
                r=dict(page=i,reader=tag,head=head,item=k,line=v[j].line,read=s,
                       certain=v[j+1].clear,whole=int(all(q.clear for q in v[j-1:j+2])),passed=clear)
                keys[k].append(r)
                details.append(r)
        if i==0:
            for k in range(1,47):
                group=seqs[k]
                assert len(group)==4
                alignment.append(dict(slot=k,opening=ballot(z[0]for z in group),phrase=ballot(z[1]for z in group),
                                      clear=ballot(z[1]for z in group if z[2])))
            for j in range(19):
                r=alignment[j];b=alignment[j+19]
                mirrors.append(dict(slot=j+1,one=r["phrase"],two=b["phrase"],
                                    same=int(bool(r["phrase"])and r["phrase"]==b["phrase"]),
                                    unmarked=int(bool(r["clear"])and r["clear"]==b["clear"])))
        if i==1:continue
        for k in range(1,17 if i==0 else 11):
            grp=keys[k]
            target=({6:"النوائر",7:"الناورات"}.get((k-1)%8+1,"")if i==0 else "")
            first=ballot(z["read"]for z in grp)
            strict=ballot(z["certain"]for z in grp)
            h=N if i==0 else J
            p=bases[h,k]
            score.append(dict(page=i,head=h,slot=k,inventory=p,ocean=oracle_data.get((h,k),""),
                           prediction=target,n=len(grp),proposed=first,
                           first_votes=sum(q["read"]==first for q in grp),clear=strict,
                           clear_votes=sum(q["certain"]==first and bool(first)for q in grp),
                           matches=int(p==first),folded=int(p.translate(FOLD)==first.translate(FOLD)),
                           forecast_hit=int(target==first)if target else "",strict_hit=int(target==strict)if target else ""))
    for f,a in [("sequence",shapes),("terms",details),("slots",score),("all46",alignment),
                ("parallel",mirrors),("voices",gaps)]:put(d,f,a)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
