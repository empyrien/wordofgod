"""Test delivery language before reading the numerical terms.
python3 -B postbags.py WORK_DIRECTORY NEW_DIR [LOCAL_REVIEW_DIR]
Optional review extracts are never staged. See postbags-plan.md.
"""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import re,sys
from twenty_find import stream,blocks,writed
from ten_rows import digits,emit
from ending import normalize
from bisect import bisect_left
SOURCE="BB00003"
TERMS="لوح الواح كتاب كتب صحف صحيفة اسم اسماء ايات".split()
STRICT=re.compile(r"[وف]?ب?(?:ال)?(?:الواح|اسماء|ايات)$")
INCOMING=("ك","كم","كن")
OUTGOING=("ها","هما","ه","هم","هن")
ROOTS=("بلغ","رسل")
EVERY=re.compile(r"(?:[وفب])?عددكلشي(?:ي?ء|ئ)")
HOLD=re.compile("حفظ")
WITH="panel pin family section site root word restore text exact incoming outgoing short".split()
CUES="qty signs value literal group nearest allthings".split()
SITE=WITH+CUES
SOURCEFIELDS="panel pin family section site order found todo begun end".split()
PAIRFIELDS="panel first from_at in_root second to_at out_root scope direction base strict cue level signs qty other_signs other_qty both_all".split()


def ranges(w):
    # Start a fixed 40-token window at each possible هذا, with أو ف/و.
    for j,x in enumerate(w):
        if x not in ("هذا","وهذا","فهذا"):continue
        if j+1>=len(w)or w[j+1]!="ما":continue
        if w[j+2:j+4]==["قد","وجدت"]:q=j+4
        elif w[j+2:j+3]==["وجدت"]:q=j+3
        else:continue
        for k in range(q,min(len(w)-2,j+37)):
            if w[k]not in ("اول","الاول","واول","فاول","باول","لاول","كاول")or w[k+1:k+3]!=["من","امن"]:continue
            for v in range(k+3,min(len(w),j+40)):
                if not re.fullmatch(r"[وف]?[بلك]?(?:ال)?طوس",w[v]):continue
                yield j,q,k,v
                break
            break


def yes(xs,lo,hi):
    z=bisect_left(xs,lo)
    return z<len(xs) and xs[z]<hi


def near(w,l,cues,j,lo,hi):
    options=[(min(abs(j-a),abs(j-b+1)),a,b,c)for a,b,c in cues if lo<=a and b<=hi]
    used=min(options)if options else None
    allthings=0
    for i in range(lo,hi):
        if EVERY.match("".join(w[i:min(i+5,hi)])):allthings=1;break
    q=dict(qty="",signs="",value="",literal=0,group=0,nearest="",allthings=allthings)
    if used:
        dis,a,b,c=used
        q.update(qty=l[a],signs=c["signs"],value=c["value"],literal=c["literal"],group=len(options),nearest=dis)
    return q


def locate(w,l,ix,c,extracts):
    centres=[(i,r)for i,t in enumerate(w)for r in ROOTS if r in t]
    if not centres:return
    hh=[i for i,t in enumerate(w) if "حفظ"in t]
    if not hh:return
    kk=[i for i,t in enumerate(w) if "كتب"in t]
    if not kk:return
    d=list(digits(w))
    for j,r in centres:
        a=max(0,j-80);b=min(j+81,len(w))
        if not yes(hh,a,b)or not yes(kk,a,b):continue
        t=w[j]
        z=w[a:b]
        maybe=[q for q in z if any(s in q for s in TERMS)]
        strict=any(STRICT.fullmatch(q)for q in z)
        if not maybe:continue
        inc=int(t.endswith(INCOMING))
        out=int(t.endswith(OUTGOING)and w[j+1:j+2]==["الي"] and "من"in w[j+2:min(j+5,b)])
        c[r]+=1
        tag=dict(**ix,site=l[j],root=r,word=t,restore=" ".join(q for q in z if "حفظ" in q),
                 text=" ".join(q for q in z if "كتب" in q),exact=int(strict),incoming=inc,outgoing=out,short=int(b-a<161))
        if inc or out:
            extracts.append(dict(**tag,span=" ".join(z)))
        yield j,dict(**tag,**near(w,l,d,j,a,b))


def combine(r,s,scope,direction,exact_only):
    def val(t):return t["value"]if t["literal"]or not exact_only else ""
    a=val(r);b=val(s)
    label=("signs"if r["signs"]==s["signs"]else "value")if a and a==b else (
        "different" if a and b else "one" if a or b else "none")
    return dict(panel=r["panel"],first=r["pin"],from_at=r["site"],in_root=r["root"],second=s["pin"],to_at=s["site"],
                out_root=s["root"],scope=scope,direction=direction,base=int(r["root"]==s["root"]),
                strict=int(r["exact"]and s["exact"]),cue="literal"if exact_only else "expanded",
                level=label,signs=r["signs"]if a else "",qty=a,other_signs=s["signs"]if b else "",other_qty=b,
                both_all=int(r["allthings"]and s["allthings"]))


def link(rows):
    for v in (True,False):
        for j,r in rows:
            if not r["incoming"]:continue
            for k,s in rows:
                if not s["outgoing"]or r["panel"]!=s["panel"]:continue
                if r["pin"]==s["pin"]:
                    if r["section"]!=s["section"]or abs(k-j)<=160:continue
                    scope="same"
                    direction="forward"if j<k else "reverse"
                elif r["family"]!=s["family"]:scope="other";direction="free"
                else:continue
                yield combine(r,s,scope,direction,v)


def main(root,d,local=None):
    c=defaultdict(Counter);filtered=[];examples=[];sources=[];detail=[]
    d.mkdir()
    for p,k,f,ps in stream(root):
        stat=c[p]
        stat["texts"]+=1
        for sec,(w,l)in enumerate(blocks(ps),1):
            ix=dict(panel=p,pin=k,family=f,section=sec)
            stat["words"]+=len(w)
            for i,q,t,last in ranges(w):
                order=int(q==i+4 and w[i]=="هذا"and w[t]=="اول"and w[last]=="طوس")
                sources.append(dict(**ix,site=l[i],order=order,found=" ".join(w[i:q]),
                                   todo=" ".join(w[t:t+3]),begun=w[last],end=l[last]))
                detail.append(dict(**ix,site=l[i],span=" ".join(w[max(0,i-17):last+10])))
            for j,r in locate(w,l,ix,stat,examples):
                filtered.append((j,r))
                stat.update({t:r[t]for t in ("exact","short","incoming","outgoing","allthings")})
    pairs=list(link(filtered))
    writed(d,"candidates",SITE,[q for j,q in filtered])
    writed(d,"pairs",PAIRFIELDS,pairs)
    writed(d,"source-note",SOURCEFIELDS,sources)
    fields="texts words بلغ رسل exact short incoming outgoing allthings".split()
    writed(d,"counts",["panel"]+fields,[dict(panel=p,**{t:q[t] for t in fields})for p,q in c.items()])
    if local:
        local.mkdir()
        writed(local,"check",WITH+["span"],examples)
        writed(local,"source","panel pin family section site span".split(),detail)
    print(len(filtered),"records",len(examples),"directional",len(pairs),"pairs (two variants)",len(sources),"attributions")
    print(Counter((r["panel"],r["scope"],r["level"])for r in pairs if r["cue"]=="expanded"))
    return filtered


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
