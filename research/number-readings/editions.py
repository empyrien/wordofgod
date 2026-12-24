"""Compare all available destinations when the editions join or divide words."""
from html import unescape
from itertools import accumulate
import re,sys
from pathlib import Path
from collections import Counter,defaultdict
from reverse import (HERE,load,save,listnums,string,rawbook,apply,complete,h)
from reverse_next import aq_text
from prepare import forms,inv

URL="https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6"
NAMES=("inventory","reference","inventory_split","reference_split")


def reference(html):
    raw=html.read_text(encoding="utf8")
    text={}
    ids={}
    parts=re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>",raw,re.S)
    def plain(s):return unescape(re.sub("<[^>]*>","",s)).strip()
    for j,row in enumerate(parts[:-1]):
        n=plain(row)
        if not n.isdecimal()or not (1<=int(n)<=190):continue
        k=int(n)
        assert k==len(text)+1
        nxt=parts[j+1]
        loc=re.findall(r'class="brl-location" id="([0-9]+)"',nxt)
        assert loc and not plain(nxt).isdecimal()
        ids[k]=loc[0];text[k]=plain(nxt)
    assert len(text)==len(set(ids.values()))==190
    return text,ids


def folded(seq):
    return tuple(inv.normalize(x)for x in seq)


def targets(root,html):
    r,ids=reference(html)
    w={i:v for i,v in aq_text(root).items()if i}
    data={}
    for name in NAMES:
        base={i:" ".join(x)for i,x in w.items()}if name.startswith("inventory")else r
        if name.endswith("_split"):
            base={i:x.replace("\u200c"," ")for i,x in base.items()}
        data[name]={i:forms(x)for i,x in base.items()}
    assert w==data["inventory"]
    assert len(data["reference"][14])==106 and len(data["reference"][148])==138
    return data,ids


def rows(root,d):
    sizes={k:len(words)for k,words in d.items()}
    largest=max(sizes.values())
    z=[]
    for k,f,ends,w,v in rawbook(root):
        S=[0,*accumulate(q or largest+1 for q in v)]
        for i in range(len(v)-7):
            distance=S[i+8]-S[i]
            if distance>largest:continue
            for sec,room in sizes.items():
                if room<distance:continue
                p,c,why=apply(v,i,room,"sum")
                assert len(p)>=8
                later=[]
                for j in (sec+1,sec+2):
                    if j not in sizes or not complete(why)or any(not complete(x[1])for x in later):later.append(((),"stop"));continue
                    trail,c,reason=apply(v,c,sizes[j],"sum")
                    later.append((trail,reason))
                z.append(dict(section=sec,source=k,start=i+1,valid=int(complete(why)),reason=why,
                          positions=string(p),following=string(later[0][0]),thereafter=string(later[1][0])))
    return sorted(z,key=lambda t:(t["section"],t["source"],t["start"]))


def excerpt(q,d):
    return tuple(d[q["section"]][x-1]for x in listnums(q["positions"]))


def masked(data,out):
    real=data["reference"]
    seen={folded(excerpt(r,data["inventory"]))for r in out["inventory"]if r["valid"]}
    unique={}
    z=[]
    def add(arm,id,sec,p):
        u=" ".join(real[sec][i-1]for i in p)
        z.append(dict(arm=arm,id=id,section=sec,positions=string(p),digest=h(u),text=u))
    for i,q in enumerate(out["reference"],1):
        if not q["valid"]:continue
        x=folded(excerpt(q,real))
        if x in seen:continue
        seen.add(x)
        sec=q["section"]
        seq=listnums(q["positions"])
        tag="division-language-v1/{section}/{source}/{start}/".format(**q)
        order=sorted(range(len(seq)),key=lambda j:h(tag+str(j)))
        add("kept",i,sec,seq)
        add("mixed",i,sec,tuple(seq[j]for j in order))
        if sec not in unique:
            unique[sec]=i
            a=1+int(h(f"division-plain-v1/{sec}"),16)%(len(real[sec])-len(seq)+1)
            add("plain",sec,sec,range(a,a+len(seq)))
    z.sort(key=lambda t:h("division-sheet-v1/{arm}/{id}".format(**t)))
    return [dict(item=i,**q)for i,q in enumerate(z,1)]


def check(root,html,dst,local):
    data,ids=targets(root,html)
    d=data["inventory"]
    paragraphs=[]
    for i in range(1,191):
        for name,u in data.items():
            w=u[i]
            paragraphs.append(dict(section=i,location=ids[i],edition=name,length=len(w),same=int(d[i]==w),
                folded=int(folded(d[i])==folded(w)),diff=len(w)-len(d[i]),hash=h(" ".join(w))))
    out={}
    for name,words in data.items():
        # Count only once for identical sizes, as the target words are not used by the rule.
        sizes=[len(t)for t in words.values()]
        for prev in out:
            if [len(x)for x in data[prev].values()]==sizes:
                out[name]=out[prev]
                break
        else:out[name]=rows(root,words)
    primary=load(HERE/"sections/paths.csv")
    assert len(primary)==len(out["inventory"])
    for t,q in zip(primary,out["inventory"]):
        assert all(str(q[k])==t[k]for k in q)
    def key(r):return r["section"],r["source"],r["start"]
    base={key(r):r for r in out["inventory"]}
    counts=[];diff=[];paths=[]
    for edition,z in out.items():
        rowsbykey={key(r):r for r in z}
        assert len(z)==len(rowsbykey)
        ctr=Counter()
        texts=set()
        for i,r in enumerate(z,1):
            words=excerpt(r,data[edition])
            texts.add(words)
            paths.append(dict(edition=edition,id=i,**r,words=len(words),digest=h(" ".join(words))))
        for a in sorted(set(base)|set(rowsbykey)):
            left=base.get(a);right=rowsbykey.get(a)
            if not left:why="gained"
            elif not right:why="lost"
            else:
                p=excerpt(left,d)
                w=excerpt(right,data[edition])
                if left["positions"]==right["positions"]:ctr["same_positions"]+=1
                ctr["identical"]+=int(p==w)
                ctr["same_folded"]+=int(folded(p)==folded(w))
                why="same"if p==w else "surface"if folded(p)==folded(w)else "changed"
            ctr[why]+=1
            if why!="same":diff.append(dict(edition=edition,section=a[0],source=a[1],start=a[2],status=why,
                before=left["positions"]if left else "",after=right["positions"]if right else ""))
        subset=[r for r in paragraphs if r["edition"]==edition]
        summary=dict(edition=edition,total=sum(t["length"]for t in subset),length_changes=sum(t["diff"]!=0 for t in subset),
            content_changes=sum(not t["same"] for t in subset),folded_changes=sum(not t["folded"]for t in subset),
            fits=len(z),complete=sum(r["valid"]for r in z),distinct=len(texts),max_first=max(len(r["positions"].split())for r in z),
            max_next=max(len(r["following"].split())for r in z),**{k:ctr[k]for k in ("gained","lost","same_positions","identical","same_folded")})
        counts.append(summary)
        print(summary,flush=True)
    sheet=masked(data,out)
    dst.mkdir()
    save(dst/"paragraphs.csv",paragraphs)
    save(dst/"paths.csv",paths)
    save(dst/"differences.csv",diff)
    save(dst/"counts.csv",counts)
    with local.open("x",encoding="utf8")as f:
        for r in sheet:print(r["item"],r["text"],file=f)
    print("Masked",len(sheet),h(local.read_text()))


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
