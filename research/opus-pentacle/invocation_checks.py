"""Check transcriptions against the locked forecasts and two printed name blocks.
python3 -B invocation_checks.py COLLECTION NEW_DIRECTORY
"""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,re,sys
from next_forms import inclusion
from star_ink import normalize,parse,confident,closed,QUAL,sha,CONTROL
from ink_manuscript import tokens
from pen_review import save
import invocation_pages


def load(d):
    root=Path("invocation-readings")
    sheet=json.loads((root/"sheet.json").read_text())
    assert sheet["inputs"]==invocation_pages.HASHES
    req={(g,r):(i,c)for g,r,i,c in invocation_pages.assignment()}
    receipts=[]
    data=defaultdict(list)
    for g,spec in sheet["batches"].items():
        proof=json.loads((root/(g+".json")).read_text())
        assert set(proof)==set(spec)
        for r,s in spec.items():
            tag=g+"-"+r
            rec=proof[r]
            i,c=req.pop((g,r))
            assert rec["prompt"]==s["prompt"]==sha(invocation_pages.prompt(s["items"]).encode())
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
            ok=int(closed(CONTROL[c]) in closed(z))
            clear=int(closed(CONTROL[c]) in "".join(confident(z)))
            receipts.append(dict(tag=tag,page=i,confidence=p[i]["confidence"],control=c,literal=ok,clear=clear))
            data[i].append((tag,p[i]["text"],ok,clear))
    assert not req and len(receipts)==24
    assert all(len(data[k])==4 for k in range(6))
    save(d,"readers",receipts)
    return data


def words(i,text):
    # Preserve the order in which writers supplied their marginal readings.
    # The only mid-line marginal text in a run comes before a slash or ')' .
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


def passages(control,d):
    data=load(d)
    rows=[];intro=[];sermon=[]
    for i in range(6):
        for tag,raw,ok,ct in data[i]:
            w,m=words(i,raw)
            v=[s.text for s in w]
            if i==5:
                for label,phrase in enumerate(("مسددة الماديات","المسددة الماديات","لان المعرفة فرع الاقتران","لان المعرفة فرع الاقتزان")):
                    hits=starts(v,phrase)
                    certain=starts([s.clear for s in w],phrase)
                    sermon.append(dict(tag=tag,phrase=phrase,hits=len(hits),clear=len(certain),lines=" ".join(str(w[j].line)for j in hits)))
                continue
            for opener,series,offset in [("سبحان الله","names",21*i)] if i<2 else (
                [("بسم الله","first",0)] if i==2 else
                [("بسم الله","first",55),("بالله الله","second",0)] if i==3 else
                [("بالله الله","second",49)]):
                a=starts(v,opener)
                intro.append(dict(tag=tag,page=i,series=series,start=opener,n=len(a),
                    clear=len(starts([s.clear for s in w],opener)),
                    no_margin=len(starts([s.text if not u else ""for s,u in zip(w,m)],opener))))
                for k,j in enumerate(a):
                    item=offset+k+1
                    stop=a[k+1] if k+1<len(a)else len(w)
                    z=w[j+2:min(j+5,stop)]
                    t=[u.text for u in z]+[""]*(3-len(z))
                    # For the two short early columns only, the last word
                    # immediately follows the first. It is outside the target.
                    rows.append(dict(tag=tag,page=i,line=w[j].line,series=series,item=item,
                        head=t[0],particle=t[1],last=t[2],
                        margin=int(any(m[j:j+5])),
                        legible_start=int(all(u.clear for u in w[j:j+2])),
                        legible_head=int(bool(z and z[0].clear)),
                        legible_particle=int(len(z)>=2 and bool(z[1].clear)),
                        legible_last=int(len(z)>=3 and bool(z[2].clear)),
                        complete=int(len(z)==3 and all(u.clear for u in w[j:j+5])),
                        control=ok,control_clear=ct))
    save(d,"openings",intro)
    save(d,"sermon",sermon)
    # Retain the two extra invocations following the 46 names.
    by=defaultdict(list)
    out=[]
    for r in rows:
        if r["series"]=="names"or 47<=r["item"]<=58:
            by[r["series"],r["item"]].append(r)
            out.append(r)
    save(d,"collation",out)
    assert set(control)<=set(by)
    return by


