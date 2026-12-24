"""Print a numbered path with source letters and words in context. No lookup or ranking."""
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path
import argparse
import json
from after import HERE, ab, inv, readzip, load, listnums, string
from land_scan import catalogue
from return_select import groups


def trace(raw,volume,path,frame=False,rival=False,extra=0,radius=2,base=HERE):
    folder="land-return" if frame else "land-reading"
    lookup="return-lookup" if frame else "land-lookup"
    choices=readzip(base/folder/"paths.csv.gz")
    if not 1<=path<=len(choices):
        raise ValueError("No such path")
    r=choices[path-1]
    assert int(r["path"])==path
    if rival and not r["rival_steps"]:
        if frame or r["more"]!="12" or r["code"]=="known":
            raise ValueError("No paired order was made for that path")
        saved=next(v for v in readzip(base/"land-left/items.csv.gz")
                   if v["path"]==str(path) and v["arm"]=="rival")
        r.update(rival_steps=saved["steps"],rival=saved["positions"])
    site=int(r["first"])
    a=readzip(base/lookup/"sites.csv.gz")[site-1]
    assert a["site"]==str(site)
    code=r["code"]
    if frame:
        book=next(b for t,b in groups(raw) if t["code"]==code)
        start=int(code.split("-")[1])
        method="letter"
    else:
        book=catalogue(raw,volume)[code]
        start=next(int(t["paragraph"])for t in load(base/"land-sample/targets.csv")if t["code"]==code)
        method=r["method"]
    origin=a["source"]
    source=[]
    target=[]
    for row in (raw/"forms.tsv").open(encoding="utf8"):
        if row.partition("\t")[0] not in (origin,book.pin):continue
        pin,n,*w=row.rstrip().split("\t")
        if pin==origin:
            for j,word in enumerate(w,1):
                source.extend((letter,n,j,l,word)for l,letter in enumerate(inv.normalize(word),1))
        if pin==book.pin and int(n)>=start:
            target.extend((wrd,n,j)for j,wrd in enumerate(w,1))
    k=int(a["start"])-1
    original=listnums(r["steps"])
    other=listnums(r["rival_steps"]) if rival else original
    assert sorted(original)==sorted(other)
    m=len(original)
    ss=source[k:k+m+extra]
    assert tuple(ab.get(v[0],0)for v in ss[:m])==original
    assert tuple(map(int,(a["paragraph"],a["word"],a["letter"])))==tuple(map(int,ss[0][1:4]))
    assert [word[0]for word in target[:len(book.w[0])]]==book.w[0]
    applied=tuple(ab.get(v[0],0)for v in ss[m:])
    if rival and not frame and extra:
        for f in ("land-second","land-next"):
            record=next((v for v in readzip(base/f/"items.csv.gz") if v["path"]==str(path)
                         and v["arm"]=="rival" and int(v["more"])==int(r["more"])+6),None)
            if record is not None:
                total=listnums(record["steps"])
                assert total[:m]==other and sorted(total[m:])==sorted(ab.get(v[0],0)for v in source[k+m:k+m+6])
                applied=total[m:m+extra]
                break
    d=other+applied
    p,q,n,reason=book.read(method,d)
    assert tuple(p[:m])==listnums(r["rival" if rival else "positions"])
    assert len(p)>=m and (n>=m or code=="known")
    rows=[]
    for j,at in enumerate(accumulate(d),1):
        letter,para,wi,idx,original_word=ss[j-1]
        moved=d[j-1]!=ab.get(letter,0)
        state="read" if j<=n else reason if j==n+1 else "after_stop"
        visible=bisect_left(book.b[method][0],at)
        row=dict(step=j,stage="held" if j<=int(r["n"]) else "continuation" if j<=m else "further",
                 source_location=f"{para}.{wi}.{idx}",original_word=original_word,
                 letter=letter,original_value=ab.get(letter,0),moved=moved,value=d[j-1],
                 address=at,state=state)
        if visible<len(book.w[0]):
            word,paragraph,offset=target[visible]
            row.update(position=visible+1,word=word,destination_location=f"{paragraph}.{offset}",
                       before=string(book.w[0][max(0,visible-radius):visible]),
                       after=string(book.w[0][visible+1:visible+radius+1]))
        rows.append(row)
    return dict(path=path,site=site,source=origin,target=book.pin,start=start,code=code,
                unit=method,rival=rival,steps=rows,extra_available=len(ss)-m)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw",type=Path)
    p.add_argument("volume",type=Path)
    p.add_argument("path",type=int)
    p.add_argument("--frame",action="store_true",help="Use the return to فاعلم study")
    p.add_argument("--rival",action="store_true",help="Use the paired reordering")
    p.add_argument("--extra",type=int,choices=range(7),default=0)
    p.add_argument("--radius",type=int,choices=range(9),default=2)
    p.add_argument("--json",action="store_true")
    args=vars(p.parse_args())
    j=args.pop("json")
    d=trace(**args)
    if j:print(json.dumps(d,ensure_ascii=False))
    else:
        print(d["source"],"to",d["target"],"paragraph",d["start"],d["unit"],"positions")
        print("Original letter and value at left. Applied advance at right.")
        print("An asterisk marks an altered value. Rows past a stop are diagnostic only.")
        for x in d["steps"]:
            print(x["step"],x["stage"],x["source_location"],x["original_word"],x["letter"],
                  x["original_value"],"*" if x["moved"] else "", "→",x["value"],x["address"],
                  x["state"],x.get("position","-"),x.get("destination_location","-"),
                  x.get("before",""),"["+x.get("word","")+"]",x.get("after",""))
