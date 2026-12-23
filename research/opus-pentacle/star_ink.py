"""Verify all receipt and prompt checksums and count the image controls and names.
See body-method.md and browne-method.md. Only first responses are admissible.
"""
from collections import Counter,defaultdict
import csv,json,re,sys
from pathlib import Path
import body_rows,browne_rows
from ending import normalize
from body_rows import sha

CONTROL={5:"الظهار",6:"كل ما وصفتك",7:"در یازده درجه",8:"من الحد حيث"}
TARGET={9:"الله",10:"محمد",11:"فاطمة",12:"علي",13:"حسين",14:"حسن"}
QUAL={"high","medium","low"}


def parse(f):
    with f.open("r",encoding='utf8',newline="") as s:
        rd=csv.DictReader(s,delimiter="\t",quoting=csv.QUOTE_NONE)
        assert rd.fieldnames==["id","text","confidence","alternatives","notes"]
        return list(rd)


def reads(folder,study,half):
    sheet=json.load((folder/"sheet.json").open())
    assert all(len(row)==8 for row in sheet["batches"].values())
    assignments=body_rows.allocated() if study=="body" else browne_rows.assign()
    jobs={(g,r):sorted(v) for g,r,v in assignments}
    data=[]
    for group,items in sheet["batches"].items():
        short=group in browne_rows.SHORT
        if short!=half:
            continue
        receipt=json.load((folder/(group+".json")).open())
        assert set(receipt)==set(items)
        for role,spec in items.items():
            keys=spec["items"]
            assert sorted(v["pin"] for v in keys.values())==jobs[group,role]
            p=body_rows.prompt(sorted(keys)) if study=="body" else browne_rows.directive(sorted(keys),short)
            stamp=receipt[role]
            assert stamp["prompt"]==spec["prompt"]==sha(p.encode())
            tag=group+"-"+role
            if stamp["status"]=="missing":
                for item in keys.values():
                    data.append((item["pin"],tag,dict(text="",confidence="missing",notes="",alternatives="")))
                continue
            assert stamp["model"]=="claude-opus-5-6" and stamp["status"]=="sealed"
            assert stamp["images"]>=2 and stamp["reads"]>=2
            src=folder/(tag+".tsv")
            assert sha(src.read_bytes())==stamp["response"]
            answers=parse(src)
            assert len(answers)==2 and [s["id"] for s in answers]==sorted(keys)
            for row in answers:
                assert row["confidence"].lower() in QUAL and None not in row and None not in row.values()
                data.append((keys[row["id"]]["pin"],tag,row))
    assert len(data)==48
    counts=Counter(i for i,_,_ in data)
    assert [i for i in sorted(counts) if counts[i]==8]==[6,7,8]
    assert all(q in {4,8} for q in counts.values())
    return sorted(data)


def confident(text):
    # Ignore bracketed groups as well as words with an attached question mark.
    trimmed=re.sub(r"\[[^\]]*(?:\]|$)"," # ",text)
    return [normalize(t) if not re.search(r"[\[\]?؟…#]",t) else "#" for t in trimmed.split()]


def closed(text):
    return normalize(text).replace(" ","").replace("فاطمه","فاطمة")


def answer(pin,tag,row):
    text=row["text"]
    known=confident(text)
    raw=normalize(text).replace("فاطمه","فاطمة")
    r=dict(role=tag,confidence=row["confidence"].lower(),normalized_words=len(raw.split()),
           letters=len(raw.replace(" ","")),groups=len(text.split()),
           gaps=text.count("?")+text.count("؟"),brackets=text.count("["))
    if pin in CONTROL:
        # Include all supplied readings, even doubtful ones, in the literal check.
        term=closed(CONTROL[pin])
        n=closed(raw).count(term)
        r.update(occurrences=n,pass_literal=n==12 if pin==5 else n>=1,
            certain="".join(known).count(term))
    if pin>=9:
        key=TARGET[pin]
        a=[t.replace("فاطمه","فاطمة") for t in known]
        r.update(clear=key in a,seen=key in raw.split(),substring=key in closed(raw),
            alternative=key in closed(row["alternatives"]))
    return r


def outcome(records):
    grouped=defaultdict(list)
    for k,tag,row in records:
        grouped[k].append(answer(k,tag,row))
    counts={str(k):sum(q["pass_literal"] for q in v) for k,v in sorted(grouped.items()) if k in CONTROL}
    short=all(counts[str(k)]>=6 for k in (6,7,8))
    fit=short and counts.get("5",0)>=3 if 5 in grouped else short
    names={}
    for k,key in TARGET.items():
        if k in grouped:
            hits=[q for q in grouped[k] if q["clear"]]
            ok=len(hits)>=3 and any(q["confidence"] in {"medium","high"} for q in hits)
            names[key]=dict(n=len(hits),reading=ok,calibrated=ok and short)
    return dict(controls=counts,short=short,passes=fit,names=names,details=dict(grouped))


def produce(study):
    folder=Path(study+"-readings")
    assert study in ("body","browne")
    parts=[("lines",False)]+([("labels",True)] if study=="browne" else [])
    return {label:outcome(reads(folder,study,flag)) for label,flag in parts}


if __name__=="__main__":
    assert "محمد" in confident("هو محمد [علي حسن]") and "حسن" not in confident("هو محمد [علي حسن]")
    assert not answer(9,"x",dict(text="[الله]",alternatives="",confidence="low"))["clear"]
    assert answer(11,"x",dict(text="هو فاطمه",alternatives="",confidence="medium"))["clear"]
    assert answer(5,"x",dict(text="الظهّار "*12,confidence="low"))["pass_literal"]
    if len(sys.argv)>1:
        out=produce(sys.argv[1])
        with Path(sys.argv[2]).open("x",encoding="utf8") as f:
            json.dump(out,f,ensure_ascii=False,sort_keys=True,indent=1)
            f.write("\n")
        for part,result in out.items():
            print(part,result["controls"],result["passes"],result["names"])
