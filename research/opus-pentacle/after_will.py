"""Score the first two answers after Power without discarding extra material."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from will_forecast import epithet, stream, schemes, FIELDS
from will_return import read

P={
    ("BB00003","2227.60"):"قدرة رضاء حب قول مسائل",
    ("BB00003","3285.28"):"قدرتك رضائك حبك قولك مسائلك",
    ("BB00003","3791.85"):"قدرته رضائه حبه قوله مسائله",
    ("BB00168","10.71"):"قدرة رضاء حب قول مسائل",
    ("BB00250","2.83"):"قدرتك رضائك حبك قولك مسائلك",
    ("BB00389","1.70"):"القدرة الرضاء الحب القول المسائل",
}


def after(t,ix,phrase):
    at=ix
    for _ in range(2):
        for j in range(at+1,min(at+31,len(t.words)-len(phrase))):
            if t.words[j:j+len(phrase)]!=phrase:
                continue
            end=j+len(phrase)
            if t.locations[j][0]==t.locations[end][0]:
                at=end
                yield at
                break
        else:
            return


def measure(rec,t,nouns,maps):
    a={k:v for k,v in rec.items() if k in FIELDS}
    result=read(a,t,maps["related"])
    assert all(str(z)==rec[k] for k,z in result.items())
    start=int(rec["positions"].split()[-1])-1
    ix=list(after(t,start,a["frame"].split()))
    words=[t.words[j] for j in ix]+[""]*(2-len(ix))
    earlier=rec["state"]
    key=(a["pin"],a["places"].split()[-1])
    code=P.get(key,"")
    labels=[nouns.get(w,0) for w in words]
    def hits(b,c):
        return sum(x==y for x,y in zip(b,c))
    cal=hits(labels,[14,15])
    alt=hits(labels,[-14,-15])
    active=(a["seen"]=="0" and a["family"]!="BB00678")
    if code:
        power,u,v,r,s=code.split()
        assert t.words[start]==power and earlier=="gap" and active
        exact=hits(words,[u,v])
        other=hits(words,[r,s])
    else:
        exact=other=""
    return dict(pin=a["pin"],family=a["family"],active=int(active),power=key[1],frame=a["frame"],state=earlier,
                filtered=rec["filtered"],target=int(bool(code)),known=P.get(key,""),
                next_at=" ".join("{}.{}".format(*t.locations[j])for j in ix),
                word1=words[0],word2=words[1],exact=exact,rival=other,
                hit=int(exact==2) if code else "",control=int(other==2) if code else "",
                nouns=cal,alternate=alt)


def out(source,path):
    maps=schemes()
    nouns=epithet.build()[0][0]
    by=defaultdict(list)
    with Path("will-results/reference.csv").open(encoding="utf8") as f:
        for a in csv.DictReader(f):
            if (a["lex"],a["order"],a["kind"],a["slot"])==("related","calendar","prefix","11"):
                by[a["pin"],int(a["part"])].append(a)
    data=[]
    for key,n,t in stream(source):
        for a in by.pop((key,n),[]):
            data.append(measure(a,t,nouns,maps))
    assert not by and sum(v["target"] for v in data)==6
    with path.open("x",encoding="utf8",newline="") as f:
        tab=csv.DictWriter(f,list(data[0]),lineterminator="\n")
        tab.writeheader()
        tab.writerows(data)
    for a in data:
        if a["target"]:
            print(a["pin"],a["power"],a["word1"],a["word2"],a["exact"],a["rival"])
    for state in ("state","filtered"):
        used=set()
        counts=Counter()
        for a in sorted(data,key=lambda x:(x["pin"],tuple(map(int,x["power"].split("."))))):
            if not a["active"] or a[state] not in ("gap","present") or a["family"] in used:
                continue
            used.add(a["family"])
            key="alternate" if a[state]=="gap" else "nouns"
            for label,k in (("method",key),("always-calendar","nouns"),("always-other","alternate")):
                counts[label,"word"]+=a[k]
                counts[label,"pair"]+=int(a[k]==2)
            counts[a[state]]+=1
        print(state,len(used),counts)


def test():
    def sample(w):
        words=w.split()
        t=epithet.Data("",words,[(1,j+1)for j in range(len(words))])
        return list(after(t,1,["و"]))
    assert sample("و س و ب و ك")==[3,5]
    assert sample("و س "+"ث "*30+"و ب و ك")==[]
    assert sample("و س "+"ث "*29+"و ب و ك")==[32,34]
    assert sample("و س و ب و")==[3]


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        out(Path(sys.argv[1]),Path(sys.argv[2]))
