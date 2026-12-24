"""Use intact lists to define both edges of a reading. All addresses are one-based."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import accumulate,groupby
from pathlib import Path
import json
import sys

from after import HERE, inv, h, save, savezip, readzip, load, phrase, listnums, string, shuffled
from first_scan import inputs
from whole_editions import library
from whole_select import samples

DEST={"BH00012":"ar1","BH00002":"fa1"}
EXAMPLE="BH10307"
BEGIN=["الله","انه","لا"]
COLUMNS="method destination source paragraph word terms status positions reverse".split()


def texts(raw):
    targets=load(HERE/"whole-sample/targets.csv")
    return {k:w for k,w in samples(raw,targets).items()if k in DEST.values()}


def main_term(word):
    return len(word)>=4 and word.startswith("ال")


def marked(words):
    """Return indices of the nearest prefix, if usable, and inclusive ends of a maximal run."""
    if len(words)<7 or "و"not in words:return
    latest=None
    for i,t in enumerate(words):
        if i>=3 and words[i-3:i]==BEGIN:latest=i-3
        if i+6>=len(words) or not main_term(t):continue
        if i>=2 and words[i-1]=="و" and main_term(words[i-2]):continue
        j=i
        while j+2<len(words) and words[j+1]=="و" and main_term(words[j+2]):j+=2
        if j-i<6:continue
        if latest is not None and i-latest<=64:yield "prefix",latest,i,j
        if j-i>=8:yield "zero",i,i,j


def spans(raw):
    assert sha256((raw/"forms.tsv").read_bytes()).hexdigest()==json.loads(
                   (HERE/"prepared.json").read_text())["sha256"]["forms.tsv"]
    result=defaultdict(list)
    for line in (raw/"forms.tsv").open(encoding="utf8"):
        if not line.startswith(("BB","BH")):continue
        pin,n,*w=line.rstrip().split("\t")
        if len(w)<7 or "و" not in w:continue
        v=inv.normalize(string(w)).split()
        assert len(v)==len(w)
        for k,off,i,j in marked(v):
            result[pin].append((int(n),k,off,i,j,h(string(v[i:j+1]))))
    return result


def next_six(steps,end,cap):
    a=[]
    for value in steps:
        if value<=0:return a,"unknown"
        end+=value
        if end>cap:return a,"past"
        a.append(end)
    return a,"ok" if len(a)==6 else "end"


def compare(dest,alternates,code,p):
    if p and p[-1]<=len(alternates[code]):
        return sum(inv.normalize(dest[code][x-1])==inv.normalize(alternates[code][x-1]) for x in p)
    return ""


def all_sites(raw,vols):
    dest=texts(raw)
    alt={k:w for k,w,ids in library(vols) if k in dest}
    found=spans(raw)
    rows=[]
    for pin,family,ends,_,data in inputs(raw):
        v=data["word"]
        for par,kind,off,i,j,digest in found.pop(pin,()):
            start=ends[par-2] if par>1 else 0
            assert start+j<ends[par-1]
            prefix=v[start+off:start+i]
            dx=v[start+i:start+j+1]
            if kind=="prefix":assert prefix[:3]==[66,56,31]
            assert set(dx[1::2])=={6}
            good=min(prefix+dx)>0
            rdx=dx[::-1]
            assert dx[1::2]==rdx[1::2]
            a=sum(prefix)
            p=tuple(accumulate(dx,initial=a))[1:] if good else ()
            q=tuple(accumulate(rdx,initial=a))[1:] if good else ()
            post=v[start+j+1:start+j+7]
            for target,code in DEST.items():
                status=("known" if pin==EXAMPLE else "family" if target==family else
                        "unknown" if not good else "past" if p[-1]>len(dest[code]) else "complete")
                continuation,why=(next_six(post,p[-1],len(dest[code])) if status in ("known","complete")
                                   else ([],""))
                rows.append(dict(method=kind,destination=target,source=pin,paragraph=par,word=i+1,
                        terms=1+(j-i)//2,status=status,positions=string(p),reverse=string(q),
                        family=family,code=code,first=off+1,last=j+1,lead=string(prefix),
                        steps=string(dx),after=string(post),follow=string(continuation),stop=why,
                        original=digest,agrees=compare(dest,alt,code,p) if status in ("known","complete")else "",
                        reverse_agrees=compare(dest,alt,code,q) if status in ("known","complete")else ""))
    assert not found
    return sorted(rows,key=lambda r:tuple(r[k] for k in COLUMNS[:5]))


def save_all(raw,vols,out):
    rows=all_sites(raw,vols)
    out.mkdir()
    seen={};groups=defaultdict(list)
    for i,r in enumerate(rows,1):
        r.update(site=i,path="")
        if r["status"]!="complete":continue
        key=r["method"],r["destination"],r["positions"]
        keyid=seen.setdefault(key,len(seen)+1)
        r["path"]=keyid
        groups[keyid].append(r)
    cases=[]
    for ident,g in groups.items():
        a=g[0]
        assert len({r["reverse"]for r in g})==1
        positions=listnums(a["positions"])
        opp=listnums(a["reverse"])
        assert all(v-u==6 for u,v in zip(positions[::2],positions[1::2]))
        assert all(v-u==6 for u,v in zip(opp[::2],opp[1::2]))
        assert positions[-1]==opp[-1]
        cases.append(dict(path=ident,first=a["site"],method=a["method"],code=a["code"],
                          sites=len(g),terms=a["terms"],positions=a["positions"],reverse=a["reverse"],
                          mix=string(shuffled(positions,f"lists-v1/{ident}")),changed=sum(
                              u!=v for u,v in zip(positions,opp)),agrees=a["agrees"],reverse_agrees=a["reverse_agrees"]))
    savezip(out/"sites.csv.gz",rows)
    save(out/"expected.csv",[{k:t[k]for k in COLUMNS}for t in rows])
    save(out/"cases.csv",cases)
    report=[]
    for name,code in sorted({(r["method"],r["code"])for r in rows}):
        t=[r for r in rows if r["method"]==name and r["code"]==code]
        z=[v for v in cases if v["method"]==name and v["code"]==code]
        c=Counter(r["status"]for r in t)
        report.append(dict(method=name,code=code,total=len(t),
              **{k:c[k]for k in ("complete","past","unknown","known","family")},
              lists=len({v["original"]for v in t}),paths=len(z),
              same_positions=sum(v["changed"]==0 for v in z),
              unchanged_edition=sum(v["agrees"]==2*v["terms"]-1 for v in z)))
    save(out/"counts.csv",report)
    print(len(rows),len(cases))


if __name__=="__main__":
    save_all(*map(Path,sys.argv[1:]))
