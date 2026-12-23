"""Can the shape by itself distinguish the two tested letters? See ayn-plan.md.

Run either: python3 -B ayn_score.py pictures PLATES NEW_DIR
or: python3 -B ayn_score.py readers NEW_DIR
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,csv,sys,re
import ayn_pages as book
from star_ink import QUAL,parse,sha
from pen_review import save

where={i:(p,x,y)for i,p,x,y in book.CENTRES}


def check_controls():
    rows=list(csv.DictReader(open("ink-check/readings.csv",encoding="utf8")))
    fixed={int(w["item"]):w["clear"][2]for w in rows if w["clear"].startswith(("الع","الق")) and int(w["item"]) not in book.TARGETS}
    assert fixed=={k:v for k,v in book.CONTROL.items() if k}
    assert set(book.IDS)==set(book.CONTROL)|book.TARGETS and len(book.IDS)==16


def score(d,method,predictions):
    out=[]
    for letter in ("ع","ق"):
        consider=[i for i,actual in book.CONTROL.items()if actual==letter]
        right=sum(predictions[i]==letter for i in consider)
        out.append(dict(use=method,letter=letter,total=len(consider),correct=right,pass_control=int(right>=len(consider)-1)))
    usable=int(all(v["pass_control"]for v in out))
    for x in out:
        x["use_at_all"]=usable
    print(method,[(z["letter"],z["correct"],z["total"]) for z in out],
          "accepted",usable,"uncalibrated calls",[(i,predictions[i])for i in sorted(book.TARGETS)])
    d.extend(out)


def pictures(plates,dest):
    import numpy as np
    raw=book.patches(plates)
    im={i:np.clip((220-np.array(v,dtype=float))/160,0,1)for i,v in raw.items()}

    def error(i,j):
        window=im[i][10:30,4:24]
        assert window.shape==(20,20)
        return min(float(np.mean((window-im[j][10+v:30+v,4+u:24+u])**2))
                   for v in range(-2,3)for u in range(-2,3))

    dest.mkdir()
    out=[];measures=[]
    for leave in (False,True):
        trial={}
        method="other_leaf" if leave else"other_patches"
        for i in book.IDS:
            who=[j for j in book.CONTROL if i!=j and (not leave or where[i][0]!=where[j][0])]
            nearest=sorted((error(i,j),j) for j in who)[:3]
            choice=Counter(book.CONTROL[j]for x,j in nearest).most_common(1)[0][0]
            trial[i]=choice
            out.append(dict(use=method,item=i,page=where[i][0],target=book.CONTROL.get(i,""),called=choice,
                       comparisons=len(who),nearest=" ".join(str(j)for x,j in nearest),
                       mse=" ".join("%.6f"%x for x,j in nearest)))
        score(measures,method,trial)
    save(dest,"patches",out)
    save(dest,"checks",measures)


def readers(dest):
    folder=Path("ayn-readings")
    group=book.TEAM
    m=json.loads((folder/"sheet.json").read_text())
    assert m["inputs"]==book.CHECKS
    sheets=m["batches"][group]
    records=json.loads((folder/(group+".json")).read_text())
    votes=defaultdict(list);rows=[]
    assert set(sheets)==set(records)
    for j,stem in enumerate(book.TYPES):
        tag="scribe-"+stem
        task=sheets[tag]
        cfg=records[tag]
        assert cfg["model"]=="claude-opus-5-6"and cfg["reads"]==cfg["images"]==2
        assert cfg["prompt"]==task["prompt"]==sha(book.task(task["items"]).encode())
        assert book.assign(j)=={c:y["pin"]for c,y in task["items"].items()}
        assert cfg["status"]=="sealed"
        f=folder/(group+"-"+tag+".tsv")
        assert sha(f.read_bytes())==cfg["response"]
        body=parse(f)
        assert [z["id"] for z in body]==sorted(task["items"])
        for z in body:
            assert z["confidence"] in QUAL
            letters=re.sub(r"\s","",z["text"]).replace("؟","?")
            dots=re.sub(r"\s","",z["alternatives"]).replace("؟","?")
            assert re.fullmatch("[عق?]{8}",letters) and re.fullmatch("[DN?]{8}",dots)
            for pos,(i,v,d)in enumerate(zip(task["items"][z["id"]]["pin"],letters,dots),1):
                votes[i].append((v,d))
                rows.append(dict(reader=tag,sheet=z["id"],cell=pos,item=i,letter=v,dots=d))
    measures=[];trials={};summaries=[]
    for i in book.IDS:
        assert len(votes[i])==8
        h=Counter(v for v,d in votes[i]);d=Counter(d for v,d in votes[i])
        choice=next((v for v in ("ع","ق") if h[v]>=6),"")
        trials[i]=choice
        summaries.append(dict(item=i,page=where[i][0],target=book.CONTROL.get(i,""),ayn=h["ع"],qaf=h["ق"],
                              unknown=h["?"],dotted=d["D"],unmarked=d["N"],unclear=d["?"],called=choice))
    score(measures,"shuffled",trials)
    dest.mkdir()
    save(dest,"checks",measures);save(dest,"replies",rows);save(dest,"votes",summaries)


if __name__=="__main__":
    check_controls()
    {"pictures":pictures,"readers":readers}[sys.argv[1]](*(Path(x) for x in sys.argv[2:]))
