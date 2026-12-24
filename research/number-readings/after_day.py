"""Count exact day/demonstrative expressions within original inventory paragraphs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys,json
from after import HERE, inv, save, string

PHRASES=("يوم هذا","اليوم هذا","هذا اليوم","يومنا هذا","في يوم هذا",
         "في هذا اليوم","من يوم هذا","من هذا اليوم","يوم هذا تطلع","هذا تطلع الشمس","محضر عن","في محضر عن")


def scan(raw):
    manifest=json.loads((HERE/"prepared.json").read_text())
    for f in ("forms-index.tsv","records.tsv"):
        assert sha256((raw/f).read_bytes()).hexdigest()==manifest["sha256"][f]
    ids={}
    for row in (raw/"forms-index.tsv").open():
        i,x,w=row.rstrip().split("\t");ids[w]=i
    queries={q:tuple(ids.get(w,"-")for w in q.split())for q in PHRASES}
    counts=Counter();matches=[]
    for row in (raw/"records.tsv").open():
        if not row.startswith(("BB","BH")):continue
        t=row.split();pin,family=t[:2]
        n=int(t[4]);ends=[0]+list(map(int,t[5:5+n]));v=t[6+n:]
        for j,(a,b)in enumerate(zip(ends,ends[1:]),1):
            u=v[a:b]
            if ids["هذا"]not in u and ids["محضر"]not in u:continue
            line=" "+" ".join(u)+" "
            for phrase,q in queries.items():
                if " "+" ".join(q)+" "not in line:continue
                for i in range(len(u)-len(q)+1):
                    if tuple(u[i:i+len(q)])!=q:continue
                    counts[pin[:2],phrase]+=1
                    if phrase in ("يوم هذا","يومنا هذا","في محضر عن","هذا تطلع الشمس"):
                        matches.append(dict(phrase=phrase,pin=pin,family=family,paragraph=j,word=i+1))
    return [dict(phrase=phrase,BB=counts["BB",phrase],BH=counts["BH",phrase])for phrase in PHRASES],matches


if __name__=="__main__":
    table,locations=scan(Path(sys.argv[1]))
    out=Path(sys.argv[2]);out.mkdir()
    save(out/"phrases.csv",table);save(out/"locations.csv",locations,["phrase","pin","family","paragraph","word"])