def reference(collection):
    r={}
    p=next(q for tag,_,q in inclusion.readings(collection) if tag=="BB00116")
    v=normalize(" ".join(dict(p)[i]for i in (2,3))).split()
    for item,j in enumerate(starts(v,"سبحان الله")[:46],1):
        r["names",item]=v[j+2:j+5]
    with open("invocation-score/units.csv")as f:
        for q in csv.DictReader(f):
            k=int(q["item"])
            if not 47<=k<=58:continue
            assert q["dhi"]=="1"
            r[{"1":"first","2":"second"}[q["group"]],k]=[q["head"],"ذي",q["last"]]
    assert len(r)==70
    return r


def folded(s):
    return s.replace("ئ","ي")


def go(collection,d):
    d.mkdir()
    ref=reference(collection)
    by=passages(ref,d)
    with open("invocation-comparisons/predictions.csv")as f:
        forecast={int(r["entry"]):r for r in csv.DictReader(f) if r["tested"]=="1"}
    assert len(forecast)==32
    results=[];scores=[]
    for (s,k),triple in ref.items():
        a=by[s,k]
        assert len(a)==4
        for mode in ("first","clear","body","control","control_clear","folded","folded_clear"):
            key=folded if mode.startswith("folded")else str
            def take(r,parts):
                if mode=="body"and r["margin"]:return False
                if mode.startswith("control")and not r[mode]:return False
                if mode in ("clear","folded_clear"):
                    return all(r["legible_"+name]for name in parts)
                return True
            def ballot(parts):
                c=Counter(" ".join(key(r[u])for u in parts)for r in a if take(r,parts))
                return next((q for q,t in c.items()if t>=3),"")
            parts=["head","particle","last"]
            f=ballot(parts)
            out=dict(series=s,item=k,mode=mode,catalogue=" ".join(triple),
                     head=ballot(["head"]),particle=ballot(["particle"]),last=ballot(["last"]),
                     phrase=f,complete=f if mode not in ("clear","folded_clear")else
                      next((v for v,t in Counter(" ".join(key(r[u])for u in parts)for r in a if r["complete"]).items()if t>=3),""))
            out["last_agrees"]=int(bool(out["last"])and out["last"]==key(triple[-1]))
            out["phrase_agrees"]=int(f==key(out["catalogue"]))
            results.append(out)
            if s=="names" and k in forecast:
                q=forecast[k]
                assert [q["subject"],q["actual2"],q["actual3"]]==triple
                z=ballot(["particle","last"])
                row=dict(mode=mode,item=k,expected=q["target"],observed=z,
                         readable=int(bool(z)),matches=int(bool(z)and z==key(" ".join(triple[1:]))),
                         entire=int(out["complete"]==key(out["catalogue"])))
                for pred in ("target","simple","feminine","other","final_y"):
                    row[pred]=int(bool(q[pred])and z==key("ذي "+q[pred]))
                scores.append(row)
    save(d,"agreement",results)
    save(d,"predictions",scores)
    for mode in dict.fromkeys(r["mode"]for r in scores):
        print(mode, {k:sum(r[k]for r in scores if r["mode"]==mode)for k in list(scores[0])[4:]})
    for s in ("names","first","second"):
        for mode in ("first","clear"):
            a=[r for r in results if r["series"]==s and r["mode"]==mode]
            print(s,mode,len(a),sum(r["last_agrees"]for r in a),sum(r["phrase_agrees"]for r in a))


if __name__=="__main__":
    go(*map(Path,sys.argv[1:]))
