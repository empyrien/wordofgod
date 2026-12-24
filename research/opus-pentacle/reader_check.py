"""Validate single-attempt page readings. See light-images.md and written-pages.md."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,re,sys
from next_forms import inclusion
from star_ink import normalize,parse,confident,closed,QUAL,sha,CONTROL
from ink_manuscript import tokens
from pen_review import save



def load(d,study,module):
    root=Path(study+"-readings")
    sheet=json.loads((root/"sheet.json").read_text())
    assert sheet["inputs"]==module.HASHES
    req={(g,r):(i,c)for g,r,i,c in module.assignment()}
    count=len(req)
    receipts=[]
    data=defaultdict(list)
    for g,spec in sheet["batches"].items():
        proof=json.loads((root/(g+".json")).read_text())
        assert set(proof)==set(spec)
        for r,s in spec.items():
            tag=g+"-"+r
            rec=proof[r]
            i,c=req.pop((g,r))
            assert rec["prompt"]==s["prompt"]==sha(module.prompt(s["items"]).encode())
            assert rec["status"]=="sealed" and rec["model"]=="claude-opus-5-6"
            assert rec["images"]==rec["reads"]==2
            f=root/(tag+".tsv")
            assert sha(f.read_bytes())==rec["response"]
            ans=parse(f)
            assert [q["id"]for q in ans]==sorted(s["items"])
            assert all(None not in q and None not in q.values() and q["confidence"].lower()in QUAL for q in ans)
            p={s["items"][q["id"]]["pin"]:q for q in ans}
            assert set(p)=={i,c}
            z=p[c]["text"]
            c-=getattr(module,"CONTROL_OFFSET",0)
            ok=int(closed(CONTROL[c]) in closed(z))
            clear=int(closed(CONTROL[c]) in "".join(confident(z)))
            receipts.append(dict(tag=tag,page=i,confidence=p[i]["confidence"],control=c,literal=ok,clear=clear))
            data[i].append((tag,p[i]["text"],ok,clear))
    assert not req and len(receipts)==count
    assert all(len(data[k])==4 for k in range(count//4))
    save(d,"readers",receipts)
    return data


def words(i,text):
    # Preserve the order in which writers supplied their marginal readings.
    # Do not change the position of a word when removing its confidence.
    w=[];side=[]
    for j,line in enumerate(text.split("/"),1):
        bits=re.split(r"(MARGIN[^)/]*)",line)
        for k,part in enumerate(bits):
            group=list(tokens(part,i,j))
            w.extend(group)
            side.extend([k%2]*len(group))
    return w,side


def starts(w,opener):
    a=opener.split()
    return [j for j in range(len(w))if w[j:j+len(a)]==a]



def ballot(trial):
    a=Counter(q for q in trial if q)
    return next((k for k,v in a.items()if v>=3),"")
