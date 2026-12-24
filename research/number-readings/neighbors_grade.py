"""Recover every reading and compare selection, matched alternatives and prior marks."""
from collections import Counter,defaultdict
from math import comb
from neighbors import PANEL,READERS,load,save,h,Path,HERE
import sys


def signs(x,y):
    n=x+y
    return min(1.,2*sum(comb(n,t)for t in range(min(x,y)+1))/2**n)


def read(n):
    expected={12:696,18:326}[n]
    rows={};checks=[]
    for name in READERS[n]:
        path=HERE/"neighbors-answers"/(name+".psv")
        body=path.read_text(encoding="utf8")
        counts=[]
        for line in body.splitlines():
            if not line.strip():continue
            j,short,full,note=[s.strip()for s in line.split("|")]
            assert all(s in ("Y","U","N") for s in (short,full)),(name,j)
            assert full=="N"or note,(name,j)
            counts.append(int(j))
            rows[name,int(j)]=dict(early=short,full=full,account=note)
        assert sorted(counts)==list(range(1,expected+1)),name
        checks.append(dict(reader=name,n=n,items=len(counts),digest=h(body)))
    return rows,checks


def pair(label,m,compare,accepted,pairs):
    v=Counter((a in accepted,b in accepted)for a,b in pairs)
    a,b=v[True,False],v[False,True]
    return dict(panel=label,read=m,comparison=compare,accepted=accepted,n=sum(v.values()),
                both=v[True,True],original_only=a,other_only=b,neither=v[False,False],
                sign_reference=f"{signs(a,b):.8g}")


def main(out):
    checks=[];items=[];summary=[];paired=[];votes=[];coverage=[]
    sites={a["anchor"]:a for a in load(HERE/"library/sites.csv")if a["primary"]=="1"}
    base=[t for t in load(HERE/"library-review/items.csv")if t["primary"]=="1"]
    prior={t["anchor"]:t for t in base if t["arm"]=="steps"}
    assert set(prior)==set(sites)
    for arm in ("mix","plain"):
        alt={t["anchor"]:t for t in base if t["arm"]==arm}
        for accepted in ("Y","YU"):
            paired.append(pair("initial",12,arm,accepted,((prior[t]["twelve"],alt[t]["twelve"])for t in sites)))
    by={}
    for n in (12,18):
        used,report=read(n)
        checks.extend(report)
        cases=[];seen=defaultdict(dict)
        anchors=[t for t in sites if int(sites[t]["n"])>=n]
        for a in load(HERE/"neighbors/assignment.csv"):
            if int(a["n"])!=n:continue
            x=a["anchor"];arm=a["arm"]
            m=used.pop((a["reader"],int(a["item"])))
            row=dict(**a,**m)
            cases.append(row)
            if arm in PANEL:seen[x][arm]=row
            if arm=="given":assert a["digest"]==prior[x]["digest"]or n==18
        assert not used and set(seen)==set(anchors)and all(set(seen[x])==set(PANEL)for x in anchors)
        items.extend(cases)
        by[n]=seen
        for field,size in (("early",n-6),("full",n)):
            for arm in (*PANEL,"plain","mix"):
                for who in ("all",*READERS[n]):
                    d=Counter(t[field]for t in cases if t["arm"]==arm and (who=="all"or t["reader"]==who))
                    summary.append(dict(panel=n,read=size,arm=arm,reader=who,n=sum(d.values()),
                                        clear=d["Y"],uncertain=d["U"],broken=d["N"]))
            for k in ("halves","across"):
                for cut in ("Y","YU"):
                    paired.append(pair(n,size,k,cut,((seen[t]["given"][field],seen[t][k][field])for t in anchors)))
    for x in sites:
        r=prior[x]
        a=by[12][x]["given"]
        b=by[18][x]["given"]if x in by[18]else {}
        votes.append(dict(anchor=x,section=r["section"],paragraph=r["paragraph"],n=r["n"],
                    first6=r["six"],repeat6=a["early"],first12=r["twelve"],repeat12=a["full"],
                    extended12=b.get("early",""),full18=b.get("full",""),
                    first_reader=r["reader"],repeat_reader=a["reader"],extended_reader=b.get("reader","")))
    for field in ("first6","first12","repeat12","extended12","full18"):
        for other in ("repeat6","repeat12","extended12","full18"):
            if field=="first6" and other!="repeat6":continue
            if field!="first6" and other=="repeat6":continue
            if ("first6","first12","repeat6","repeat12","extended12","full18").index(field)>=("first6","first12","repeat6","repeat12","extended12","full18").index(other):continue
            group=[t for t in votes if t[field]and t[other]]
            for a in ("Y","U","N"):
                z=Counter(r[other]for r in group if r[field]==a)
                coverage.append(dict(first=field,second=other,a=a,n=sum(z.values()),clear=z["Y"],uncertain=z["U"],broken=z["N"]))
    out.mkdir()
    for name,rows in (("coverage",checks),("items",items),("summary",summary),("paired",paired),
                      ("votes",votes),("agreement",coverage)):
        save(out/(name+".csv"),rows)
    save(out/"full.csv",[r for r in items if r["arm"]in PANEL and r["full"]!="N"],list(items[0]))
    for s in summary:
        if s["read"]==s["panel"]and s["reader"]=="all":print(s)


if __name__=="__main__":main(Path(sys.argv[1]))
