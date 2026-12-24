"""Score the masked reading packets, keeping the four exposed sections separate."""
from pathlib import Path
from collections import Counter,defaultdict
import sys
from library import READERS,ARMS,HERE,h,save,load


def answers():
    out={}
    audit=[]
    for name in READERS:
        body=(HERE/"library-answers"/(name+".psv")).read_text(encoding="utf8")
        seq=[]
        for line in body.splitlines():
            if not line.strip():continue
            i,a,b,t=[x.strip()for x in line.split("|")]
            assert a in ("Y","N","U") and b in ("Y","N","U"),(name,i)
            assert b=="N"or t,(name,i)
            seq.append(int(i))
            out[name,int(i)]=dict(six=a,twelve=b,account=t)
        assert sorted(seq)==list(range(1,631)),name
        audit.append(dict(reader=name,n=len(seq),digest=h(body)))
    return out,audit


def run(dest):
    marks,audit=answers()
    sites={a["anchor"]:a for a in load(HERE/"library/sites.csv")}
    assignment=load(HERE/"library/assignment.csv")
    by=defaultdict(dict)
    reports=[]
    for a in assignment:
        x=a["anchor"]
        key=a["reader"],int(a["item"])
        m=marks.pop(key)
        t=dict(**a,section=sites[x]["section"],paragraph=sites[x]["paragraph"],primary=sites[x]["primary"],
               n=sites[x]["n"],**m)
        reports.append(t)
        by[x][a["arm"]]=t
    assert not marks and len(sites)==len(by)==630
    assert all(set(z)==set(ARMS)for z in by.values())
    summary=[];paired=[]
    for scope,rows in [("primary",[x for x in sites if sites[x]["primary"]=="1"]),
                       ("set_aside",[x for x in sites if sites[x]["primary"]=="0"]),("all",list(sites))]:
        for length in ("twelve","six"):
            for arm in ARMS:
                records=[by[x][arm]for x in rows]
                for reader in ("all",*READERS):
                    z=Counter(t[length]for t in records if reader=="all"or reader==t["reader"])
                    summary.append(dict(scope=scope,words=length,arm=arm,reader=reader,n=sum(z.values()),
                              clear=z["Y"],uncertain=z["U"],broken=z["N"]))
            for cut in ["Y","YU"]:
                for other in ("mix","plain"):
                    z=Counter((by[x]["steps"][length]in cut,by[x][other][length]in cut)for x in rows)
                    paired.append(dict(scope=scope,words=length,compare=other,accepted=cut,n=sum(z.values()),
                        both=z[True,True],steps_only=z[True,False],other_only=z[False,True],neither=z[False,False]))
    dest.mkdir()
    save(dest/"coverage.csv",audit)
    save(dest/"summary.csv",summary)
    save(dest/"paired.csv",paired)
    save(dest/"items.csv",reports)
    save(dest/"revisit.csv",[r for r in reports if r["arm"]=="steps"and r["twelve"]!="N"],list(reports[0]))
    for s in summary:
        if s["scope"]=="primary"and s["reader"]=="all":print(s)


if __name__=="__main__":run(Path(sys.argv[1]))
